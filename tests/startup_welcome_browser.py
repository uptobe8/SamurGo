"""Verifica bienvenida local con reproducción MP3 real y bloqueo de autoplay simulado."""
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
import os
url=os.environ.get('SAMUR_TEST_URL',(ROOT/'index.html').as_uri())
probe="""
window.audioStarts=[];
const playOrig=HTMLMediaElement.prototype.play;
HTMLMediaElement.prototype.play=function(){
 if(window.blockAutoplay && !window.userTouched)return Promise.reject(new DOMException('Autoplay restringido','NotAllowedError'));
 return playOrig.call(this);
};
document.addEventListener('click',()=>window.userTouched=true,true);
document.addEventListener('playing',e=>{if(e.target instanceof HTMLAudioElement)window.audioStarts.push(e.target.currentSrc);},true);
"""
# Detached Audio elements don't bubble to the document; attach directly to each real player.
probe+="""const OriginalAudio=window.Audio;
window.Audio=function(...args){const a=new OriginalAudio(...args);a.addEventListener('playing',()=>window.audioStarts.push(a.currentSrc));return a;};"""
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
 def open_page(block=False,context=None):
  context=context or b.new_context(viewport={'width':393,'height':852})
  page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.route('https://**/*',lambda r:r.abort())
  page.add_init_script("window.blockAutoplay="+str(block).lower()+";"+probe)
  page.goto(url,wait_until='domcontentloaded')
  expect(page.locator('#welcome-screen')).to_be_visible()
  assert page.locator('.welcome-photo img').evaluate('e=>e.naturalWidth')>0
  assert page.locator('body').evaluate('e=>e.scrollWidth')<=393
  return context,page,errors
 welcome="SamurVoiceClips['Bienvenido.']"
 next_phrase="SamurVoiceClips['Bienvenido. Introduce tu destino para comenzar.']"
 c,pg,errors=open_page()
 pg.wait_for_function(f"audioStarts.includes({welcome})",timeout=6000)
 assert pg.evaluate('!window.userTouched')
 pg.wait_for_timeout(1000)
 assert pg.evaluate(f"audioStarts.filter(x=>x==={welcome}).length")==1
 pg.locator('#enter-app').click()
 expect(pg.locator('#destination-form')).to_be_visible()
 pg.wait_for_function(f"audioStarts.includes({next_phrase})",timeout=6000)
 pg.locator('.sheet-close button').click()
 pg.locator('.tabbar [data-action=home]').click()
 pg.wait_for_timeout(850)
 assert pg.evaluate(f"audioStarts.filter(x=>x==={welcome}).length")==1
 assert not errors,errors
 print('PASS: bienvenida real al abrir, locución de ruta conservada, volver a Home no repite.')
 c.close()
 c,pg,errors=open_page(True)
 pg.wait_for_timeout(800)
 assert pg.evaluate('audioStarts.length')==0
 pg.locator('[data-home-action=settings]').click()
 expect(pg.locator('#app-settings')).to_be_visible()
 pg.wait_for_function(f"audioStarts.includes({welcome})",timeout=6000)
 assert pg.evaluate(f"audioStarts.filter(x=>x==={welcome}).length")==1
 pg.locator('#setting-voice').uncheck()
 pg.locator('#save-settings').click()
 expect(pg.locator('#settings-feedback')).to_contain_text('guardados')
 pg.reload(wait_until='domcontentloaded')
 pg.wait_for_timeout(800)
 assert pg.evaluate('audioStarts.length')==0
 pg.locator('#enter-app').click()
 expect(pg.locator('#destination-form')).to_be_visible()
 pg.wait_for_timeout(800)
 assert pg.evaluate('audioStarts.length')==0
 assert not errors,errors
 print('PASS: bloqueo simulado, saludo al primer toque, silencio guardado y respetado al reabrir.')
 c.close()
 c,pg,errors=open_page(True)
 pg.wait_for_timeout(800)
 pg.locator('#enter-app').click()
 expect(pg.locator('#destination-form')).to_be_visible()
 pg.wait_for_function(f"audioStarts.includes({next_phrase})",timeout=6000)
 assert pg.evaluate(f"audioStarts.filter(x=>x==={welcome}).length")==0
 assert not errors,errors
 print('PASS: si el primer toque es Calcular ruta, no se duplica la bienvenida.')
 c.close();b.close()
