import json,re
from playwright.sync_api import sync_playwright
P=json.load(open('../../../tests/profile.json'))
out={}
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page()
    pg.route(lambda u:'fonts.g' in u,lambda r:r.abort())
    pg.goto('file:///tmp/mishkefet-check/app-check.html'); pg.wait_for_timeout(400)
    for t in ['hoof','calf','udder','post']:
        out[t]=pg.evaluate("""([t,P])=>{const S=window.__X.S();Object.assign(S,P);S.focus=t;S.thai=true;window.__X.openDoc();
          const sh=[...document.querySelectorAll('#doc .sheet')];const res=[];sh.forEach(s=>{if(!s.classList.contains('thp'))res.push(s.innerText);else res[res.length-1]+='\\n'+s.innerText;});return res;}""",[t,P])
    b.close()
D=re.compile(r'\d{1,2}[./]\d{1,2}[./]\d{2,4}')
out={k:[D.sub('',x) for x in v] for k,v in out.items()}
json.dump(out,open('mm/pagetext.json','w'),ensure_ascii=False)
print({k:len(v) for k,v in out.items()})
