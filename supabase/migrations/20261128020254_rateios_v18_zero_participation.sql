-- Permitir parte zero sem alterar saldos, vínculos, permissões ou registros existentes.
SET LOCAL lock_timeout='5s';
SET LOCAL statement_timeout='20s';
LOCK TABLE public.lancamentos,public.rateios,public.pagamentos_faturas,public.contas,public.acertos_rateios IN SHARE MODE;
CREATE TEMP TABLE mk_rateios_zero_v18_preservacao ON COMMIT DROP AS SELECT jsonb_build_object(
 'l',(SELECT md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_lancamento)) FROM public.lancamentos t),
 'r',(SELECT md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_rateio)) FROM public.rateios t),
 'p',(SELECT md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_pagamento_fatura)) FROM public.pagamentos_faturas t),
 'c',(SELECT md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_conta)) FROM public.contas t),
 'a',(SELECT md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_acerto_rateio)) FROM public.acertos_rateios t)) AS hashes,
 pg_get_functiondef('public.rpc_lancamentos_gravar_v3(uuid,uuid,jsonb,jsonb)'::regprocedure) AS definition,
 (SELECT proacl FROM pg_proc WHERE oid='public.rpc_lancamentos_gravar_v3(uuid,uuid,jsonb,jsonb)'::regprocedure) AS acl,
 pg_get_functiondef('public.rpc_lancamentos_decidir_v3(uuid,uuid,boolean,uuid,text)'::regprocedure) AS approval_definition,
 (SELECT proacl FROM pg_proc WHERE oid='public.rpc_lancamentos_decidir_v3(uuid,uuid,boolean,uuid,text)'::regprocedure) AS approval_acl;
DO $patch$
DECLARE d text;old_clause constant text:=$old$part->>'cents'~'^[1-9][0-9]*$'$old$;
 new_clause constant text:=$new$part->>'cents'~'^(0|[1-9][0-9]*)$'$new$;
BEGIN
 SELECT definition INTO d FROM mk_rateios_zero_v18_preservacao;
 ASSERT length(d)-length(replace(d,old_clause,''))=length(old_clause),'A validação de rateio mudou; revisar antes de substituir';
 ASSERT (SELECT NOT prosecdef FROM pg_proc WHERE oid='public.rpc_lancamentos_gravar_v3(uuid,uuid,jsonb,jsonb)'::regprocedure),'Preservar SECURITY INVOKER';
 EXECUTE replace(d,old_clause,new_clause);
END $patch$;
-- Quem tem parte zero pode aprovar sem classificar um custo inexistente.
-- Categoria fornecida explicitamente continua sujeita à validação de acesso.
DO $approval$
DECLARE d text;
 old_part constant text:=$old$AND r.id_usuario_responsavel=p_usuario AND r.status<>'Cancelado');$old$;
 new_part constant text:=$new$AND r.id_usuario_responsavel=p_usuario AND r.status<>'Cancelado' AND r.valor_rateado>0);$new$;
 old_condition constant text:=$old$IF p_aprovar AND s.tipo<>'delete' AND has_part THEN$old$;
 new_condition constant text:=$new$IF p_aprovar AND s.tipo<>'delete' AND (has_part OR p_categoria IS NOT NULL) THEN$new$;
BEGIN
 SELECT approval_definition INTO d FROM mk_rateios_zero_v18_preservacao;
 ASSERT length(d)-length(replace(d,old_part,''))=length(old_part),'A seleção de participação mudou; revisar';
 ASSERT length(d)-length(replace(d,old_condition,''))=length(old_condition),'A aprovação mudou; revisar';
 EXECUTE replace(replace(d,old_part,new_part),old_condition,new_condition);
END $approval$;
DO $check$
BEGIN
 ASSERT (SELECT hashes FROM mk_rateios_zero_v18_preservacao) IS NOT DISTINCT FROM jsonb_build_object(
 'l',(SELECT md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_lancamento)) FROM public.lancamentos t),
 'r',(SELECT md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_rateio)) FROM public.rateios t),
 'p',(SELECT md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_pagamento_fatura)) FROM public.pagamentos_faturas t),
 'c',(SELECT md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_conta)) FROM public.contas t),
 'a',(SELECT md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_acerto_rateio)) FROM public.acertos_rateios t)),'Histórico financeiro alterado';
 ASSERT pg_get_functiondef('public.rpc_lancamentos_gravar_v3(uuid,uuid,jsonb,jsonb)'::regprocedure)=
  (SELECT replace(definition,$old$part->>'cents'~'^[1-9][0-9]*$'$old$,$new$part->>'cents'~'^(0|[1-9][0-9]*)$'$new$) FROM mk_rateios_zero_v18_preservacao),'A mudança deve se limitar à validação de parte zero';
 ASSERT (SELECT proacl FROM pg_proc WHERE oid='public.rpc_lancamentos_gravar_v3(uuid,uuid,jsonb,jsonb)'::regprocedure)
  IS NOT DISTINCT FROM (SELECT acl FROM mk_rateios_zero_v18_preservacao),'Permissões alteradas';
 ASSERT (SELECT NOT prosecdef AND proconfig=ARRAY['search_path=""'] FROM pg_proc WHERE oid='public.rpc_lancamentos_gravar_v3(uuid,uuid,jsonb,jsonb)'::regprocedure),'Preservar função invoker e search_path';
 ASSERT NOT has_function_privilege('anon','public.rpc_lancamentos_gravar_v3(uuid,uuid,jsonb,jsonb)','EXECUTE')
  AND NOT has_function_privilege('authenticated','public.rpc_lancamentos_gravar_v3(uuid,uuid,jsonb,jsonb)','EXECUTE')
  AND has_function_privilege('service_role','public.rpc_lancamentos_gravar_v3(uuid,uuid,jsonb,jsonb)','EXECUTE'),'Preservar serviço autenticado';
 ASSERT pg_get_functiondef('public.rpc_lancamentos_decidir_v3(uuid,uuid,boolean,uuid,text)'::regprocedure)=
  (SELECT replace(replace(approval_definition,
   $old$AND r.id_usuario_responsavel=p_usuario AND r.status<>'Cancelado');$old$,
   $new$AND r.id_usuario_responsavel=p_usuario AND r.status<>'Cancelado' AND r.valor_rateado>0);$new$),
   $old$IF p_aprovar AND s.tipo<>'delete' AND has_part THEN$old$,
   $new$IF p_aprovar AND s.tipo<>'delete' AND (has_part OR p_categoria IS NOT NULL) THEN$new$)
   FROM mk_rateios_zero_v18_preservacao),'A aprovação deve mudar somente para a parte zero';
 ASSERT (SELECT proacl FROM pg_proc WHERE oid='public.rpc_lancamentos_decidir_v3(uuid,uuid,boolean,uuid,text)'::regprocedure)
  IS NOT DISTINCT FROM (SELECT approval_acl FROM mk_rateios_zero_v18_preservacao),'Permissões de aprovação alteradas';
 ASSERT (SELECT NOT prosecdef AND proconfig=ARRAY['search_path=""'] FROM pg_proc WHERE oid='public.rpc_lancamentos_decidir_v3(uuid,uuid,boolean,uuid,text)'::regprocedure),'Preservar função de aprovação invoker';
 ASSERT NOT has_function_privilege('anon','public.rpc_lancamentos_decidir_v3(uuid,uuid,boolean,uuid,text)','EXECUTE')
  AND NOT has_function_privilege('authenticated','public.rpc_lancamentos_decidir_v3(uuid,uuid,boolean,uuid,text)','EXECUTE')
  AND has_function_privilege('service_role','public.rpc_lancamentos_decidir_v3(uuid,uuid,boolean,uuid,text)','EXECUTE'),'Preservar aprovação pelo serviço';
END $check$;
NOTIFY pgrst,'reload schema';
