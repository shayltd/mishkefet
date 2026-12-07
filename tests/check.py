"""Builds /tmp/mishkefet-check/app-check.html from src/ and checks every printed page fits A4.
Usage: python3 tests/check.py [--shots]   (prints OVERn for overflow, HEB: for Hebrew left on Thai pages)
Must run before lint.py and the map tools, which use app-check.html."""
import sys,json,re
from playwright.sync_api import sync_playwright
import os
HERE=os.path.dirname(os.path.abspath(__file__))
SRC=sys.argv[-1] if sys.argv[-1].endswith('.html') else os.path.join(HERE,'..','src','mishkefet.html'); OUT='/tmp/mishkefet-check'
os.makedirs(OUT+'/pages',exist_ok=True)
s=open(SRC).read(); i=s.rindex('</script>'); j=s.rindex('})();',0,i)
s=s[:j]+"window.__X={S:()=>S,openDoc,autoFit,goTopic,goFocus,thText,thOne,farmObj,applyLoaded,heLat};\n"+s[j:]
open(OUT+'/app-check.html','w').write(s)
A=[a for a in sys.argv[1:] if not a.startswith('--') and not a.endswith('.html')]
P=json.load(open(os.path.join(HERE,'profile.json'))) if not A else json.loads(A[0])
shots='--shots' in sys.argv
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1300,'height':1200},device_scale_factor=1)
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m: errs.append(m.text) if m.type=='error' else None)
    pg.route(lambda u:'fonts.g' in u,lambda r:r.abort())
    pg.goto('file://'+OUT+'/app-check.html'); pg.wait_for_timeout(500)
    for t in ['hoof','calf','udder','post']:
        pg.emulate_media(media='screen')
        pg.evaluate("([t,P])=>{const S=window.__X.S();Object.assign(S,P);S.focus=t;S.thai=true;window.__X.openDoc();}",[t,P]); pg.wait_for_timeout(700)
        pg.evaluate("()=>document.fonts.ready.then(()=>window.__X.autoFit(document.getElementById('doc')))"); pg.wait_for_timeout(200)
        pg.emulate_media(media='print'); pg.wait_for_timeout(150)
        info=pg.evaluate("""()=>[...document.querySelectorAll('#doc .sheet')].filter(s=>getComputedStyle(s).display!=='none').map(s=>{const r=s.getBoundingClientRect();
          const pc=s.querySelector('.pc');let over=0;s.querySelectorAll('.pc *').forEach(e=>{const b=e.getBoundingClientRect();if(b.height&&b.bottom>r.bottom-8)over=Math.max(over,b.bottom-(r.bottom-8));});
          const th=s.classList.contains('thp');const heb=th?(s.innerText.match(/[\\u0590-\\u05FF]+/g)||[]):[];
          return {g:s.querySelectorAll(".gapn").length,t:(s.querySelector('h1')||{}).textContent,th,over:Math.round(over),z:pc?pc.style.zoom||'1':'',heb:[...new Set(heb)].slice(0,8),h:Math.round(r.height)};})""")
        for k,x in enumerate(info):
            flag=('OVER%d'%x['over'] if x['over']>0 else '')+(' HEB:'+' '.join(x['heb']) if x['heb'] else '')
            print(t,k+1,'g%d'%x['g'],('TH ' if x['th'] else '')+x['t'][:40],'z='+x['z'],flag)
        if shots:
            for k,e in enumerate(pg.query_selector_all('#doc .sheet')):
                e.screenshot(path=f"{OUT}/pages/{t}-{k+1:02d}.png")
    print('ERRORS:',errs[:10])
    b.close()
