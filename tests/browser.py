from pathlib import Path
from playwright.sync_api import sync_playwright
import threading, functools, http.server, os
from tempfile import TemporaryDirectory
root=Path(__file__).resolve().parents[1]
shots=Path(os.environ.get('SKYGLIDE_SCREENSHOTS','/tmp'))
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url='http://127.0.0.1:'+str(server.server_port)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox','--disable-dev-shm-usage'],headless=True)
 for w in (1440,390,320):
  page=b.new_page(viewport={'width':w,'height':900},device_scale_factor=1)
  errors=[];remote=[];page.on("pageerror",lambda e:errors.append(str(e)));page.on("request",lambda r:remote.append(r.url) if not r.url.startswith(url) else None)
  page.goto(url);page.wait_for_timeout(250)
  assert page.evaluate('document.documentElement.scrollWidth===innerWidth')
  assert len(page.locator('a[href$=".exe"]').all())==3
  page.locator('[data-beat-button="2"]').focus();page.keyboard.press('Enter');page.wait_for_timeout(1200)
  assert page.locator('.story').get_attribute('data-beat')=='2'
  x=page.evaluate('''()=>{const a=document.querySelector('.s-search').getBoundingClientRect(),b=document.querySelector('.s-cursor').getBoundingClientRect();return [a.left,a.top,a.right,a.bottom,b.left+2,b.top+2]}''')
  assert x[0] <= x[4]<=x[2] and x[1]<=x[5]<=x[3],(w,x)
  page.evaluate('scrollTo(0,0)');page.screenshot(path=str(shots/('sky-blue-'+str(w)+'.png')))
  page.locator('#story-replay').click();assert page.locator('.story').get_attribute('data-beat')=='0'
  page.locator('[data-beat-button="1"]').click();page.wait_for_timeout(3050);assert page.locator('.story').get_attribute('data-beat')=='1'
  page.emulate_media(reduced_motion='reduce');page.locator('#story-replay').wait_for(state='hidden')
  page.locator('[data-beat-button="2"]').click();assert 'marked' in page.locator('#story-caption').inner_text()
  page.locator('[data-mode="review"]').click();page.locator('#play').click();assert page.locator('#cancel').is_visible();page.locator('#cancel').focus();page.keyboard.press('Enter');assert page.locator('.console').get_attribute('data-progress')=='3'
  page.locator('summary').first.click();assert page.locator('details').first.get_attribute('open') is not None
  assert not errors and not remote,(errors,remote)
  print(w,'passed: no overflow, local assets, actual marked target, keyboard choice, cancelled stale timer, reduced-motion scene, review cancellation, FAQ; no browser errors',flush=True);page.close()
 b.close()
server.shutdown()
