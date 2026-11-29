"""Interface real com DTOs fictícios e gateway em memória; não acessa produção."""
from pathlib import Path
from datetime import datetime,timezone
from playwright.sync_api import sync_playwright,expect
import subprocess,json,os
ROOT=Path(__file__).resolve().parents[1];OUT=Path('/workspace/work/cartoes-inline-v66');OUT.mkdir(exist_ok=True)
def render(name):
 r=subprocess.run(['node','tests/lancamentos-v3-gateway.cjs','render',json.dumps([name])],cwd=ROOT,text=True,capture_output=True,check=True);return json.loads(r.stdout)['result']
fixtures=json.loads(subprocess.check_output(['node','tests/lancamentos-v17-filtros-fixture.cjs'],cwd=ROOT,text=True));PACK=fixtures['owner'];ID=next(e['id'] for e in PACK['entries'] if e['description']=='Despesa fictícia 1');APP=render('Lancamentos_Novo_App')
def host(theme):
 app=APP.replace('<head>','<head><meta name="mukirana-theme" content="'+theme+'">')
 script=r'''<script>window.pack=PACK;window.requests=[];window.failNext=false;window.savedDraft=null;
function update(e){for(const r of pack.rows.filter(r=>r.entryId===e.id)){r.description=e.description;r.date=e.date;r.status=e.status;r.amountCents=e.amountCents;r.signedCents=e.type==='expense'?'-'+e.amountCents:e.amountCents;r.category=e.displayCategory||e.category;r.categoryName=pack.categories.find(c=>c.id===r.category)?.name||'';r.account=e.origin;r.accountName=pack.accounts.find(a=>a.id===e.origin)?.name||'';r.searchText=e.description;r.version=e.version;}}
window.addEventListener('message',event=>{if(event.data?.channel!=='mk-lancamentos-live')return;const m=event.data;requests.push(m);let data=true,ok=true,error='';
if(['load','reload'].includes(m.type))data=structuredClone(pack);if(m.type==='draft-load')data=savedDraft;if(m.type==='draft-save')savedDraft=m.value;if(m.type==='views-load')data=[];if(m.type==='context')data={};
if(m.type==='detail'){const e=pack.entries.find(e=>e.id===m.value);data={entry:structuredClone(e),group:[structuredClone(e)]};}
if(m.type==='save'){if(failNext){failNext=false;ok=false;error='Os dados foram alterados. Atualize a lista.';}else{let e=pack.entries.find(e=>e.id===m.value.id);if(!e){e={...m.value,canEdit:true,canCategorize:true,shares:[],displayCategory:m.value.category};pack.entries.push(e);}Object.assign(e,m.value,{version:e.version+1});update(e);data={pendingApproval:!!e.shares?.length};}}
if(m.type==='hub'){for(const selected of m.value.selected){const e=pack.entries.find(e=>e.id===selected.id);e.category=e.displayCategory=m.value.value;e.categoryVersion=(e.categoryVersion||0)+1;update(e);}data={};}
if(m.type==='action'){const e=pack.entries.find(e=>e.id===m.value.id);if(m.value.action==='delete'){pack.entries=pack.entries.filter(x=>x!==e);pack.rows=pack.rows.filter(r=>r.entryId!==e.id);}else{e.status=m.value.status;update(e);}data={};}
event.source.postMessage({channel:m.channel,requestId:m.requestId,ok,data,error},'*');});document.getElementById('app').srcdoc=APP;</script>'''.replace('PACK',json.dumps(PACK).replace('<','\\u003c')).replace('APP',json.dumps(app).replace('<','\\u003c'))
 return '<html><head><meta name="viewport" content="width=device-width,initial-scale=1"></head><body style="margin:0"><iframe id="app" style="width:100%;height:100vh;border:0"></iframe>'+script+'</body></html>'
results=[]
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True)
 for device,w,h,ua in [('desktop',1440,1000,None),('tablet',820,1180,'Mozilla/5.0 (iPad; CPU OS 17_0 like Mac OS X) AppleWebKit/605.1.15'),('phone',390,844,'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148')]:
  for theme in ['claro','escuro','sepia']:
   if os.environ.get('MUKIRANA_DEVICE') and os.environ['MUKIRANA_DEVICE']!=device:continue
   if os.environ.get('MUKIRANA_THEME') and os.environ['MUKIRANA_THEME']!=theme:continue
   opts={'viewport':{'width':w,'height':h},'locale':'pt-BR'}
   if ua:opts.update(user_agent=ua,has_touch=True)
   context=browser.new_context(**opts);page=context.new_page();page.set_default_timeout(10000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.clock.set_fixed_time(datetime(2026,11,28,12,tzinfo=timezone.utc));page.route('https://mukirana.test/**',lambda route:route.fulfill(body=host(theme),content_type='text/html; charset=utf-8'));page.goto('https://mukirana.test/');f=page.frame_locator('#app');f.locator('#hub-tools').wait_for();checks=0
   row=f.locator('[data-key^="'+ID+':"]')
   def cell(field):return row.locator('[data-hub-inline][data-field="'+field+'"]')
   def start(field):cell(field).dblclick();expect(row.locator('#hub-inline-form')).to_be_visible();expect(f.locator('#panel-layer')).to_be_hidden()
   def done():f.locator('#hub-inline-form').wait_for(state='detached')
   # Clique simples não abre painel ou editor. Duplo clique edita somente a célula.
   protected=f.locator('[data-key^="50000000-5000-4000-8000-000000000007:"]');assert protected.locator('[data-hub-inline][data-field="date"],[data-hub-inline][data-field="amount"],[data-edit]').count()==0;checks+=1
   cell('description').click();expect(f.locator('#hub-inline-form')).to_have_count(0);expect(f.locator('#panel-layer')).to_be_hidden();checks+=1
   cell('description').press('Enter');expect(f.locator('#hub-inline-form')).to_be_visible();row.locator('[data-hub-cancel]').click();done();checks+=1
   start('description');assert row.locator('#hub-inline-form').locator('xpath=..').get_attribute('data-key') is not None if device!='phone' else True
   assert row.locator('[data-hub-save],[data-hub-cancel],[data-hub-delete],[data-hub-complete]').count()==4;assert f.locator('.hub-inline-row').count()==0;checks+=1
   f.locator('#hub-inline-value').fill('Descrição fictícia atualizada');row.locator('[data-hub-save]').click();done();expect(row).to_contain_text('Descrição fictícia atualizada');expect(cell('description')).to_be_focused();checks+=1
   start('amount');f.locator('#hub-inline-value').fill('0,00');f.locator('#hub-inline-value').press('Enter');expect(f.locator('#hub-inline-error')).to_contain_text('maior que zero');assert f.locator('#hub-inline-value').input_value()=='0,00';f.locator('#hub-inline-value').press('Escape');done();checks+=1
   start('amount');f.locator('#hub-inline-value').fill('55,50');f.locator('#hub-inline-value').press('Enter');done();expect(row).to_contain_text('55,50');checks+=1
   start('description');f.locator('#hub-inline-value').fill('Descartar este texto');row.locator('[data-hub-cancel]').click();done();expect(row).not_to_contain_text('Descartar');checks+=1
   start('date');before=page.evaluate('requests.filter(r=>r.type==="save").length');f.locator('#hub-inline-value').fill('31/11/2026');row.locator('[data-hub-save]').click();expect(f.locator('#hub-inline-error')).to_contain_text('data válida');assert page.evaluate('requests.filter(r=>r.type==="save").length')==before;checks+=1
   f.locator('#hub-inline-value').fill('30112026');f.locator('#hub-inline-value').press('Enter');done();req=page.evaluate('requests.filter(r=>r.type==="save").at(-1).value');assert req['date']=='2026-11-30' and req['status']=='pending';checks+=1
   start('date');f.locator('[data-date-picker="hub-inline-value"]').fill('2026-11-10');assert f.locator('#hub-inline-value').input_value()=='10/11/2026';row.locator('[data-hub-save]').click();done();assert page.evaluate('requests.filter(r=>r.type==="save").at(-1).value.date')=='2026-11-10';checks+=1
   # Sem mudança, edição completa abre pelo ícone da mesma linha.
   start('date');row.locator('[data-hub-complete]').click();expect(f.locator('#panel-layer')).to_be_visible();expect(f.locator('#entry-date')).to_have_value('10/11/2026');checks+=1
   # Datas inválidas nunca chegam ao gateway, inclusive formulário completo.
   for bad in ['29/02/2026','31/04/2026','00/12/2026','01/13/2026','12/12','abc','']:
    before=page.evaluate('requests.filter(r=>r.type==="save").length');f.locator('#entry-date').fill(bad);f.locator('#entry-form button[type="submit"]').click();expect(f.locator('#entry-error')).to_contain_text('data válida');assert page.evaluate('requests.filter(r=>r.type==="save").length')==before
   checks+=1
   f.locator('#entry-date').fill('29/02/2028');f.locator('#entry-date').press('Tab');expect(f.locator('#entry-date')).to_have_value('29/02/2028');f.locator('#entry-form button[type="submit"]').click();expect(f.locator('#panel-layer')).to_be_hidden();assert page.evaluate('requests.filter(r=>r.type==="save").at(-1).value.date')=='2028-02-29';checks+=1
   # Erro de concorrência preserva a digitação, permitindo cancelar sem reabrir tela.
   start('description');page.evaluate('failNext=true');f.locator('#hub-inline-value').fill('Texto local em conflito');row.locator('[data-hub-save]').click();expect(f.locator('#hub-inline-error')).to_contain_text('alterados');expect(f.locator('#hub-inline-value')).to_have_value('Texto local em conflito');page.screenshot(path=str(OUT/(device+'-'+theme+'-editing.png')),full_page=True);f.locator('[data-edit]').first.click();expect(f.locator('#panel-layer')).to_be_hidden();expect(f.locator('#hub-inline-value')).to_have_value('Texto local em conflito');checks+=1;row.locator('[data-hub-cancel]').click();done();checks+=1
   # A edição completa também está disponível ao final da linha sem passar por detalhes.
   row.locator('[data-edit]').click();expect(f.locator('#entry-form')).to_be_visible();f.locator('[data-close="panel"]').first.click();f.locator('[data-action="discard"]').click();checks+=1
   # Excluir exige confirmação, que pode ser cancelada sem perder a edição atual.
   start('description');row.locator('[data-hub-delete]').click();expect(f.locator('#dialog-layer')).to_be_visible();f.locator('[data-close="dialog"]').first.click();expect(f.locator('#hub-inline-form')).to_be_visible();row.locator('[data-hub-delete]').click();f.locator('#dialog-form button[type="submit"]').click();done();assert page.evaluate('(id)=>pack.entries.some(e=>e.id===id)',ID)==False;checks+=1
   assert not errors,errors
   page.screenshot(path=str(OUT/(device+'-'+theme+'-inline.png')),full_page=True);results.append({'device':device,'theme':theme,'checks':checks,'result':'PASS'});print(json.dumps(results[-1]),flush=True);context.close()
 browser.close()
(OUT/'inline-browser.json').write_text(json.dumps(results,indent=2))
