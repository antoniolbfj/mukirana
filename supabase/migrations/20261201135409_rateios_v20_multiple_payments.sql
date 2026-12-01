-- Novos pagamentos explícitos não são substituídos por confirmações antigas.
-- Preservar replay, confirmação pelo mesmo ID, permissões e histórico financeiro.
SET LOCAL lock_timeout='5s';
SET LOCAL statement_timeout='20s';
LOCK TABLE public.lancamentos,public.rateios,public.pagamentos_faturas,public.contas,public.acertos_rateios IN SHARE MODE;
CREATE TEMP TABLE mk_rateios_v20_before ON COMMIT DROP AS SELECT jsonb_build_object('l',(SELECT md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_lancamento)) FROM public.lancamentos t),'r',(SELECT md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_rateio)) FROM public.rateios t),'p',(SELECT md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_pagamento_fatura)) FROM public.pagamentos_faturas t),'c',(SELECT md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_conta)) FROM public.contas t),'a',(SELECT md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_acerto_rateio)) FROM public.acertos_rateios t)) AS hashes, pg_get_functiondef('public.rpc_rateios_mutar_v4(uuid,uuid,jsonb)'::regprocedure) definition,proacl,prosecdef,proconfig FROM pg_proc WHERE oid='public.rpc_rateios_mutar_v4(uuid,uuid,jsonb)'::regprocedure;
DO $patch$
DECLARE d text;
BEGIN
 SELECT definition INTO d FROM mk_rateios_v20_before;
 ASSERT length(d)-length(replace(d,$old$  IF action='settle-reject' THEN$old$,''))=length($old$  IF action='settle-reject' THEN$old$),'Definição de acertos mudou; revisar antes de substituir';
 d:=replace(d,$old$  IF action='settle-reject' THEN$old$,$new$  IF p_request ? 'newPayment' AND (jsonb_typeof(p_request->'newPayment') IS DISTINCT FROM 'boolean' OR (p_request->'newPayment'='true'::jsonb AND (action<>'settle' OR side<>'pay' OR existe))) THEN RAISE EXCEPTION 'RT:invalid_request';END IF;
  IF action='settle-reject' THEN$new$);
 ASSERT length(d)-length(replace(d,$old$IF NOT existe AND NULLIF(p_request->>'existingInvoice','') IS NULL AND EXISTS($old$,''))=length($old$IF NOT existe AND NULLIF(p_request->>'existingInvoice','') IS NULL AND EXISTS($old$),'Definição de acertos mudou; revisar antes de substituir';
 d:=replace(d,$old$IF NOT existe AND NULLIF(p_request->>'existingInvoice','') IS NULL AND EXISTS($old$,$new$IF NOT existe AND NULLIF(p_request->>'existingInvoice','') IS NULL AND NOT(side='pay' AND COALESCE(p_request->'newPayment'='true'::jsonb,false)) AND EXISTS($new$);
 ASSERT length(d)-length(replace(d,$old$IF amount>maximum THEN RAISE EXCEPTION 'RT:debt_limit';END IF;$old$,''))=length($old$IF amount>maximum THEN RAISE EXCEPTION 'RT:debt_limit';END IF;$old$),'Definição de acertos mudou; revisar antes de substituir';
 d:=replace(d,$old$IF amount>maximum THEN RAISE EXCEPTION 'RT:debt_limit';END IF;$old$,$new$IF amount>maximum AND NOT(side='pay' AND COALESCE(p_request->'newPayment'='true'::jsonb,false)) THEN RAISE EXCEPTION 'RT:debt_limit';END IF;$new$);
 EXECUTE d;
END $patch$;
DO $check$
BEGIN
 ASSERT (SELECT hashes FROM mk_rateios_v20_before) IS NOT DISTINCT FROM jsonb_build_object('l',(SELECT md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_lancamento)) FROM public.lancamentos t),'r',(SELECT md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_rateio)) FROM public.rateios t),'p',(SELECT md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_pagamento_fatura)) FROM public.pagamentos_faturas t),'c',(SELECT md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_conta)) FROM public.contas t),'a',(SELECT md5(string_agg(to_jsonb(t)::text,'' ORDER BY id_acerto_rateio)) FROM public.acertos_rateios t)),'Dados financeiros alterados';
 ASSERT NOT EXISTS(SELECT 1 FROM mk_rateios_v20_before b JOIN pg_proc p ON p.oid='public.rpc_rateios_mutar_v4(uuid,uuid,jsonb)'::regprocedure WHERE p.proacl IS DISTINCT FROM b.proacl OR p.prosecdef IS DISTINCT FROM b.prosecdef OR p.proconfig IS DISTINCT FROM b.proconfig),'Permissões e configuração devem permanecer iguais';
 ASSERT NOT (SELECT prosecdef FROM pg_proc WHERE oid='public.rpc_rateios_mutar_v4(uuid,uuid,jsonb)'::regprocedure),'Preservar SECURITY INVOKER';
 ASSERT NOT has_function_privilege('anon','public.rpc_rateios_mutar_v4(uuid,uuid,jsonb)','EXECUTE') AND NOT has_function_privilege('authenticated','public.rpc_rateios_mutar_v4(uuid,uuid,jsonb)','EXECUTE') AND has_function_privilege('service_role','public.rpc_rateios_mutar_v4(uuid,uuid,jsonb)','EXECUTE'),'Preservar acesso exclusivo do serviço';
END $check$;
