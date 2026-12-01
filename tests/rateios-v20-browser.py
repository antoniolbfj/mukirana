"""Interface real com pagamentos fictícios em memória; não consulta ou escreve produção."""
from pathlib import Path
from datetime import datetime,timezone
from playwright.sync_api import sync_playwright,expect
import subprocess,json,os
ROOT=Path(__file__).resolve().parents[1];OUT=Path('/workspace/work/rateios-pagamentos-v67');OUT.mkdir(exist_ok=True)
APP=json.loads(subprocess.check_output(['node','tests/lancamentos-v3-gateway.cjs','render','["Lancamentos_Novo_App"]'],cwd=ROOT,text=True))['result']
A='10000000-1000-4000-8000-100000000001';B='10000000-1000-4000-8000-100000000002';BANK='40000000-4000-4000-8000-400000000001';OLD='30000000-3000-4000-8000-300000000001';EXISTING='50000000-5000-4000-8000-500000000001'
old={'id':OLD,'version':1,'side':'pay','other':B,'otherName':'Pessoa B','amountCents':'2500','date':None,'otherDate':'2026-10-26','status':'Efetivado','ownRegistered':False,'otherRegistered':True,'ownAccount':None,'ownEntry':None,'canAttach':True,'canCorrect':False,'canReject':False,'mode':'settlement','invoice':False}
balance={'id':B,'name':'Pessoa B','balanceCents':'-10000','payMaxCents':'10000','receiveMaxCents':'0','suggestedPayCents':'10000','suggestedReceiveCents':'0'}
summary={**balance,'movementCents':'-10000','openingCents':'0','closingCents':'-10000','incomeCents':'0','expenseCents':'10000','paidCents':'0','receivedCents':'0','adjustmentsCents':'0'}
pack={'user':{'id':A,'name':'Pessoa A'},'period':{'first':'2026-12-01','last':'2026-12-31','start':'2026-12','end':'2026-12'},'entries':[],'rows':[],'accounts':[{'id':BANK,'name':'Conta fictícia','kind':'Conta','owner':A,'type':'Consumo','active':True,'canUse':True}],'categories':[],'people':[{'id':A,'name':'Pessoa A'},{'id':B,'name':'Pessoa B'}],'groups':[],'history':[],'projects':[],'approvals':[],'rateiosSummary':{'balances':[summary]},'rateios':{'today':'2026-12-01','balances':[balance],'settlements':[old],'items':[],'approvals':[],'invitations':[]}}
def host(theme):
 app=APP.replace('<head>','<head><meta name="mukirana-theme" content="'+theme+'">')
 boot=r'''<script>window.pack=PACK;window.calls=[];window.operations=new Set();window.bankWrites=0;window.failAfterCommit=true;window.candidates=[{id:'50000000-5000-4000-8000-500000000001',description:'Pagamento fictício existente',date:'2026-12-01',origin:'40000000-4000-4000-8000-400000000001',amountCents:'2500',special:null}];
function update(){const paid=pack.rateios.settlements.filter(s=>s.date>='2026-12-01'&&s.ownRegistered).reduce((n,s)=>n+BigInt(s.amountCents),0n),net=paid-10000n;Object.assign(pack.rateiosSummary.balances[0],{incomeCents:String(paid),paidCents:String(paid),balanceCents:String(net),movementCents:String(net),closingCents:String(net)});Object.assign(pack.rateios.balances[0],{balanceCents:String(net),payMaxCents:String(net<0n?-net:0n),suggestedPayCents:String(net<0n?-net:0n),receiveMaxCents:String(net>0n?net:0n)});}
window.addEventListener('message',event=>{const m=event.data;if(m?.channel!=='mk-lancamentos-live')return;calls.push(m);let data=true,ok=true,error='';if(['load','reload'].includes(m.type))data=structuredClone(pack);if(m.type==='context')data={};if(['draft-load','views-load'].includes(m.type))data=m.type==='draft-load'?null:[];if(m.type==='candidates')data=structuredClone(candidates);
if(m.type==='rateio'){const r=m.value;if(!operations.has(r.operationId)){operations.add(r.operationId);if(!r.newPayment)throw Error('Unexpected old confirmation in new payment test');pack.rateios.settlements.push({id:r.id,version:1,side:'pay',other:r.other,otherName:'Pessoa B',amountCents:r.amountCents,date:r.date,otherDate:null,ownRegistered:true,otherRegistered:false,canAttach:false,canCorrect:true,status:'Aguardando_Credor',mode:'settlement'});if(!r.existingEntry)bankWrites++;update();if(failAfterCommit){failAfterCommit=false;ok=false;error='Resposta perdida depois de gravar (teste local).';}}}
event.source.postMessage({channel:m.channel,requestId:m.requestId,ok,data,error},'*');});document.getElementById('app').srcdoc=APP;</script>'''.replace('PACK',json.dumps(pack).replace('<','\\u003c')).replace('APP',json.dumps(app).replace('<','\\u003c'))
 return '<html><head><meta name="viewport" content="width=device-width,initial-scale=1"></head><body style="margin:0"><iframe id="app" style="width:100%;height:100vh;border:0"></iframe>'+boot+'</body></html>'
results=[]
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True)
 for device,w,h,ua in [('desktop',1440,1000,None),('tablet',820,1180,'Mozilla/5.0 (iPad; CPU OS 17_0 like Mac OS X) AppleWebKit/605.1.15'),('phone',390,844,'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148')]:
  for theme in ['claro','escuro','sepia']:
   if os.environ.get('MUKIRANA_DEVICE') and os.environ['MUKIRANA_DEVICE']!=device:continue
   if os.environ.get('MUKIRANA_THEME') and os.environ['MUKIRANA_THEME']!=theme:continue
   opts={'viewport':{'width':w,'height':h},'locale':'pt-BR'}
   if ua:opts.update(user_agent=ua,has_touch=True)
   context=browser.new_context(**opts);page=context.new_page();page.set_default_timeout(12000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.clock.set_fixed_time(datetime(2026,12,1,13,30,tzinfo=timezone.utc));page.route('https://mukirana.test/**',lambda route:route.fulfill(body=host(theme),content_type='text/html; charset=utf-8'));page.goto('https://mukirana.test/');f=page.frame_locator('#app');f.locator('#hub-tools').wait_for();f.locator('#ln-approvals').click();expect(f.locator('#rt-workspace')).to_be_visible();checks=0
   expect(f.locator('[data-rt-pay]')).to_have_text('Novo pagamento');assert f.locator('[data-rt-settlement]').count()==0;checks+=1
   f.locator('.rt-payment-pending summary').click();expect(f.locator('.rt-payment-pending')).to_contain_text('Fora do período selecionado');expect(f.locator('.rt-payment-pending')).to_contain_text('26/10/2026');f.locator('[data-rt-attach]').click();expect(f.get_by_role('heading',name='Completar pagamento anterior',exact=True)).to_have_text('Completar pagamento anterior');expect(f.locator('#entry-amount')).to_have_value('25,00');assert f.locator('#entry-amount').evaluate('(n)=>n.readOnly');expect(f.locator('#entry-date')).to_have_value('26/10/2026');f.locator('[data-close="panel"]').first.click();f.locator('[data-action="discard"]').click();checks+=1
   for index,expected in enumerate(['75,00','50,00','25,00','0,00','25,00']):
    f.locator('[data-rt-pay]').click();expect(f.get_by_role('heading',name='Novo pagamento de rateio',exact=True)).to_be_visible();assert not f.locator('#entry-amount').evaluate('(n)=>n.readOnly');expect(f.locator('#entry-date')).to_have_value('01/12/2026');f.locator('#entry-amount').fill('25,00');f.locator('#entry-form button[type=submit]').click()
    if index==0:expect(f.locator('#entry-error')).to_contain_text('Resposta perdida');f.locator('#entry-form button[type=submit]').click()
    f.locator('#entry-form').wait_for(state='detached');expect(f.locator('[data-rt-total="balance"]')).to_contain_text(expected);assert page.evaluate('bankWrites')==index+1;request=page.evaluate('calls.filter(c=>c.type==="rateio").at(-1).value');assert request['newPayment'] and request['id']!=OLD and request['date']=='2026-12-01';checks+=1
   expect(f.locator('.rt-balances')).to_contain_text('Saldo credor');assert page.evaluate('(old)=>pack.rateios.settlements.find(s=>s.id===old).ownRegistered',OLD)==False;checks+=1
   requests=page.evaluate('calls.filter(c=>c.type==="rateio").map(c=>c.value)');assert requests[0]['id']==requests[1]['id'] and requests[0]['operationId']==requests[1]['operationId'];assert len(set(r['id'] for r in requests))==5;checks+=1
   # Mesmo zerado/credor, continua possível outro pagamento com valor editável.
   f.locator('[data-rt-pay]').click();expect(f.locator('#entry-amount')).to_have_value('');f.locator('#entry-amount').fill('0,00');before=page.evaluate('calls.filter(c=>c.type==="rateio").length');f.locator('#entry-form button[type=submit]').click();expect(f.locator('#entry-error')).to_contain_text('valor positivo');assert before==page.evaluate('calls.filter(c=>c.type==="rateio").length');checks+=1
   f.locator('#entry-amount').fill('25,00');f.locator('#entry-date').fill('31/11/2026');f.locator('#entry-form button[type=submit]').click();expect(f.locator('#entry-error')).to_contain_text('data válida');assert before==page.evaluate('calls.filter(c=>c.type==="rateio").length');checks+=1
   # Vincular um lançamento existente continua disponível no novo pagamento.
   f.locator('#rt-existing').select_option(EXISTING);expect(f.locator('#entry-amount')).to_have_value('25,00');expect(f.locator('#entry-date')).to_have_value('01/12/2026');f.locator('#entry-form button[type=submit]').click();f.locator('#entry-form').wait_for(state='detached');assert page.evaluate('bankWrites')==5;assert page.evaluate('calls.filter(c=>c.type==="rateio").at(-1).value.existingEntry')==EXISTING;checks+=1
   assert not errors,errors
   f.locator('.rt-payment-pending summary').click();page.screenshot(path=str(OUT/(device+'-'+theme+'.png')),full_page=True);results.append({'device':device,'theme':theme,'checks':checks,'result':'PASS'});print(json.dumps(results[-1]),flush=True);context.close()
 browser.close()
(OUT/'browser.json').write_text(json.dumps(results,indent=2))
