import json, runpy, sys
from playwright.sync_api import sync_playwright
T = runpy.run_path('mm/tree.py')
LOGIC = T['LOGIC']
MKV = sys.argv[1] if len(sys.argv) > 1 else 'v70'

# id, topic, title, readable lines, app inputs
CASES = [
 ('h1', 'hoof', 'כיבים אחרי הקיץ', ['שכיחות צליעה 18%', 'כיב סוליה 11%, קו לבן 7%, DD פעיל 3%', 'רוב הצליעות ב-60 הימים הראשונים', 'יותר צליעות אחרי הקיץ', 'הפרות לא רובצות יותר מ-4 שעות ביום', 'יש אמבטיה, רגליים נקיות, טילופים נרשמים במערכת'],
  dict(h_hasData='yes', h_lamePct=18, h_su=11, h_wld=7, h_dd=3, h_main='horn', h_timing='early', h_season='summer', standTime='gt4', bath=True, h_legs='clean', h_records='system', h_floor='ok', h_heifDD='no')),
 ('h2', 'hoof', 'DD שלא יורד', ['שכיחות צליעה 16%', 'DD פעיל 19%, שחיקת עקב 14%, כיב סוליה 3%', 'נמצא DD בעגלות לפני המלטה', 'רוב הרגליים מלוכלכות', 'אין אמבטיית טבילה', 'הפרות רובצות כרגיל (עד 3 שעות עמידה)'],
  dict(h_hasData='yes', h_lamePct=16, h_dd=19, h_hhe=14, h_su=3, h_main='dd', h_heifDD='yes', h_legs='dirty', bath=False, standTime='le3', h_records='system', h_floor='ok', h_timing='spread', h_season='none')),
 ('h3', 'hoof', 'הרבה צולעות, אין רישום', ['שכיחות צליעה 24%', 'אין נתוני נגעים מהטילוף', 'הטילופים נרשמים על נייר', 'בטון שחוק וחלק', 'המטלף לא יודע מה רואה הכי הרבה'],
  dict(h_hasData='yes', h_lamePct=24, h_main='unknown', h_records='paper', h_floor='slippery', bath=True, h_legs='some', standTime='unknown', h_timing='unknown', h_season='unknown', h_heifDD='unknown')),
 ('c1', 'calf', 'תמותה מוקדמת', ['תמותה עד גמילה 9%', 'העברה פסיבית חלשה ב-28% מהנבדקים', 'שלשולים 20%', 'אין רפרקטומטר, אין בנק קולוסטרום', 'אין מענה להמלטות בלילה'],
  dict(cb_hasData='yes', cb_mort=9, cb_fpt=28, cb_diar=20, cb_main='death', c_brix=False, c_bank=False, c_night='no', c_issues=[], c_cooling='fans', c_liters=8, c_plan='enhanced')),
 ('c2', 'calf', 'שלשולים בשבוע השני', ['שלשולים 48% מהעגלים', 'תמותה 4%', 'סומנו: שלשול בשבוע הראשון וקריפטוספורידיום', 'יש רפרקטומטר ובנק קולוסטרום, יש מענה בלילה'],
  dict(cb_hasData='yes', cb_diar=48, cb_mort=4, cb_main='diar', c_issues=['ecoli', 'crypto'], c_brix=True, c_bank=True, c_night='yes', c_cooling='fans', c_liters=8, c_plan='enhanced')),
 ('c3', 'calf', 'נשימתי וגדילה איטית', ['נשימתי 22%', 'תוספת משקל יומית 0.55 ק״ג', '4 ליטר ביום בשיא, הזנה רגילה', 'אין מאווררים (צל בלבד)', 'סומן נשימתי בבעיות'],
  dict(cb_hasData='yes', cb_resp=22, cb_adg=0.55, cb_main='resp', c_liters=4, c_plan='regular', c_cooling='shade', c_issues=['resp'], c_brix=True, c_bank=True, c_night='yes')),
 ('u1', 'udder', 'תאים גבוהים וכרוניות', ['תאים במכל 380 אלף', 'כרוניות 18%', 'פרות מעל 200,000: 26%', 'יש כרגע מחולל מדבק בעדר', 'פרות מטופלות נחלבות עם כולן'],
  dict(ub_hasData='yes', u_bulk=380, ub_chronic=18, ub_high=26, ub_main='contag', u_contag='yes', u_treated='with', u_dry='paper', u_gradual='week')),
 ('u2', 'udder', 'הרבה דלקות קליניות', ['דלקות קליניות 4.5 ל-100 פרות בחודש', 'הדבקות חדשות 9%', 'מגבת משותפת', 'תאים במכל 190 אלף', 'אין מחולל מדבק ידוע'],
  dict(ub_hasData='yes', ub_clin=4.5, ub_new=9, u_bulk=190, ub_main='env', u_dry='shared', u_contag='no', u_treated='last', u_gradual='week')),
 ('u3', 'udder', 'מבכירות ופרות אחרי המלטה מעל הסף', ['אחרי המלטה מעל הסף 22%', 'ייבוש בבת אחת', 'הדבקות חדשות 5%', 'תאים במכל 210 אלף'],
  dict(ub_hasData='yes', ub_fresh=22, ub_new=5, u_bulk=210, ub_main='dry', u_gradual='no', u_dry='paper', u_contag='no', u_treated='last')),
 ('p1', 'post', 'אצירות ומטריטיס', ['אצירת שליה 15%', 'מטריטיס 24%', 'פחות מ-15 מ״ר לפרה ביבשות', 'מעבירים לתא ההמלטה מוקדם'],
  dict(pb_hasData='yes', pb_rp=15, pb_met=24, pb_main='uterus', p_space='low', p_move='early', p_bunk='ok', p_bcs=True, p_ca='risk')),
 ('p2', 'post', 'קטוזיס והיסטים', ['קטוזיס קלינית 8%', 'היסט קיבה 6%', 'פחות מ-80 ס״מ אבוס לפרה', 'לא מודדים מצב גוף'],
  dict(pb_hasData='yes', pb_ket=8, pb_da=6, pb_main='energy', p_bunk='low', p_bcs=False, p_space='ok', p_move='active', p_ca='risk')),
 ('p3', 'post', 'קדחת חלב והוצאות', ['קדחת חלב קלינית 6%', 'הוצאה ותמותה עד יום 60: 12%', 'לא נותנים תוסף סידן', 'אצירת שליה 7%'],
  dict(pb_hasData='yes', pb_mf=6, pb_out=12, pb_rp=7, pb_main='calcium', p_ca='none', p_space='ok', p_bunk='ok', p_bcs=True, p_move='active')),
]

act2pat = {}
for topic, pats in LOGIC.items():
    for t, sig, act in pats:
        for a in act: act2pat[(topic, a)] = t

base = {'farm': 'משק מקרה', 'cows': 400, 'software': 'נע״ה', '_t': None}
out = []
with sync_playwright() as p:
    b = p.chromium.launch()
    for cid, topic, title, lines, inp in CASES:
        ctx = b.new_context(); pg = ctx.new_page()
        pg.route(lambda u: 'fonts.g' in u, lambda r: r.abort())
        pg.goto('file:///tmp/mishkefet-check/app-check.html'); pg.wait_for_timeout(300)
        acts = pg.evaluate("""([t,B,I])=>{const S=window.__X.S();Object.assign(S,B,I);S.focus=t;window.__X.openDoc();
          const T=x=>(x||'').replace(/\\s+/g,' ').trim();
          const sh=document.querySelector('#doc .sheet');const box=sh.querySelector('.agreedBox');
          let pri=[];try{pri=JSON.parse((box&&box.dataset.pri)||'[]');}catch(e){}
          if(!pri.length){[...sh.querySelectorAll('tr')].forEach(r=>{const c=r.cells[0];if(c&&c.textContent.includes('3 הדברים הראשונים'))pri.push(T(c.textContent.replace('3 הדברים הראשונים','')));});}
          const pats=[...sh.querySelectorAll('.card.pat h3')].map(h=>T(h.textContent).replace(/^(עיקרי|משני): /,''));
          return {pri,pats};}""", [topic, base, inp])
        pats = acts['pats']; acts = acts['pri']
        for a in acts:
            pt = act2pat.get((topic, a))
            if pt and pt not in pats: pats.append(pt)
        ctx.close()
        out.append({'id': cid, 'topic': topic, 'title': title, 'lines': lines, 'mk': {'patterns': pats, 'actions': acts, 'ver': MKV}})
        print(cid, pats, len(acts))
    b.close()
json.dump(out, open('mm/cases.json', 'w'), ensure_ascii=False, indent=1)
