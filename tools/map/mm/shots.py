import json,os
from playwright.sync_api import sync_playwright
from PIL import Image
P=json.load(open('../../../tests/profile.json'))
OUT='mm/site/img'
def jpg(png,dst,maxw):
    im=Image.open(png).convert('RGB')
    if im.width>maxw: im=im.resize((maxw,int(im.height*maxw/im.width)),Image.LANCZOS)
    im.save(dst,'JPEG',quality=72,optimize=True,progressive=True); os.remove(png)
with sync_playwright() as p:
    b=p.chromium.launch()
    # questionnaire
    pg=b.new_page(viewport={'width':430,'height':900},device_scale_factor=2)
    pg.route(lambda u:'fonts.g' in u,lambda r:r.abort())
    pg.goto('file:///tmp/mishkefet-check/app-check.html'); pg.wait_for_timeout(500)
    pg.evaluate("""()=>{document.querySelectorAll('.screen').forEach(s=>s.classList.remove('on'));const sc=document.querySelector('.panel').closest('.screen');if(sc)sc.classList.add('on');}""")
    pg.add_style_tag(content='#nav,.navbar,[class*=sticky]{display:none!important}')
    pg.evaluate("()=>{document.querySelectorAll('body *').forEach(e=>{const c=getComputedStyle(e);if(c.position==='fixed'||c.position==='sticky')e.style.setProperty('display','none','important');});}")
    pg.evaluate("()=>{document.querySelectorAll('section.panel [data-if]').forEach(e=>{e.hidden=false;e.style.setProperty('display','block','important');});}")
    np=pg.evaluate("document.querySelectorAll('section.panel').length")
    for i in range(np):
        pg.evaluate("i=>{document.querySelectorAll('section.panel').forEach((p,j)=>p.classList.toggle('on',j===i));window.scrollTo(0,0);}",i)
        pg.wait_for_timeout(60)
        panel=pg.locator('section.panel').nth(i)
        bb=panel.bounding_box(); sy=pg.evaluate('window.scrollY')
        pg.screenshot(path=f'{OUT}/s{i}.png',full_page=True,clip={'x':0,'y':bb['y']+sy-6,'width':430,'height':bb['height']+12}); jpg(f'{OUT}/s{i}.png',f'{OUT}/s{i}.jpg',760)
        nq=panel.locator('.q').count()
        for k in range(nq):
            q=panel.locator('.q').nth(k)
            if q.bounding_box() and q.bounding_box()['height']>4:
                q.screenshot(path=f'{OUT}/q{i}-{k}.png'); jpg(f'{OUT}/q{i}-{k}.png',f'{OUT}/q{i}-{k}.jpg',760)
    pg.close()
    # pages
    pg=b.new_page(viewport={'width':1000,'height':1400},device_scale_factor=1)
    pg.route(lambda u:'fonts.g' in u,lambda r:r.abort())
    pg.goto('file:///tmp/mishkefet-check/app-check.html'); pg.wait_for_timeout(500)
    for t in ['hoof','calf','udder','post']:
        pg.evaluate("([t,P])=>{const S=window.__X.S();Object.assign(S,P);S.focus=t;S.thai=true;window.__X.openDoc();}",[t,P]); pg.wait_for_timeout(700)
        pg.add_style_tag(content='#doc .sheet.thp{display:block!important}')
        sh=pg.locator('#doc .sheet'); n=sh.count(); i=-1
        for j in range(n):
            el=sh.nth(j); thai='thp' in (el.get_attribute('class') or '')
            if not thai: i+=1; name=f'p-{t}-{i}'
            else: name=f'p-{t}-{i}-th'
            if not el.is_visible(): print('invisible',name); continue
            el.screenshot(path=f'{OUT}/{name}.png'); jpg(f'{OUT}/{name}.png',f'{OUT}/{name}.jpg',900)
    b.close()
