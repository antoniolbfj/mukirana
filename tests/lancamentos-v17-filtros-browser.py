"""Views/store/regras reais; DTOs autorizados fictícios em memória; nenhum banco."""
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from datetime import datetime,timezone
import subprocess,json,os
ROOT=Path(__file__).resolve().parents[1];OUT=Path('/workspace/work/lancamentos-filtros-v63');OUT.mkdir(parents=True,exist_ok=True)
fixture=json.loads(subprocess.check_output(['node','tests/lancamentos-v17-filtros-fixture.cjs'],cwd=ROOT,text=True));ids=fixture['ids'];A=ids['a'];B=ids['b'];C=ids['c'];CARD=ids['cardB']
def render(name):return json.loads(subprocess.check_output(['node','tests/lancamentos-v3-gateway.cjs','render',json.dumps([name])],cwd=ROOT,text=True))['result']
index=(ROOT/'Index.html').read_text();top=index[index.index('<div id="topbar-app"'):index.index('<div id="tela-carregamento"')]
views={'Lancamentos':render('Lancamentos_Novo_View')}
boot=r'''<script>
window.fixture=FIXTURE;window.actor=new URL(location.href).searchParams.get('actor')||'owner';window.requests=[];window.notices=[];
localStorage.setItem('mukirana_token',actor==='owner'?'owner-token':'additional-token');localStorage.setItem('mukirana_id',actor==='owner'?fixture.ids.a:fixture.ids.b);window.mukiranaTelaAtual={nomeTela:'Lancamentos',atualizarPeriodoGlobal:null};
function runner(state){return new Proxy(state,{get(target,key){if(key==='withSuccessHandler')return fn=>runner({...target,success:fn});if(key==='withFailureHandler')return fn=>runner({...target,failure:fn});return(...args)=>{requests.push({method:key,args});if(key==='lancamentosNovoListar'){const pack=structuredClone(fixture[actor+(args[1]?.Considerar_Historico_Anterior?'History':'')]);target.success(pack);}else target.failure?.({message:'Operação fora do diagnóstico local: '+key});};}})}window.google={script:{run:runner({})}};
function mostrarNotificacao(m,t){notices.push({m,t});}function definirFiltroPeriodoGlobalVisivelMukirana(){document.getElementById('topbar-filtro-periodo-global').style.display='flex';}function finalizarCarregamentoTelaMukirana(){}function estaEmTelaContextualMukirana(){return false;}
function registrarTelaAtualMukirana(name,options){mukiranaTelaAtual={nomeTela:name,atualizarPeriodoGlobal:options.atualizarPeriodoGlobal};window.MukiranaLancamentosStore.setView(name);}
function navegarPara(name){const host=document.getElementById('conteudo-tela');host.innerHTML=VIEWS[name];for(const old of host.querySelectorAll('script')){const s=document.createElement('script');s.textContent=old.textContent;document.body.append(s);old.remove();}}
</script>'''.replace('FIXTURE',json.dumps(fixture).replace('<','\\u003c')).replace('VIEWS',json.dumps(views).replace('<','\\u003c'))
HOST='<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'+render('Global_Estilos')+render('UX_Temas_Styles')+render('UX_Temas_Client')+'<body class="mukirana-com-topbar"><div id="app-container"><main id="conteudo-principal">'+top+'<div id="conteudo-tela"></div></main></div>'+boot+render('Saldo_Global_Client')+'''<script>document.getElementById('topbar-app').style.display='flex';salvarFiltroPeriodoGlobalMukirana({Mes_Selecionado:'2026-11',Considerar_Historico_Anterior:false});inicializarFiltroPeriodoGlobalMukirana();navegarPara('Lancamentos');</script></body></html>'''
def eid(n):return '50000000-5000-4000-8000-'+str(n).zfill(12)
results=[]
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True)
 for device,w,h,ua in [('desktop',1440,1000,None),('tablet',820,1180,'Mozilla/5.0 (iPad; CPU OS 17_0 like Mac OS X) AppleWebKit/605.1.15'),('phone',390,844,'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148')]:
  for theme in ['claro','escuro','sepia']:
   if os.environ.get('MUKIRANA_DEVICE') and os.environ['MUKIRANA_DEVICE']!=device:continue
   if os.environ.get('MUKIRANA_THEME') and os.environ['MUKIRANA_THEME']!=theme:continue
   checks=0
   for actor in ['owner','additional']:
    opts={'viewport':{'width':w,'height':h},'locale':'pt-BR'}
    if ua:opts.update(user_agent=ua,has_touch=True)
    context=browser.new_context(**opts);page=context.new_page();page.set_default_timeout(12000);page.clock.set_fixed_time(datetime(2026,11,27,12,tzinfo=timezone.utc));errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.route('https://mukirana.test/**',lambda route:route.fulfill(body=HOST,content_type='text/html; charset=utf-8'));page.goto('https://mukirana.test/?actor='+actor);page.evaluate('(t)=>MukiranaTema.choose(t)',theme);f=page.frame_locator('#ln-live-frame');f.locator('#hub-tools').wait_for();f.locator('[data-action=filters]').click()
    def select(key,value):f.locator('[data-filter="'+key+'"]').select_option(value)
    def entries(expected):
     expect(f.locator('#entries [data-key]')).to_have_count(len(expected));actual=f.locator('#entries [data-key]').evaluate_all('(ns)=>ns.map(n=>n.dataset.key.split(":")[0]).sort()');assert actual==sorted(eid(n) for n in expected),(actor,actual,expected)
    def balance(text):expect(page.locator('#ln-global-saldo strong')).to_have_text(text)
    def clear():f.locator('[data-action=clear-filters]').click()
    card_options=f.locator('[data-filter=card] option').evaluate_all('(ns)=>ns.map(n=>n.value)');assert ids['hiddenCard'] not in card_options
    if actor=='owner':
     assert ids['cardA'] in card_options and CARD in card_options and ids['cardD'] in card_options;checks+=1
     select('card',CARD);entries([2,3,5]);balance('− R$ 150,00');expect(page.locator('#ln-global-saldo small').last).to_contain_text('Pessoa B');checks+=1
     select('participant',B);select('type','expense');entries([5]);balance('− R$ 100,00');checks+=1
     select('sharing','shared');expect(f.locator('#rt-workspace')).to_be_visible();expect(f.locator('.rt-balances article')).to_have_count(1);expect(f.locator('.rt-balances')).to_contain_text('Pessoa B');expect(f.locator('[data-rt-total=balance]')).to_have_text('R$ 25,00');f.locator('.rt-record-list summary').click();expect(f.locator('.rt-records [data-rt-settlement]')).to_have_count(1);assert f.locator('[data-rt-settlement="settlement-c"]').count()==0;checks+=1
     clear();select('account',ids['credit']);entries([1,2,3,5]);balance('− R$ 160,00');card_options=f.locator('[data-filter=card] option').evaluate_all('(ns)=>ns.map(n=>n.value)');assert ids['cardD'] not in card_options;select('card',ids['cardA']);entries([1]);select('account',ids['credit2']);entries([8]);assert f.locator('[data-filter=card]').input_value()=='';balance('− R$ 70,00');checks+=1
     clear();select('type','expense');select('participant',C);entries([5,6,7,10]);balance('− R$ 158,00');expect(page.locator('#ln-global-saldo small').last).to_contain_text('Rateado com Pessoa C');checks+=1
     clear();select('card',CARD);page.locator('#mk_global_saldo_anterior').check();page.wait_for_function('MukiranaLancamentosStore.load().then(p=>p.period.first===null)');entries([2,3,5,12]);balance('− R$ 160,00');checks+=1
     select('participant',C);f.locator('#hub-views').click();f.locator('#hub-view-name').fill('Adicional com Pessoa C');f.locator('#dialog button[type=submit]').click();expect(f.locator('#dialog-layer')).to_be_hidden();clear();f.locator('#hub-views').click();f.locator('[data-hub-saved="0"]').click();entries([5]);assert f.locator('[data-filter=card]').input_value()==CARD and f.locator('[data-filter=participant]').input_value()==C;checks+=1
    else:
     assert CARD in card_options and ids['cardA'] not in card_options and ids['cardD'] not in card_options;entries([2,4,5,13]);checks+=1
     select('card',CARD);entries([2,3,5]);balance('R$ 0,00');expect(f.locator('#entries')).to_contain_text('Fatura do titular · sem saída da sua conta');checks+=1
     select('participant',A);select('sharing','shared');entries([5]);expect(f.locator('[data-rt-total=balance]')).to_have_text('− R$ 25,00');expect(f.locator('.rt-balances article')).to_have_count(1);checks+=1
     select('sharing','unshared');entries([2,3]);assert f.locator('[data-filter=participant]').input_value()=='' and f.locator('[data-filter=card]').input_value()==CARD;checks+=1
     select('sharing','');page.locator('#mk_global_saldo_anterior').check();page.wait_for_function('MukiranaLancamentosStore.load().then(p=>p.period.first===null)');entries([2,3,5,12]);balance('R$ 0,00');checks+=1
    # Cadastro aproveita o cartão físico selecionado e conserva a distribuição manual.
    f.locator('[data-action=new]').first.click();expect(f.locator('#entry-account')).to_have_value(CARD);f.locator('#entry-amount').fill('100,00');f.locator('#entry-sharing').check();other=B if actor=='owner' else A;f.locator('[data-person="'+other+'"]').check();own=A if actor=='owner' else B;f.locator('[data-share-value="'+own+'"]').fill('70,00');f.locator('[data-share-value="'+other+'"]').fill('20,00');expect(f.locator('#share-status')).to_contain_text('Faltam R$ 10,00');f.locator('[data-close=panel]:visible').first.click();f.locator('[data-action=discard]').click();checks+=1
    assert not errors,errors;assert f.locator('html').evaluate('(n)=>n.scrollWidth<=innerWidth'),(device,actor,'frame overflow');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(device,actor,'global overflow');assert page.evaluate('requests.every(r=>r.method==="lancamentosNovoListar")');page.screenshot(path=str(OUT/(device+'-'+theme+'-'+actor+'.png')),full_page=True);checks+=1;context.close()
   results.append({'device':device,'theme':theme,'checks':checks,'actors':['titular','additional'],'result':'PASS'});print(json.dumps(results[-1]),flush=True)
 browser.close()
(OUT/'browser.json').write_text(json.dumps(results,indent=2))
