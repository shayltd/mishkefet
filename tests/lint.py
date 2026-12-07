"""משקפת slop-lint: measures every printed page against the design constitution."""
import json,sys,re
from playwright.sync_api import sync_playwright
import os
P=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'profile.json')))
JS=r"""
(sh)=>{
 const PAL=['rgb(44, 44, 102)','rgb(23, 23, 46)','rgb(102, 101, 124)','rgb(155, 44, 34)','rgb(255, 255, 255)','rgba(0, 0, 0, 0)'];
 const near=(c)=>{const m=c.match(/[\d.]+/g);if(!m)return true;const [r,g,b,a]=m.map(Number);if(a===0)return true;
   // allow tints of palette (light rows): very light greys/warm whites
   if(r>225&&g>225&&b>215)return true;
   return PAL.some(p=>{const q=p.match(/[\d.]+/g).map(Number);return Math.abs(q[0]-r)+Math.abs(q[1]-g)+Math.abs(q[2]-b)<30;});};
 const kind=sh.dataset.kind||'';
 let frames=0,bigSet=new Set(),sizes=new Set(),badColors=new Set(),icons=0,ls=0;
 sh.querySelectorAll('.pc *').forEach(e=>{
   const cs=getComputedStyle(e);if(cs.display==='none'||e.closest('table'))return;
   const bw=['Top','Right','Bottom','Left'].filter(s=>parseFloat(cs['border'+s+'Width'])>0&&cs['border'+s+'Style']!=='none').length;
   const bg=cs.backgroundColor;const al=(bg.match(/rgba\([^)]*,\s*([\d.]+)\)/)||[])[1];const hasBg=!(al!==undefined&&parseFloat(al)<0.1)&&!/rgb\(255, 255, 255\)/.test(bg);
   if(!e.matches('.gapn,.gapn *')&&(bw>=3||(hasBg&&e.children.length+e.textContent.trim().length>0&&e.offsetHeight>20))&&!e.parentElement.closest('[data-f]')){frames++;e.setAttribute('data-f','1');}
   if(e.matches('.material-symbols-outlined,.ms,i.ic,svg.ic'))icons++;
   [cs.color,bg,cs.borderTopColor].forEach(c=>{if(!near(c))badColors.add(c);});
 });
 sh.querySelectorAll('.pc *').forEach(e=>{const t=[...e.childNodes].filter(n=>n.nodeType===3&&n.textContent.trim()).length;if(!t)return;const cs=getComputedStyle(e);if(cs.display==='none')return;
   const fs=Math.round(parseFloat(cs.fontSize)*0.75);sizes.add(fs);if(fs>20&&!e.closest('h1'))bigSet.add(e.closest('.tl4,.tiles,.calc,.hero,.kpi,.scale')||e);
   if(parseFloat(cs.letterSpacing)>0.3&&/[֐-׿]/.test(e.textContent))ls++;});
 const txt=sh.innerText;
 const black=['/ת','/ה ','כדי לכוון','חשוב לציין','באופן שוטף','מהר באפשר','ככל הניתן','—'].filter(w=>txt.includes(w));
 let longS=0;if(kind==='wall')txt.split(/[.\n!?:·\t,]/).forEach(s=>{if(s.trim().split(/\s+/).length>12)longS++;});
 return {t:(sh.querySelector('h1')||{}).textContent,kind,frames,sizes:[...sizes].sort((a,b)=>a-b),big:bigSet.size,badColors:[...badColors].slice(0,4),icons,ls,black,longS};
}"""
LIM={'wall':3,'desk':2,'form':2}
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1300,'height':1200})
    pg.route(lambda u:'fonts.g' in u,lambda r:r.abort())
    pg.goto('file:///tmp/mishkefet-check/app-check.html'); pg.wait_for_timeout(400)
    tot=0
    for t in ['hoof','calf','udder','post']:
        pg.evaluate("([t,P])=>{const S=window.__X.S();Object.assign(S,P);S.focus=t;window.__X.openDoc();}",[t,P]); pg.emulate_media(media='print')
        for sh in pg.query_selector_all('#doc .sheet:not(.thp)'):
            r=sh.evaluate(JS); fails=[]
            if r['frames']>LIM.get(r['kind'],2): fails.append('מסגרות %d'%r['frames'])
            if len(r['sizes'])>4: fails.append('גדלים %s'%r['sizes'])
            if r['big']>1: fails.append('גדולים %d'%r['big'])
            if r['badColors']: fails.append('צבעים %s'%r['badColors'])
            if r['icons']: fails.append('אייקונים %d'%r['icons'])
            if r['ls']: fails.append('ריווח-אותיות %d'%r['ls'])
            if r['black']: fails.append('רשימה-שחורה %s'%r['black'])
            if r['longS']: fails.append('משפטים-ארוכים %d'%r['longS'])
            tot+=bool(fails)
            print(('✗ ' if fails else '✓ ')+t,r['kind'],r['t'][:28],' | '.join(fails))
        pg.emulate_media(media='screen')
    print('FAILED PAGES:',tot)
    b.close()
