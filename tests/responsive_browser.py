from pathlib import Path
from playwright.sync_api import sync_playwright
html=(Path(__file__).resolve().parents[1]/'index.html').read_text()
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for w,h in [(280,653),(320,568),(360,640),(393,852),(430,932),(568,320),(852,393),(768,1024),(1024,768),(1280,720),(1920,1080),(2560,1440)]:
  page=b.new_page(viewport={'width':w,'height':h}); errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.route('**/*',lambda r:r.abort());page.set_content(html,wait_until='domcontentloaded');page.locator('#enter-app').wait_for();assert page.evaluate('document.documentElement.scrollWidth')<=w,(w,'home');page.locator('[data-home-action=vehicle]').click();assert page.locator('#sheet').is_visible();assert page.locator('#sheet').evaluate('(e)=>e.scrollWidth<=e.clientWidth+1'),(w,'dialog');page.locator('.sheet-close button').click();page.locator('[data-home-action=map]').click();assert page.locator('#map-panel').is_visible();assert page.evaluate('document.documentElement.scrollWidth')<=w,(w,'map');assert not errors,errors;page.close();print(f'PASS {w}x{h}',flush=True)
 b.close()
