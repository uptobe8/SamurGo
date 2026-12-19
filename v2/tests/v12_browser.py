from pathlib import Path
from playwright.sync_api import sync_playwright,expect
html=(Path(__file__).resolve().parents[1]/'index.html').read_text()
pos=html.rfind('refreshResume();themeDrive();');assert pos>0
html=html[:pos]+"window.testSetup=()=>{enterApp();setExpanded(true);navEngine={};navDestination=[40,-3];navActive=true;$('#navigation-panel').hidden=false;$('#nav-pause').hidden=false;$('#nav-stop').hidden=false;$('#nav-start').hidden=true;};window.testState=()=>[navPaused,navActive,!!navEngine];"+html[pos:]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=b.new_page(viewport={'width':393,'height':852});page.route('**/*',lambda r:r.abort());page.set_content(html,wait_until='domcontentloaded');page.evaluate('testSetup()');page.locator('#nav-pause').click();expect(page.locator('#nav-instruction')).to_have_text('Navegación en pausa');assert page.evaluate('testState().join()==="true,false,true"');page.locator('#nav-pause').click();assert page.evaluate('testState().join()==="false,true,true"');page.locator('#nav-stop').click();assert page.evaluate('testState().join()==="false,false,true"');b.close();print('PASS pausa, reanudación y finalización')
