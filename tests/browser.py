from playwright.sync_api import sync_playwright
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
import threading,os,json
ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
http=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT/'dist')))
threading.Thread(target=http.serve_forever,daemon=True).start()
origin='http://127.0.0.1:'+str(http.server_port)
checks=[]
def ck(name,value):
    assert value,name
    checks.append(name)
with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM','/workspace/shared/mlqa-chromium-158/chromium'),args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote'])
  ctx=browser.new_context(viewport={'width':1440,'height':1050},accept_downloads=True,device_scale_factor=1)
  page=ctx.new_page();errors=[];off=[]
  page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda req:off.append(req.url) if not req.url.startswith(origin) else None)
  page.goto(origin);page.locator('#onboarding').wait_for(state='visible');ck('first run guide',page.locator('#onboarding').is_visible())
  page.screenshot(path=str(ROOT/'docs/screenshots/onboarding.png'))
  page.click('#close-guide');ck('guide dismissal',not page.locator('#onboarding').is_visible())
  ck('seven observation groups',page.locator('fieldset.feature-row').count()==7)
  page.click('#example');ck('actual inference result',page.locator('.result-callout').is_visible())
  ck('three probabilities',page.locator('.bar-label').count()==3)
  ck('learned feature contributions',page.locator('.signals li').count()==4)
  page.screenshot(path=str(ROOT/'docs/screenshots/review-desktop.png'),full_page=True)
  with page.expect_download() as d: page.click('#note')
  note=Path(d.value.path()).read_text();ck('download review note disclaimer','NOT AN APPROVAL OR CONTRACT DECISION' in note)
  page.locator('input[name=f0][value="0"] + span').click();ck('stale note invalidated',page.locator('#note').count()==0)
  page.click('#predict');ck('new inference',page.locator('#note').is_visible())
  page.click('#feedback');ck('empty feedback rejected','Choose' in page.locator('#feedback-status').inner_text())
  page.select_option('#human-label','clarify');page.click('#feedback');ck('feedback actually refits','recorded' in page.locator('#result').inner_text().lower())
  page.click('[data-tab=learn]');ck('225 cases after feedback','225' in page.locator('#row-count').inner_text());ck('holdout still 56','56 unseen' in page.locator('#metrics').inner_text())
  page.screenshot(path=str(ROOT/'docs/screenshots/evaluation.png'),full_page=True)
  with page.expect_download() as d:page.click('#export')
  csv=Path(d.value.path()).read_bytes();ck('export contains reviewed feedback',b'feedback_' in csv)
  page.locator('#csv').set_input_files({'name':'bad.csv','mimeType':'text/csv','buffer':b'hello'})
  ck('invalid import preserves model','preserved' in page.locator('#status').inner_text() and '225' in page.locator('#row-count').inner_text())
  page.locator('#csv').set_input_files({'name':'good.csv','mimeType':'text/csv','buffer':csv})
  ck('actual CSV import refits','Imported and trained' in page.locator('#status').inner_text() and 'Imported' in page.locator('#source-label').inner_text())
  ck('training count 169','169 training' in page.locator('#metrics').inner_text())
  page.click('#persist');ck('save local data','Saved' in page.locator('#status').inner_text())
  page.evaluate('navigator.serviceWorker.ready');page.wait_for_function('navigator.serviceWorker.controller !== null')
  ck('service worker controlled',page.evaluate('!!navigator.serviceWorker.controller'))
  ctx.set_offline(True);page.reload();page.locator('#features').wait_for()
  ck('offline restored model source',page.locator('#source-badge').inner_text()=='Imported history')
  page.click('#example');ck('offline inference',page.locator('.result-callout').is_visible())
  page.click('[data-tab=learn]');ck('offline metrics',page.locator('#metrics').is_visible())
  page.click('#sample');ck('offline sample training','224' in page.locator('#row-count').inner_text())
  page.click('#forget');ck('local saved copy removed',page.evaluate("localStorage.getItem('revisionboundary-v1')===null"))
  page.click('#install');ck('install fallback',page.locator('#install-dialog').is_visible());page.click('#close-install')
  ck('no page errors',not errors);ck('no off-origin requests',not off)
  ctx.close()
  mobile=browser.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=1)
  m=mobile.new_page();m.goto(origin);m.locator('#onboarding').wait_for(state='visible');m.click('#close-guide');m.click('#example')
  ck('mobile no page overflow',m.evaluate('document.documentElement.scrollWidth<=innerWidth'))
  ck('mobile result reachable',m.locator('.result-callout').is_visible())
  m.screenshot(path=str(ROOT/'docs/screenshots/review-mobile.png'),full_page=True)
  m.click('[data-tab=learn]');ck('mobile metrics no overflow',m.evaluate('document.documentElement.scrollWidth<=innerWidth'));ck('mobile matrix',m.locator('table').is_visible())
  browser.close()
http.shutdown()
(ROOT/'docs/browser-results.json').write_text(json.dumps({'checks':checks,'total':len(checks),'browser':'Chromium 158 headless','status':'passed'},indent=2))
print('PASSED',len(checks),'checks:',', '.join(checks))
