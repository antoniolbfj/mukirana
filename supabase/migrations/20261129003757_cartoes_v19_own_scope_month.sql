-- Titular consulta o grupo; adicional consulta somente cartões próprios.
-- Mês selecionado fica separado do acumulado quando Saldo anterior está ativo.
SET LOCAL lock_timeout='5s';
SET LOCAL statement_timeout='20s';
LOCK TABLE public.lancamentos,public.rateios,public.pagamentos_faturas,public.contas,public.acertos_rateios,public.cartoes,public.grupos_cartoes,public.recorrencias IN SHARE MODE;
CREATE TEMP TABLE mk_cartoes_v19_hashes ON COMMIT DROP AS SELECT jsonb_object_agg(name,hash) hashes FROM (
 SELECT 'lancamentos' name,md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_lancamento)) hash FROM public.lancamentos t
 UNION ALL
 SELECT 'rateios' name,md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_rateio)) hash FROM public.rateios t
 UNION ALL
 SELECT 'pagamentos_faturas' name,md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_pagamento_fatura)) hash FROM public.pagamentos_faturas t
 UNION ALL
 SELECT 'contas' name,md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_conta)) hash FROM public.contas t
 UNION ALL
 SELECT 'acertos_rateios' name,md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_acerto_rateio)) hash FROM public.acertos_rateios t
 UNION ALL
 SELECT 'cartoes' name,md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_cartao)) hash FROM public.cartoes t
 UNION ALL
 SELECT 'grupos_cartoes' name,md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_grupo_cartao)) hash FROM public.grupos_cartoes t
 UNION ALL
 SELECT 'recorrencias' name,md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_recorrencia)) hash FROM public.recorrencias t
) x;
CREATE TEMP TABLE mk_cartoes_v19_acl ON COMMIT DROP AS SELECT oid,proacl,prosecdef,proconfig,pg_get_functiondef(oid) definition FROM pg_proc WHERE oid IN ('mukirana_cartoes.acessiveis(uuid)'::regprocedure,'mukirana_cartoes.dto(public.grupos_cartoes,uuid)'::regprocedure,'mukirana_cartoes.lancamentos(uuid,uuid)'::regprocedure,'mukirana_cartoes.totais(uuid,uuid,date,date)'::regprocedure,'public.rpc_cartoes_detalhar_v2(uuid,uuid,date,date)'::regprocedure,'public.rpc_cartoes_previsoes_v2(uuid,date,date)'::regprocedure);
DO $patch$
DECLARE d text;
BEGIN
 SELECT pg_get_functiondef('mukirana_cartoes.acessiveis(uuid)'::regprocedure) INTO d;
 ASSERT length(d)-length(replace(d,$old$ AND (c.id_usuario=p_usuario OR
   EXISTS(SELECT 1 FROM public.lancamentos l WHERE l.tipo_origem='Cartão' AND l.id_origem=c.id_cartao AND l.criado_por_id=p_usuario) OR
   EXISTS(SELECT 1 FROM public.recorrencias r WHERE r.tipo_origem='Cartão' AND r.id_origem=c.id_cartao AND (r.id_usuario=p_usuario OR r.criado_por_id=p_usuario)))$old$,''))=1*length($old$ AND (c.id_usuario=p_usuario OR
   EXISTS(SELECT 1 FROM public.lancamentos l WHERE l.tipo_origem='Cartão' AND l.id_origem=c.id_cartao AND l.criado_por_id=p_usuario) OR
   EXISTS(SELECT 1 FROM public.recorrencias r WHERE r.tipo_origem='Cartão' AND r.id_origem=c.id_cartao AND (r.id_usuario=p_usuario OR r.criado_por_id=p_usuario)))$old$),'Definição mudou: acessiveis';
 EXECUTE replace(d,$old$ AND (c.id_usuario=p_usuario OR
   EXISTS(SELECT 1 FROM public.lancamentos l WHERE l.tipo_origem='Cartão' AND l.id_origem=c.id_cartao AND l.criado_por_id=p_usuario) OR
   EXISTS(SELECT 1 FROM public.recorrencias r WHERE r.tipo_origem='Cartão' AND r.id_origem=c.id_cartao AND (r.id_usuario=p_usuario OR r.criado_por_id=p_usuario)))$old$,$new$ AND c.id_usuario=p_usuario$new$);
 SELECT pg_get_functiondef('mukirana_cartoes.lancamentos(uuid,uuid)'::regprocedure) INTO d;
 ASSERT length(d)-length(replace(d,$old$ OR l.criado_por_id=p_usuario$old$,''))=1*length($old$ OR l.criado_por_id=p_usuario$old$),'Definição mudou: lancamentos';
 EXECUTE replace(d,$old$ OR l.criado_por_id=p_usuario$old$,$new$$new$);
 SELECT pg_get_functiondef('mukirana_cartoes.dto(public.grupos_cartoes,uuid)'::regprocedure) INTO d;
 ASSERT length(d)-length(replace(d,$old$ OR EXISTS(SELECT 1 FROM public.lancamentos l WHERE l.tipo_origem='Cartão' AND l.id_origem=c.id_cartao AND l.criado_por_id=p_usuario)$old$,''))=1*length($old$ OR EXISTS(SELECT 1 FROM public.lancamentos l WHERE l.tipo_origem='Cartão' AND l.id_origem=c.id_cartao AND l.criado_por_id=p_usuario)$old$),'Definição mudou: dto';
 EXECUTE replace(d,$old$ OR EXISTS(SELECT 1 FROM public.lancamentos l WHERE l.tipo_origem='Cartão' AND l.id_origem=c.id_cartao AND l.criado_por_id=p_usuario)$old$,$new$$new$);
 SELECT pg_get_functiondef('public.rpc_cartoes_detalhar_v2(uuid,uuid,date,date)'::regprocedure) INTO d;
 ASSERT length(d)-length(replace(d,$old$ OR EXISTS(SELECT 1 FROM public.lancamentos l WHERE l.tipo_origem='Cartão' AND l.id_origem=c.id_cartao AND l.criado_por_id=p_usuario)$old$,''))=1*length($old$ OR EXISTS(SELECT 1 FROM public.lancamentos l WHERE l.tipo_origem='Cartão' AND l.id_origem=c.id_cartao AND l.criado_por_id=p_usuario)$old$),'Definição mudou: rpc_cartoes_detalhar_v2';
 EXECUTE replace(d,$old$ OR EXISTS(SELECT 1 FROM public.lancamentos l WHERE l.tipo_origem='Cartão' AND l.id_origem=c.id_cartao AND l.criado_por_id=p_usuario)$old$,$new$$new$);
 SELECT pg_get_functiondef('public.rpc_cartoes_previsoes_v2(uuid,date,date)'::regprocedure) INTO d;
 ASSERT length(d)-length(replace(d,$old$ OR EXISTS(SELECT 1 FROM public.recorrencias r WHERE r.tipo_origem='Cartão' AND r.id_origem=c.id_cartao AND (r.id_usuario=p_usuario OR r.criado_por_id=p_usuario))$old$,''))=1*length($old$ OR EXISTS(SELECT 1 FROM public.recorrencias r WHERE r.tipo_origem='Cartão' AND r.id_origem=c.id_cartao AND (r.id_usuario=p_usuario OR r.criado_por_id=p_usuario))$old$),'Definição mudou: rpc_cartoes_previsoes_v2';
 EXECUTE replace(d,$old$ OR EXISTS(SELECT 1 FROM public.recorrencias r WHERE r.tipo_origem='Cartão' AND r.id_origem=c.id_cartao AND (r.id_usuario=p_usuario OR r.criado_por_id=p_usuario))$old$,$new$$new$);
 SELECT pg_get_functiondef('public.rpc_cartoes_previsoes_v2(uuid,date,date)'::regprocedure) INTO d;
 ASSERT length(d)-length(replace(d,$old$ OR r.id_usuario=p_usuario OR r.criado_por_id=p_usuario$old$,''))=1*length($old$ OR r.id_usuario=p_usuario OR r.criado_por_id=p_usuario$old$),'Definição mudou: rpc_cartoes_previsoes_v2';
 EXECUTE replace(d,$old$ OR r.id_usuario=p_usuario OR r.criado_por_id=p_usuario$old$,$new$$new$);
 SELECT pg_get_functiondef('public.rpc_cartoes_previsoes_v2(uuid,date,date)'::regprocedure) INTO d;
 ASSERT length(d)-length(replace(d,$old$ OR l.criado_por_id=p_usuario$old$,''))=1*length($old$ OR l.criado_por_id=p_usuario$old$),'Definição mudou: rpc_cartoes_previsoes_v2';
 EXECUTE replace(d,$old$ OR l.criado_por_id=p_usuario$old$,$new$$new$);
 SELECT pg_get_functiondef('mukirana_cartoes.totais(uuid,uuid,date,date)'::regprocedure) INTO d;
 ASSERT length(d)-length(replace(d,$old$SELECT jsonb_build_object('registeredCents'$old$,''))=1*length($old$SELECT jsonb_build_object('registeredCents'$old$),'Definição mudou: totais';
 EXECUTE replace(d,$old$SELECT jsonb_build_object('registeredCents'$old$,$new$SELECT jsonb_build_object('monthRegisteredCents',(COALESCE(sum(registrado) FILTER(WHERE mes=p_fim),0)*100)::numeric(30,0)::text,'registeredCents'$new$);
END $patch$;
DO $check$
BEGIN
 ASSERT (SELECT hashes FROM mk_cartoes_v19_hashes) IS NOT DISTINCT FROM (SELECT jsonb_object_agg(name,hash) FROM (
 SELECT 'lancamentos' name,md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_lancamento)) hash FROM public.lancamentos t
 UNION ALL
 SELECT 'rateios' name,md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_rateio)) hash FROM public.rateios t
 UNION ALL
 SELECT 'pagamentos_faturas' name,md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_pagamento_fatura)) hash FROM public.pagamentos_faturas t
 UNION ALL
 SELECT 'contas' name,md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_conta)) hash FROM public.contas t
 UNION ALL
 SELECT 'acertos_rateios' name,md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_acerto_rateio)) hash FROM public.acertos_rateios t
 UNION ALL
 SELECT 'cartoes' name,md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_cartao)) hash FROM public.cartoes t
 UNION ALL
 SELECT 'grupos_cartoes' name,md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_grupo_cartao)) hash FROM public.grupos_cartoes t
 UNION ALL
 SELECT 'recorrencias' name,md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_recorrencia)) hash FROM public.recorrencias t
) x),'Dados existentes alterados';
 ASSERT NOT EXISTS(SELECT 1 FROM mk_cartoes_v19_acl b JOIN pg_proc p USING(oid) WHERE p.proacl IS DISTINCT FROM b.proacl OR p.prosecdef IS DISTINCT FROM b.prosecdef OR p.proconfig IS DISTINCT FROM b.proconfig),'Permissões e modo das funções devem permanecer iguais';
 ASSERT NOT EXISTS(SELECT 1 FROM mk_cartoes_v19_acl b JOIN pg_proc p USING(oid) WHERE p.prosecdef),'Preservar SECURITY INVOKER';
 ASSERT NOT EXISTS(SELECT 1 FROM mk_cartoes_v19_acl WHERE has_function_privilege('anon',oid,'EXECUTE') OR has_function_privilege('authenticated',oid,'EXECUTE') OR NOT has_function_privilege('service_role',oid,'EXECUTE')),'Preservar acesso exclusivo do serviço';
END $check$;
