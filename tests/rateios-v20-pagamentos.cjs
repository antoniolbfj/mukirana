// Integração real Apps Script/PostgreSQL exclusivamente local, sem dados de produção.
const assert=require('node:assert/strict'),crypto=require('node:crypto'),cp=require('node:child_process'),util=require('node:util');
const {ctx,sql,actors}=require('./lancamentos-v3-gateway.cjs');assert.equal(process.env.MUKIRANA_TEST_DB,'rateios_v4_browser');
const id=()=>crypto.randomUUID(),A=actors.owner,B=actors.additional,bank='40000000-4000-4000-8000-400000000001',bankB='40000000-4000-4000-8000-400000000002',cat=sql("select id_categoria from categorias where nome='Categoria teste' limit 1"),date='2026-12-01';let checks=0;
const eq=(a,b)=>{assert.deepEqual(JSON.parse(JSON.stringify(a)),JSON.parse(JSON.stringify(b)));checks++;},bad=(f,re)=>{assert.throws(f,re);checks++;};
sql('delete from acertos_rateios;delete from rateios;');
function debt(cents,day){ctx.lancamentosNovoSalvar('owner-token',{id:id(),operationId:id(),version:0,type:'expense',description:'Rateio fictício com pagamentos sucessivos',amountCents:String(cents*2),date:day,origin:bank,category:cat,classification:'variable',mode:'single',status:'done',shares:[{id:A,cents:String(cents)},{id:B,cents:String(cents)}]});}
const balance=()=>ctx.rateiosNovoListar('owner-token',{Mes_Selecionado:'2026-12',Considerar_Historico_Anterior:true}).balances.find(b=>b.id===B).balanceCents;
const request=(amount,extra={})=>({action:'settle',id:id(),entryId:id(),operationId:id(),version:0,side:'pay',other:A,amountCents:String(amount),date,account:bankB,newPayment:true,...extra});
const mutate=(token,r)=>ctx.rateiosNovoMutar(token,r).settlement;
const accept=s=>mutate('owner-token',{action:'settle',id:s.id,entryId:id(),operationId:id(),version:s.version,side:'receive',other:B,amountCents:s.amountCents,date,account:bank});
debt(1484,'2026-10-26');const old=mutate('owner-token',{action:'settle',id:id(),entryId:id(),operationId:id(),version:0,side:'receive',other:B,amountCents:'1484',date:'2026-10-26',account:bank});eq(balance(),'0');debt(10000,date);eq(balance(),'10000');
// A pendência antiga de mesmo valor permanece intacta. Cada ID novo representa um pagamento.
const oldBefore=sql("select to_jsonb(a) from acertos_rateios a where id_acerto_rateio='"+old.id+"'");
const payments=[];for(const [amount,expected] of [[1484,'8516'],[1484,'7032'],[3032,'4000'],[4000,'0'],[500,'-500'],[500,'-1000']]){const req=request(amount),p=mutate('additional-token',req);payments.push(p);eq(balance(),expected);const count=sql('select count(*) from lancamentos');mutate('additional-token',req);eq(sql('select count(*) from lancamentos'),count);eq(balance(),expected);}
eq(sql("select to_jsonb(a) from acertos_rateios a where id_acerto_rateio='"+old.id+"'"),oldBefore);eq(payments.length,6);
bad(()=>mutate('owner-token',{...request(1484),side:'receive',other:B,account:bank,newPayment:false}),/acerto enviado/);
// Receber confirma os mesmos IDs e só acrescenta a ponta real de caixa.
for(const p of payments){const before=balance(),received=accept(p);eq(received.id,p.id);eq(balance(),before);eq(received.ownRegistered,true);eq(received.otherRegistered,true);eq(sql("select count(*) from lancamentos l join acertos_rateios a on l.id_lancamento=a.id_lancamento_recebimento where a.id_acerto_rateio='"+p.id+"'"),'1');}
bad(()=>mutate('owner-token',{...request(500),side:'receive',other:B,account:bank,newPayment:false}),/já foi registrado/);
eq(balance(),'-1000');eq(sql("select sum(valor)*100 from acertos_rateios where id_usuario_devedor='"+B+"' and id_usuario_credor='"+A+"' and id_acerto_rateio<>'"+old.id+"'"),'11000.00');
// Os totais usados pela tela e pelo Painel respeitam o recorte mensal/histórico.
for(const history of [false,true]){const pack=ctx.lancamentosNovoListar('additional-token',{Mes_Selecionado:'2026-12',Considerar_Historico_Anterior:history});const statement=ctx.lancamentosNovoRegras_().rateioStatement(pack.rateiosSummary,pack.period.first);eq(statement.resultCents,'1000');}
// Pode completar uma ponta antiga separadamente, sem repetir o abatimento acumulado.
mutate('additional-token',{...request(1484),id:old.id,version:old.version,newPayment:false});eq(balance(),'-1000');eq(sql("select id_lancamento_recebimento is not null and id_lancamento_pagamento is not null from acertos_rateios where id_acerto_rateio='"+old.id+"'"),'t');
// Ainda são rejeitados valores inválidos e operações que não pertencem ao usuário.
for(const amount of ['0','-1','1.2'])bad(()=>mutate('additional-token',request(amount)),/Valor|Revise/);
bad(()=>mutate('additional-token',request(1,{newPayment:'true'})),/pagamento inválida/);
bad(()=>mutate('owner-token',{...request(1),side:'receive',other:B,account:bank}),/Revise/);
bad(()=>mutate('additional-token',request(1,{date:'2099-01-01'})),/hoje/);
bad(()=>mutate('additional-token',request(1,{account:bank})),/conta/);
bad(()=>mutate('invalid',request(1)),/expirada/);
// Vincular saída bancária própria existente não duplica o lançamento.
const existing=id();ctx.lancamentosNovoSalvar('additional-token',{id:existing,operationId:id(),version:0,type:'expense',description:'Pagamento real fictício já registrado',amountCents:'100',date,origin:bankB,category:cat,classification:'variable',mode:'single',status:'done',shares:[]});const count=sql('select count(*) from lancamentos');const linked=mutate('additional-token',request(100,{existingEntry:existing}));eq(sql('select count(*) from lancamentos'),count);eq(linked.ownEntry,existing);eq(balance(),'-1100');bad(()=>mutate('additional-token',request(100,{existingEntry:existing})),/não corresponde/);
for(const role of ['anon','authenticated'])eq(sql("select has_function_privilege('"+role+"','public.rpc_rateios_mutar_v4(uuid,uuid,jsonb)','execute')"),'f');eq(sql("select prosecdef from pg_proc where oid='public.rpc_rateios_mutar_v4(uuid,uuid,jsonb)'::regprocedure"),'f');
(async()=>{
 // O mesmo envio concorrente continua sendo uma única operação, mesmo com newPayment.
 const run=util.promisify(cp.execFile),same=request(100),before=Number(sql('select count(*) from acertos_rateios')),responses=await Promise.all([0,1].map(()=>run(process.execPath,['tests/lancamentos-v3-gateway.cjs','rateiosNovoMutar',JSON.stringify(['additional-token',same])],{cwd:process.cwd(),env:process.env})));eq(responses.map(r=>JSON.parse(r.stdout).ok),[true,true]);eq(Number(sql('select count(*) from acertos_rateios')),before+1);eq(balance(),'-1200');
 console.log(JSON.stringify({checks,result:'PASS',coverage:'six payments; same values and dates; partial/full/excess; old pending untouched; receipt confirms same ID once; month/history; link existing bank leg; replay/concurrent retry; invalid dates/amounts/permissions; no production DML'}));
})().catch(e=>{console.error(e);process.exitCode=1;});
