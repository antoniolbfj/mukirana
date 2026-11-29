"""Interface real para partes zero; pedidos capturados em memória, sem banco real."""
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
import json,os
base=Path(__file__).resolve().with_name('rateios-v16-manual-browser.py');exec(base.read_text().split('results=[]')[0],globals());OUT=Path('/workspace/work/rateios-zero-v64');OUT.mkdir(parents=True,exist_ok=True)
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
    before=count();f.locator('#entry-form button[type=submit]').click();page.wait_for_function('(n)=>requests.filter(r=>r.type==="save").length>n',arg=before);req=page.evaluate('requests.filter(r=>r.type==="save").at(-1).value');assert {s['id']:s['cents'] for s in req['shares']}==expected,req['shares'];assert 'shareInputs' not in req;expect(f.locator('#entry-error')).to_contain_text('Teste local:')
   f.locator('[data-action=new]').first.click();f.locator('#entry-description').fill('Pagamento integral para outra pessoa');f.locator('#entry-amount').fill('100,00');f.locator('#entry-category').select_option(CAT);f.locator('#entry-sharing').check();f.locator('[data-person="'+B+'"]').check();assert values()=={A:'',B:''};checks+=1
   amount(A,'0,00');amount(B,'100,00');status('Pronto para salvar');send({A:'0',B:'10000'});checks+=1
   amount(A,'100,00');amount(B,'0,00');status('Pronto para salvar');send({A:'10000',B:'0'});checks+=1
   amount(A,'0,00');amount(B,'99,00');status('Faltam R$ 1,00');blocked('Faltam R$ 1,00');amount(B,'101,00');status('excede o total em R$ 1,00');blocked('excede o total');amount(B,'100,00');checks+=1
   amount(A,'-1');assert values()[A]=='-1' and values()[B]=='100,00';blocked('valores válidos');amount(A,'0,00');checks+=1
   f.locator('[data-share-mode=percent]').click();assert values()=={A:'0,00',B:'100,00'};send({A:'0',B:'10000'});checks+=1
   amount(A,'100,00');amount(B,'0,00');send({A:'10000',B:'0'});checks+=1
   amount(A,'0,00');amount(B,'99,00');status('Faltam 1,00% (R$ 1,00)');blocked('Faltam 1,00%');amount(B,'101,00');blocked('percentuais válidos');amount(B,'100,00');checks+=1
   # Uma parte em branco não é convertida silenciosamente em zero.
   amount(A,'');f.locator('[data-share-mode=amount]').click();assert values()[A]=='';blocked('parte de cada participante');amount(A,'0,00');send({A:'0',B:'10000'});checks+=1
   f.locator('#entry-amount').fill('120,00');assert values()=={A:'0,00',B:'100,00'};status('Faltam R$ 20,00');amount(B,'120,00');send({A:'0',B:'12000'});checks+=1
   f.locator('[data-person="'+D+'"]').check();blocked('parte de cada participante');amount(D,'0,00');send({A:'0',B:'12000',D:'0'});amount(B,'0,00');amount(D,'120,00');send({A:'0',B:'0',D:'12000'});checks+=1
   f.locator('[data-person="'+D+'"]').uncheck();assert values()=={A:'0,00',B:'0,00'};blocked('Faltam R$ 120,00');checks+=1
   f.locator('#entry-amount').fill('0,00');status('valor total maior que zero');blocked('valor');f.locator('#entry-amount').fill('0,03');amount(B,'0,03');send({A:'0',B:'3'});checks+=1
   f.locator('[data-share-mode=percent]').click();assert values()=={A:'0,00',B:'100,00'};send({A:'0',B:'3'});f.locator('#entry-amount').fill('0,01');amount(A,'50,00');amount(B,'50,00');send({A:'1',B:'0'});assert values()=={A:'50,00',B:'50,00'};checks+=1
   f.locator('#entry-amount').fill('100,00');amount(A,'0,00');amount(B,'100,00');f.locator('[data-share-mode=amount]').click();f.locator('#entry-amount').fill('120,00');f.locator('[data-close=panel]:visible').first.click();f.locator('[data-action=save-draft]').click();f.locator('[data-action=resume-draft]').click();assert values()=={A:'0,00',B:'100,00'};status('Faltam R$ 20,00');amount(B,'120,00');send({A:'0',B:'12000'});checks+=1
   # Zeros persistidos reaparecem preenchidos ao editar, inclusive após mudar a unidade.
   f.locator('[data-close=panel]:visible').first.click();f.locator('[data-action=discard]').click()
   e={'id':'50000000-5000-4000-8000-500000000001','version':1,'type':'expense','description':'Parte zero persistida','amountCents':'10000','date':'2026-11-10','competence':'2026-11','sourceKind':'Conta','origin':BANK,'destination':None,'category':CAT,'author':A,'financeOwner':A,'status':'done','classification':'variable','mode':'single','canEdit':True,'opening':False,'shares':[{'id':A,'name':'Pessoa A','cents':'0'},{'id':B,'name':'Pessoa B','cents':'10000'}]}
   row={'key':e['id']+':origin','entryId':e['id'],'inPeriod':True,'type':'expense','sharing':'shared','description':e['description'],'date':e['date'],'competence':'2026-11','account':BANK,'accountName':'Conta fictícia','category':CAT,'categoryName':'Categoria fictícia','categoryPath':[],'mode':'single','status':'done','amountCents':'10000','signedCents':'-10000','classification':'variable','canEdit':True,'special':''};item={**e,'type':'Despesa','myCents':'0','myCategory':CAT,'approval':'legacy','financeName':'Pessoa A'}
   page.evaluate('(v)=>{pack.entries=[v.e];pack.rows=[v.row];pack.rateios.items=[v.item];window.detail={entry:v.e,group:[v.e]};document.getElementById("app").contentWindow.postMessage({channel:"mk-lancamentos-live",type:"package",data:structuredClone(pack)},"*");}',{'e':e,'row':row,'item':item});f.locator('[data-rt-expand]').click();f.locator('[data-edit="'+e['id']+'"]').first.click();expect(f.locator('#entry-form')).to_be_visible();assert values()=={A:'0,00',B:'100,00'};send({A:'0',B:'10000'});f.locator('[data-share-mode=percent]').click();assert values()=={A:'0,00',B:'100,00'};checks+=1
   assert not errors,errors;assert f.locator('html').evaluate('(n)=>n.scrollWidth<=innerWidth'),device+' overflow';page.screenshot(path=str(OUT/(device+'-'+theme+'.png')),full_page=True);results.append({'device':device,'theme':theme,'checks':checks,'result':'PASS'});print(json.dumps(results[-1]),flush=True);c.close()
 browser.close()
(OUT/'browser.json').write_text(json.dumps(results,indent=2))
