"""Pruebas de interfaz en Chromium. GPS emulado y servicios de red interceptados.
Ejecutar tools/serve.py --port 8765 antes. Requiere Playwright Python y Chromium.
"""
from playwright.sync_api import sync_playwright,expect
import json, os, pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
URL=os.environ.get('SAMUR_TEST_URL','http://localhost:8765/index.html')
point={'latitude':40.4168,'longitude':-3.7038,'accuracy':7}
route_response={'code':'Ok','routes':[{'duration':120,'distance':1000,'geometry':{'type':'LineString','coordinates':[[-3.7038,40.4168],[-3.692,40.421]]}}]}

def stub(route):
    url=route.request.url
    if 'routing.openstreetmap.de' in url: route.fulfill(json=route_response)
    elif 'cartociudad.es' in url: route.fulfill(json=[{'address':'Destino de prueba','portalNumber':1,'muni':'Madrid','province':'Madrid','lat':40.421,'lng':-3.692,'type':'portal'}])
    elif url.startswith('http://localhost:8765/') or url.startswith('file:'):route.continue_()
    else:route.abort()

with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
    context=browser.new_context(viewport={'width':393,'height':852},geolocation=point,permissions=['geolocation'],accept_downloads=True)
    page=context.new_page(); errors=[];page.on('pageerror',lambda e: errors.append(str(e)));page.route('**/*',stub)
    page.goto(URL,wait_until='domcontentloaded');expect(page.locator('.urgent')).to_be_visible();expect(page.locator('.hero img')).to_have_js_property('complete',True);assert page.locator('.hero img').evaluate('e=>e.naturalWidth')>0
    assert page.locator('.urgent').evaluate('e=>getComputedStyle(e).fontWeight')=='800'
    assert page.locator('body').evaluate('e=>e.scrollWidth')<=393
    print('PASS: Home V04 conservada, CSS e imagen embebidos, ancho móvil')
    page.screenshot(path='/mnt/data/SAMUR-V05-home-393.png',full_page=True)
    page.locator('[data-action=gps]').click();expect(page.locator('#gps-details')).to_contain_text('Ubicación recibida');expect(page.locator('#gps-metrics')).to_contain_text('40.416800');expect(page.locator('#gps-metrics')).to_contain_text('±7 m');expect(page.locator('#db-status')).to_have_text('IndexedDB local · 0 posiciones guardadas');print('PASS: GPS del navegador emulado, precisión, datos y diagnóstico')
    page.screenshot(path='/mnt/data/SAMUR-V05-gps-393.png',full_page=True)
    page.locator('.gps-database summary').click();page.locator('#gps-record').check();context.set_geolocation({'latitude':40.4170,'longitude':-3.7036,'accuracy':8});expect(page.locator('#gps-metrics')).to_contain_text('40.417000');expect(page.locator('#db-status')).to_contain_text('1 posiciones guardadas');print('PASS: actualización de posición e IndexedDB persistente, consentimiento explícito')
    page.locator('#gps-center').click();expect(page.locator('#map-panel')).to_have_class('map-preview expanded');expect(page.locator('#gps-map-status')).to_contain_text('GPS');expect(page.locator('#follow-gps')).to_have_attribute('aria-pressed','true');page.locator('#close-map').click();page.reload(wait_until='domcontentloaded');page.locator('[data-action=gps]').click();page.locator('.gps-database summary').click();expect(page.locator('#db-status')).to_contain_text('1 posiciones guardadas');expect(page.locator('#gps-record')).not_to_be_checked();
    with page.expect_download() as dl:page.locator('#gps-export').click()
    exported=json.loads(pathlib.Path(dl.value.path()).read_text());assert len(exported['positions'])==1 and exported['positions'][0]['latitude']==40.417
    page.on('dialog',lambda dialog:dialog.accept());page.locator('#gps-delete').click();expect(page.locator('#db-status')).to_contain_text('0 posiciones guardadas');print('PASS: centrado, seguimiento, persistencia tras recarga, exportación y borrado')
    page.locator('#gps-stop').click();expect(page.locator('#gps-details')).to_contain_text('detenido');page.locator('.sheet-close button').click()
    page.locator('.urgent').click();page.locator('#destination').fill('Destino de prueba, Madrid');page.locator('#submit-label').click();page.locator('#results .result-item').first.click();page.locator('#calculate').click();expect(page.locator('#map-panel')).to_have_class('map-preview expanded');expect(page.locator('#eta')).to_contain_text('2');expect(page.locator('#distance')).to_contain_text('1 km');print('PASS: ruta interna con origen GPS y respuesta OSRM emulada')
    page.locator('#close-map').click();page.locator('.urgent').click();page.locator('#destination').fill('40.421,-3.692');page.locator('#submit-label').click();page.locator('#origin').fill('40.4168,-3.7038');page.locator('#origin-search').click();expect(page.locator('#origin-status')).to_contain_text('Origen seleccionado');page.wait_for_timeout(1100);page.locator('#calculate').click();expect(page.locator('#map-panel')).to_have_class('map-preview expanded');print('PASS: ruta manual, sin depender de permiso GPS')
    assert not errors,errors
    context.close()
    denied=browser.new_context(viewport={'width':360,'height':800});page=denied.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.route('**/*',stub);page.add_init_script("Object.defineProperty(navigator,'geolocation',{value:{watchPosition:(ok,fail)=>{setTimeout(()=>fail({code:1}),10);return 1},clearWatch:()=>{},getCurrentPosition:(ok,fail)=>fail({code:1})}})")
    page.goto(URL);page.locator('[data-action=gps]').click();expect(page.locator('#gps-details')).to_contain_text('denegado');expect(page.locator('#gps-center')).to_be_disabled();page.locator('#gps-retry').click();expect(page.locator('#gps-details')).to_contain_text('denegado');page.locator('.sheet-close button').click();page.locator('.urgent').click();page.locator('#destination').fill('40.421,-3.692');page.locator('#submit-label').click();page.locator('#calculate').click();expect(page.locator('#route-feedback')).to_contain_text('denegado');page.locator('#origin').fill('40.4168,-3.7038');page.locator('#origin-search').click();page.locator('#calculate').click();expect(page.locator('#map-panel')).to_have_class('map-preview expanded');assert not errors,errors;print('PASS: GPS denegado, reintento, recuperación manual de ruta; sin errores JS');denied.close()
    for w,h in [(360,800),(768,1024),(1440,900)]:
        c=browser.new_context(viewport={'width':w,'height':h});pg=c.new_page();pg.route('**/*',stub);pg.goto(URL);expect(pg.locator('.urgent')).to_be_visible();assert pg.locator('body').evaluate('e=>e.scrollWidth')<=w;assert pg.locator('.hero img').evaluate('e=>e.naturalWidth')>0;c.close();print(f'PASS: {w}×{h}')
    # Comprobar entrada file:// sin dependencias de interfaz ni servidor.
    c=browser.new_context(viewport={'width':393,'height':852});pg=c.new_page();pg.route('**/*',stub);pg.goto((ROOT/'index.html').as_uri());expect(pg.locator('.urgent')).to_be_visible();assert pg.locator('.hero img').evaluate('e=>e.naturalWidth')>0;assert pg.locator('.urgent').evaluate('e=>getComputedStyle(e).fontWeight')=='800';c.close();print('PASS: apertura directa file:// en Chromium, CSS e imagen integrados')
    browser.close()
print('Todas las pruebas de navegador completadas.')
