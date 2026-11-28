"""Formulário real; dados fictícios em memória; requisições interceptadas, sem banco."""
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
import subprocess,json,os
ROOT=Path(__file__).resolve().parents[1];OUT=Path('/workspace/work/rateio-manual-v62');OUT.mkdir(parents=True,exist_ok=True)
r=subprocess.run(['node','tests/lancamentos-v3-gateway.cjs','render','["Lancamentos_Novo_App"]'],cwd=ROOT,text=True,capture_output=True,check=True);APP=json.loads(r.stdout)['result']
A='10000000-1000-4000-8000-100000000001';B='10000000-1000-4000-8000-100000000002';D='10000000-1000-4000-8000-100000000003';BANK='40000000-4000-4000-8000-400000000001';CAT='20000000-2000-4000-8000-200000000001'
PACK={'user':{'id':A,'name':'Pessoa A'},'period':{'first':'2026-11-01','last':'2026-11-30','start':'2026-11','end':'2026-11'},'rows':[],'entries':[],'accounts':[{'id':BANK,'name':'Conta fictícia','kind':'Conta','type':'Consumo','owner':A,'canUse':True,'active':True}],'categories':[{'id':CAT,'name':'Categoria fictícia','type':'Despesa','active':True}],'people':[{'id':A,'name':'Pessoa A'},{'id':B,'name':'Pessoa B'},{'id':D,'name':'Pessoa C'}],'groups':[],'projects':[],'favorites':[],'history':[],'approvals':[],'rateiosSummary':{'balances':[]},'rateios':{'balances':[],'items':[],'settlements':[],'approvals':[],'invitations':[]}}
def host(theme):
 app=APP.replace('<head>','<head><meta name="mukirana-theme" content="'+theme+'">')
 boot='''<script>window.pack=PACK;window.requests=[];window.detail=null;window.addEventListener('message',e=>{if(e.data?.channel!=='mk-lancamentos-live')return;const m=e.data;requests.push(m);let data=true,ok=true,error='';if(['load','reload'].includes(m.type))data=structuredClone(pack);if(m.type==='draft-load')data=null;if(m.type==='views-load')data=[];if(m.type==='context')data={};if(m.type==='detail')data=window.detail;if(m.type==='save'){ok=false;error='Teste local: envio capturado, nenhum dado gravado.';}e.source.postMessage({channel:m.channel,requestId:m.requestId,ok,data,error},'*');});document.getElementById('app').srcdoc=APP;</script>'''.replace('PACK',json.dumps(PACK).replace('<','\\u003c')).replace('APP',json.dumps(app).replace('<','\\u003c'))
 return '<html><head><meta name="viewport" content="width=device-width,initial-scale=1"></head><body style="margin:0"><iframe id="app" style="border:0;width:100%;height:100vh"></iframe>'+boot+'</body></html>'
results=[]
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True)
 for device,w,h,ua in [('desktop',1440,1000,None),('tablet',820,1180,'Mozilla/5.0 (iPad; CPU OS 17_0 like Mac OS X) AppleWebKit/605.1.15'),('phone',390,844,'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148')]:
  for theme in ['claro','escuro','sepia']:
   if os.environ.get('MUKIRANA_DEVICE') and os.environ['MUKIRANA_DEVICE']!=device:continue
   if os.environ.get('MUKIRANA_THEME') and os.environ['MUKIRANA_THEME']!=theme:continue
   opts={'viewport':{'width':w,'height':h},'locale':'pt-BR'}
   if ua:opts.update(user_agent=ua,has_touch=True)
   c=browser.new_context(**opts);page=c.new_page();page.set_default_timeout(10000);page.route('https://mukirana.test/**',lambda route:route.fulfill(body=host(theme),content_type='text/html; charset=utf-8'));errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto('https://mukirana.test/');f=page.frame_locator('#app');f.locator('#hub-tools').wait_for();checks=0
   def amount(who,value):f.locator('[data-share-value="'+who+'"]').fill(value)
   def values():return f.locator('[data-share-value]').evaluate_all('(ns)=>Object.fromEntries(ns.map(n=>[n.dataset.shareValue,n.value]))')
   def status(text):expect(f.locator('#share-status')).to_contain_text(text)
   def count():return page.evaluate('requests.filter(r=>r.type==="save").length')
   def blocked(text):
    before=count();f.locator('#entry-form button[type=submit]').click();expect(f.locator('#entry-error')).to_contain_text(text);assert count()==before
   def send(expected):
    before=count();f.locator('#entry-form button[type=submit]').click();page.wait_for_function('(n)=>requests.filter(r=>r.type==="save").length>n',arg=before);req=page.evaluate('requests.filter(r=>r.type==="save").at(-1).value');assert {s['id']:s['cents'] for s in req['shares']}==expected,req['shares'];assert 'shareInputs' not in req and 'shareInputMode' not in req;expect(f.locator('#entry-error')).to_contain_text('Teste local:');return req
   f.locator('[data-action=new]').first.click();f.locator('#entry-description').fill('Despesa fictícia');f.locator('#entry-amount').fill('100,00');f.locator('#entry-category').select_option(CAT);f.locator('#entry-sharing').check();f.locator('[data-person="'+B+'"]').check();assert values()=={A:'',B:''};status('Faltam R$ 100,00');checks+=1
   amount(A,'70,00');assert values()[B]=='';status('Faltam R$ 30,00');assert f.locator('[data-share-value="'+A+'"]').evaluate('(n)=>document.activeElement===n');checks+=1
   amount(B,'20,00');status('Faltam R$ 10,00');blocked('Faltam R$ 10,00');amount(B,'30,00');status('Pronto para salvar');expect(f.locator('#entry-error')).to_be_empty();send({A:'7000',B:'3000'});checks+=1
   f.locator('#entry-amount').fill('120,00');assert values()=={A:'70,00',B:'30,00'};status('Faltam R$ 20,00');checks+=1
   amount(B,'60,00');status('excede o total em R$ 10,00');blocked('excede o total em R$ 10,00');assert values()[A]=='70,00';amount(B,'50,00');send({A:'7000',B:'5000'});checks+=1
   f.locator('[data-person="'+D+'"]').check();assert values()=={A:'70,00',B:'50,00',D:''};blocked('parte de cada participante');f.locator('#entry-amount').fill('100,00');amount(A,'50,00');amount(B,'30,00');amount(D,'20,00');assert values()=={A:'50,00',B:'30,00',D:'20,00'};send({A:'5000',B:'3000',D:'2000'});checks+=1
   f.locator('[data-person="'+D+'"]').uncheck();assert values()=={A:'50,00',B:'30,00'};status('Faltam R$ 20,00');checks+=1
   amount(A,'60,00');f.locator('[data-share-mode=percent]').click();expect(f.locator('[data-share-mode=percent]')).to_have_attribute('aria-pressed','true');amount(A,'75,00');amount(B,'20,00');status('Faltam 5,00% (R$ 5,00)');blocked('Faltam 5,00%');assert values()[A]=='75,00';amount(B,'25,00');send({A:'7500',B:'2500'});checks+=1
   amount(B,'30,00');status('excedem 100% em 5,00%');blocked('excedem 100%');amount(B,'25,00');f.locator('[data-share-mode=amount]').click();assert values()=={A:'75,00',B:'25,00'};checks+=1
   amount(A,'abc');assert values()[A]=='abc' and values()[B]=='25,00';blocked('valores válidos');amount(A,'75,00');checks+=1
   f.locator('[data-share-mode=equal]').click();assert values()=={A:'50,00',B:'50,00'};f.locator('#entry-amount').fill('120,00');assert values()=={A:'50,00',B:'50,00'};status('Faltam R$ 20,00');checks+=1
   f.locator('#entry-amount').fill('100,00');amount(A,'70,00');amount(B,'20,00');f.locator('#rt-inline [data-close=panel]').first.click();f.locator('[data-action=save-draft]').click();expect(f.locator('#rt-inline')).to_be_hidden();f.locator('[data-action=resume-draft]').click();expect(f.locator('#entry-form')).to_be_visible();assert values()=={A:'70,00',B:'20,00'};status('Faltam R$ 10,00');checks+=1
   amount(B,'30,00');f.locator('[data-share-value="'+A+'"]').focus();f.locator('[data-share-value="'+A+'"]').press('Tab');assert f.locator('[data-person="'+B+'"]').evaluate('(n)=>document.activeElement===n');checks+=1
   f.locator('#entry-amount').fill('100,01');f.locator('[data-share-mode=percent]').click();amount(A,'50,00');amount(B,'50,00');send({A:'5001',B:'5000'});assert values()=={A:'50,00',B:'50,00'};checks+=1
   f.locator('#entry-amount').fill('0,03');assert values()=={A:'50,00',B:'50,00'};send({A:'2',B:'1'});checks+=1
   amount(A,'101,00');assert values()[A]=='101,00' and values()[B]=='50,00';blocked('percentuais válidos');checks+=1
   # Sem rateio: o formulário continua enviando uma despesa comum.
   f.locator('#entry-sharing').uncheck();f.locator('#entry-amount').fill('100,00');send({});checks+=1
   # Editar um rateio desigual já existente preserva a divisão e indica a diferença.
   f.locator('[data-close=panel]:visible').first.click();f.locator('[data-action=discard]').click();expect(f.locator('#rt-inline')).to_be_hidden()
   e={'id':'50000000-5000-4000-8000-500000000001','version':1,'type':'expense','description':'Rateio fictício existente','amountCents':'10000','date':'2026-11-10','competence':'2026-11','sourceKind':'Conta','origin':BANK,'destination':None,'category':CAT,'author':A,'financeOwner':A,'status':'done','classification':'variable','mode':'single','canEdit':True,'opening':False,'shares':[{'id':A,'name':'Pessoa A','cents':'7000'},{'id':B,'name':'Pessoa B','cents':'3000'}]}
   row={'key':e['id']+':origin','entryId':e['id'],'inPeriod':True,'type':'expense','sharing':'shared','description':e['description'],'date':e['date'],'competence':'2026-11','account':BANK,'accountName':'Conta fictícia','category':CAT,'categoryName':'Categoria fictícia','categoryPath':[],'mode':'single','status':'done','amountCents':'10000','signedCents':'-10000','classification':'variable','canEdit':True,'special':''}
   item={**e,'type':'Despesa','myCents':'7000','myCategory':CAT,'approval':'legacy','financeName':'Pessoa A'}
   page.evaluate('(v)=>{pack.entries=[v.e];pack.rows=[v.row];pack.rateios.items=[v.item];window.detail={entry:v.e,group:[v.e]};document.getElementById("app").contentWindow.postMessage({channel:"mk-lancamentos-live",type:"package",data:structuredClone(pack)},"*");}',{'e':e,'row':row,'item':item})
   f.locator('[data-rt-expand]').click();f.locator('[data-edit="'+e['id']+'"]').click();expect(f.locator('#entry-form')).to_be_visible();assert values()=={A:'70,00',B:'30,00'};expect(f.locator('[data-share-mode=amount]')).to_have_attribute('aria-pressed','true');f.locator('#entry-amount').fill('120,00');assert values()=={A:'70,00',B:'30,00'};status('Faltam R$ 20,00');amount(B,'50,00');send({A:'7000',B:'5000'});checks+=1
   assert f.locator('html').evaluate('(n)=>n.scrollWidth<=innerWidth'),device+' overflow';assert not errors,errors;page.screenshot(path=str(OUT/(device+'-'+theme+'.png')),full_page=True);results.append({'device':device,'theme':theme,'checks':checks,'result':'PASS'});print(json.dumps(results[-1]),flush=True);c.close()
 browser.close()
(OUT/'browser.json').write_text(json.dumps(results,indent=2))
