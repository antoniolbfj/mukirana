"""Cards reais com DTOs fictícios: escopo próprio, mês/acumulado e responsividade."""
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
import subprocess,json
ROOT=Path(__file__).resolve().parents[1];OUT=Path('/workspace/work/cartoes-inline-v66')
def render(name):return json.loads(subprocess.check_output(['node','tests/lancamentos-v3-gateway.cjs','render',json.dumps([name])],cwd=ROOT,text=True))['result']
VIEW=render('Cartoes_Novo_View');CSS=render('Global_Estilos')+render('UX_Temas_Styles')
A='10000000-1000-4000-8000-100000000001';B='10000000-1000-4000-8000-100000000002';G='20000000-2000-4000-8000-200000000001'
def host(owner,theme):
 group={'id':G,'version':1,'name':'Fatura fictícia','ownerId':A,'ownerName':'Pessoa A','canEdit':owner,'active':True,'role':'owner' if owner else 'additional','limitCents':'5000000' if owner else None,'closingDay':10,'dueDay':17,'cardsCount':3 if owner else 1,'participants':[],'registeredCents':'1500000' if owner else '30000','monthRegisteredCents':'500000' if owner else '20000','paidCents':'100000' if owner else None,'scheduledPaymentsCents':'0' if owner else None,'openCents':'1400000' if owner else None,'creditCents':'0' if owner else None,'months':[]}
 cards=[{'id':'70000000-7000-4000-8000-700000000002','userId':B,'name':'Cartão próprio','userName':'Pessoa B','type':'Adicional','active':True,'userActive':True,'registeredCents':'30000'}]
 if owner:cards.append({'id':'70000000-7000-4000-8000-700000000001','userId':A,'name':'Cartão titular','userName':'Pessoa A','type':'Titular','active':True,'userActive':True,'registeredCents':'1470000'})
 boot=r'''<script>localStorage.setItem('mukirana_token','ficticio');window.group=GROUP;window.cards=CARDS;window.testFilters={Mes_Selecionado:'2026-12',Considerar_Historico_Anterior:true};window.obterFiltroPeriodoGlobalMukirana=()=>testFilters;window.finalizarCarregamentoTelaMukirana=()=>{};window.registrarTelaAtualMukirana=(n,c)=>window.screenConfig=c;
function reply(name){const multi=testFilters.Considerar_Historico_Anterior,g=structuredClone(group),period={start:multi?null:'2026-12',end:'2026-12',multi};if(!multi){g.registeredCents=g.monthRegisteredCents;if(g.canEdit)g.openCents='400000';}if(name==='cartoesNovoListar')return {groups:[g],period};if(name==='cartoesNovoPrevisoes')return {snapshot:[g],groups:{[g.id]:'0'}};if(name==='cartoesNovoDetalhar')return {group:g,cards:structuredClone(cards)};throw Error('unexpected RPC '+name);}
window.google={script:{get run(){let ok,fail;const proxy=new Proxy({},{get(t,n){if(n==='withSuccessHandler')return f=>{ok=f;return proxy};if(n==='withFailureHandler')return f=>{fail=f;return proxy};return(...args)=>setTimeout(()=>{try{ok(reply(n));}catch(e){fail(e);}},0);}});return proxy;}}};</script>'''.replace('GROUP',json.dumps(group)).replace('CARDS',json.dumps(cards))
 return '<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'+CSS+'</head><body data-theme="'+theme+'"><main id="conteudo-principal"><div id="conteudo-tela">'+boot+VIEW+'</div></main></body></html>'
results=[]
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True)
 for device,w,h,ua in [('desktop',1440,1000,None),('tablet',820,1180,'Mozilla/5.0 (iPad; CPU OS 17_0 like Mac OS X) AppleWebKit/605.1.15'),('phone',390,844,'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148')]:
  for theme in ['claro','escuro','sepia']:
   for owner in [True,False]:
    opts={'viewport':{'width':w,'height':h},'locale':'pt-BR'}
    if ua:opts.update(user_agent=ua,has_touch=True)
    c=browser.new_context(**opts);page=c.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.route('https://mukirana.test/**',lambda route:route.fulfill(body=host(owner,theme),content_type='text/html; charset=utf-8'));page.goto('https://mukirana.test/');expect(page.locator('#ct-list article')).to_have_count(1);checks=0
    expect(page.locator('#ct-list')).to_contain_text('acumulad');expect(page.locator('#ct-list')).to_contain_text('dez');expect(page.locator('#ct-list')).to_contain_text('5.000,00' if owner else '200,00');expect(page.locator('#ct-list .amount')).to_have_text('R$ 14.000,00' if owner else 'R$ 300,00');checks+=1
    if not owner:expect(page.locator('#ct-list')).not_to_contain_text('14.000,00');expect(page.locator('#ct-list')).to_contain_text('nos seus cartões');checks+=1
    page.locator('[data-action="cards"]').first.click();expect(page.locator('#ct-detail-content .physical')).to_have_count(2 if owner else 1);expect(page.locator('#ct-detail-content')).to_contain_text('Cartão próprio');checks+=1
    if not owner:expect(page.locator('#ct-detail-content')).not_to_contain_text('Cartão titular');checks+=1
    page.locator('[data-close="detail"]').first.click();page.evaluate('testFilters.Considerar_Historico_Anterior=false;screenConfig.atualizarPeriodoGlobal()');expect(page.locator('#ct-list')).to_contain_text('na fatura');expect(page.locator('#ct-list .amount')).to_have_text('R$ 4.000,00' if owner else 'R$ 200,00');checks+=1
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),device;assert not errors,errors;checks+=1
    if not owner:page.screenshot(path=str(OUT/(device+'-'+theme+'-cards.png')),full_page=True)
    results.append({'device':device,'theme':theme,'role':'owner' if owner else 'additional','checks':checks,'result':'PASS'});print(json.dumps(results[-1]),flush=True);c.close()
 browser.close()
(OUT/'cards-browser.json').write_text(json.dumps(results,indent=2))
