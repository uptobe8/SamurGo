from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
html=(ROOT/'index.html').read_text()
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for w,h in [(320,568),(393,852),(852,393),(1440,900)]:
  page=b.new_page(viewport={'width':w,'height':h});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.route('**/*',lambda r:r.abort());page.set_content(html,wait_until='domcontentloaded')
  assert page.locator('#welcome-screen [data-home-action=voice]').count()==1,'Home must expose voice directly'
  expect(page.locator('[data-home-action=hospitals]')).to_be_visible()
  page.locator('[data-home-action=hospitals]').click();expect(page.locator('#sheet-title')).to_have_text('Directorio hospitalario');assert page.locator('.v13-hospital').count()==38;page.locator('.sheet-close button').click()
  page.locator('[data-action=home]').click();page.locator('[data-home-action=favorites]').click();expect(page.locator('#favorite-list')).to_be_visible();page.locator('.sheet-close button').click()
  page.locator('[data-action=home]').click();page.locator('[data-home-action=voice]').click();expect(page.locator('#sheet-title')).to_have_text('Asistente de voz');expect(page.locator('#voice-listen-v14')).to_be_visible();page.locator('.sheet-close button').click()
  page.locator('[data-action=home]').click();page.locator('[data-home-action=vehicle]').click();expect(page.locator('#vehicle-diagram')).to_be_visible();page.locator('.sheet-close button').click()
  assert page.evaluate('document.documentElement.scrollWidth')<=w;assert not errors,errors;page.close();print(f'PASS V14 {w}x{h}',flush=True)
 b.close()
