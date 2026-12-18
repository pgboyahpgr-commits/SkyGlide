"""Time the real panel with a fake native bridge, never a live microphone.

Run: CHROME=/usr/bin/chromium python tests/voice_responsiveness.py
Only the report goes to stdout. No audio, screenshots or recognized text is saved.
"""
import argparse
import json
import math
import os
import platform
from pathlib import Path
import statistics
import subprocess
import sys

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

BRIDGE = """
window.trace = [];
window.hostBridge = async raw => {
  const [,op,...args] = raw.split('|').map(decodeURIComponent);
  trace.push({op, first: args[0], at: performance.now()});
  if (op === 'init') return 'Fixture Notepad';
  if (op === 'config') return {provider:'basic',model:'',flags:'000000'};
  if (op === 'personal') return JSON.stringify({standby:true,speechInput:'embedded'});
  if (op === 'look') return {windowId:'100',id:1,title:'Fixture Notepad',labels:[]};
  if (op === 'embeddedSpeech') return true;
  return true;
};
"""

TRIAL = """
async () => {
  const $ = id => document.getElementById(id);
  const assert = (pass, detail) => { if (!pass) throw new Error(detail) };
  signal('micReady','');
  assert($('state').textContent === 'Standby', 'standby not active');
  const forbidden = new Set(['act','ask','chat','editNotepad','writeNotepad']);
  let start = trace.length;
  signal('draft', 'Hey SkyGlide, walk me through open Calculator then snap right');
  assert($('review').hidden && !trace.slice(start).some(e=>forbidden.has(e.op)),
         'provisional speech must not open review or execute');
  const ready = () => !$('review').hidden &&
    $('planList').querySelector('[aria-current="step"]')?.textContent.includes('Open Calculator');
  // Register before delivery so even synchronous DOM changes are counted.
  const visible = new Promise((resolve,reject) => {
    let timer;
    const observer = new MutationObserver(() => {
      if (!ready()) return;
      clearTimeout(timer); observer.disconnect(); resolve(performance.now());
    });
    observer.observe($('shell'), {attributes:true, childList:true, subtree:true, characterData:true});
    timer = setTimeout(()=>{observer.disconnect();reject(Error('no review: '+$('state').textContent))},2500);
  });
  const begin = performance.now();
  signal('heard','Hey SkyGlide, walk me through open Calculator then snap right');
  const reviewAt = await visible;
  const code = $('hint').textContent.match(/“([^”]+)”/)?.[1];
  assert(code && !trace.slice(start).some(e=>forbidden.has(e.op)), 'missing approval or early action');
  const mark = trace.length;
  const cancelAt = performance.now();
  signal('heard','Stop');
  const stop = trace.slice(mark).find(e=>e.op==='stop'&&e.first==='all');
  assert(stop && $('review').hidden && $('planCard').hidden, 'Stop failed to revoke review');
  signal('heard',code);
  // Longer than the native-action preparation timer in the local panel.
  await new Promise(resolve=>setTimeout(resolve,500));
  assert(!trace.slice(start).some(e=>forbidden.has(e.op)), 'action after cancellation');
  signal('heard','Go to sleep');
  return {final_to_review_dom_ms: reviewAt-begin, stop_final_to_revoke_request_ms: stop.at-cancelAt};
}
"""

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runs', type=int, default=25)
    args = parser.parse_args()
    if not 1 <= args.runs <= 500:
        parser.error('runs must be within 1–500')
    subprocess.run([sys.executable,'windows/build.py','--ui'],cwd=ROOT,check=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv('CHROME') or None, args=['--disable-gpu','--disable-software-rasterizer'], timeout=20000)
        page = browser.new_page(viewport={'width':410,'height':640},reduced_motion='reduce')
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.add_init_script(BRIDGE)
        page.goto((ROOT/'dist/Windows/panel.html').as_uri()+'?voice')
        assert page.evaluate("trace.some(e=>e.op==='mic' && e.first==='on')"), 'microphone fixture not initialized'
        page.evaluate(TRIAL)  # warmup excluded
        samples = [page.evaluate(TRIAL) for _ in range(args.runs)]
        if errors:
            raise RuntimeError(errors)
        out = {
            'scope':'synthetic final transcript -> panel DOM or revocation request; native host mocked',
            'not_measured':['microphone','speech recognition','OS cancellation','display scanout','hardware latency'],
            'platform':platform.system()+' '+platform.machine(),
            'browser':browser.version,
            'warmups':1,'runs':args.runs,'metrics':{},
        }
        for field in samples[0]:
            vals = sorted(s[field] for s in samples)
            out['metrics'][field] = {'p50':round(statistics.median(vals),3),
                                    'p95':round(vals[math.ceil(.95*len(vals))-1],3),
                                    'max':round(vals[-1],3)}
        print(json.dumps(out,indent=2))
        browser.close()

if __name__ == '__main__':
    main()
