function fillHoof(r, opt) {
  var o = opt || {}, COV = o.coverageGate == null ? 10 : o.coverageGate;
  var F = {}, pct = function (a, b) { return b ? Math.round(1000 * a / b) / 10 : null; };
  var put = function (k, v, src, why) { F[k] = { v: v, src: src, why: why || '' }; };

  var roundShare = r.all_cows ? 100 * r.round_cows / r.all_cows : 0;
  var model = roundShare >= 70 ? 'calendar' : (roundShare < 20 ? 'timely' : 'mixed');
  var cov = pct(r.cows_lesion, r.trimmed);

  put('h_hasData', 'yes', 'data');
  put('h_kper', '12m', 'data');
  put('h_ksrc', 'system', 'data');
  put('h_records', 'system', 'data', 'הטילופים מגיעים מספר העדר');

  var mix = [['horn', r.n_horn], ['dd', r.n_dd], ['toe', r.n_toe]].sort(function (a, b) { return b[1] - a[1]; });
  if (mix[0][1] < 5 || mix[0][1] === mix[1][1]) put('h_main', 'unknown', 'data', 'מעט מדי אבחנות עם נגע');
  else put('h_main', mix[0][0], 'data', mix[0][1] + ' מול ' + mix[1][1] + ', שלוש שנים');

  if (r.n_dim < 30) put('h_timing', 'unknown', 'data', 'מעט מדי אבחנות עם ימים בחלב');
  else {
    var e = r.dim_early / r.n_dim, m = r.dim_mid / r.n_dim;
    put('h_timing', e >= 0.4 ? 'early' : (m >= 0.4 ? 'mid' : 'spread'), 'data',
      Math.round(100 * e) + '% עד יום 60, ' + Math.round(100 * m) + '% בימים 61 עד 150');
  }

  var sw = r.n_summer + r.n_winter;
  if (sw < 30) put('h_season', 'unknown', 'data', 'מעט מדי אבחנות');
  else if (r.n_summer >= 1.5 * r.n_winter) put('h_season', 'summer', 'data', r.n_summer + ' בקיץ מול ' + r.n_winter + ' בחורף');
  else if (r.n_winter >= 1.5 * r.n_summer) put('h_season', 'winter', 'data', r.n_winter + ' בחורף מול ' + r.n_summer + ' בקיץ');
  else put('h_season', 'none', 'data', r.n_summer + ' בקיץ מול ' + r.n_winter + ' בחורף');

  if (r.cap_med) put('h_cap', r.cap_med, 'data', 'חציון ביום סבב');
  else put('h_cap', null, 'ask', 'אין ימי סבב, טילוף בעיתו');

  if (model === 'calendar' && r.top_months) {
    var mm = String(r.top_months).split(',').map(Number);
    put('camp1', mm[0], 'data'); put('camp2', mm[1], 'data');
  } else { put('camp1', null, 'ask'); put('camp2', null, 'ask'); }

  put('h_cullFeet', pct(r.leg_exits, r.cow_exits), 'data', r.leg_exits + ' מתוך ' + r.cow_exits + ' יציאות פרות');

  var lesionFields = [['h_dd', r.n_dd1], ['h_su', r.n_su1], ['h_wld', r.n_wld1], ['h_toe', r.n_toe1], ['h_fr', r.n_fr1], ['h_hhe', r.n_hhe1]];
  lesionFields.forEach(function (p) {
    if (cov != null && cov >= COV) put(p[0], pct(p[1], r.trimmed), 'data', 'מתוך ' + r.trimmed + ' פרות שטולפו');
    else put(p[0], null, 'blocked', 'רק ' + (cov == null ? 0 : cov) + '% מהפרות שטולפו קיבלו קוד נגע');
  });

  put('h_lamePct', null, 'ask', 'אין ציון הליכה ואין מצלמה');
  put('h_recur', null, 'ask', 'טרם מחושב: דורש מכנה של פרות שטופלו, לא זוגות אבחנות');
  ['h_heifDD', 'h_method', 'h_report', 'h_mark', 'h_between', 'scoreFreq', 'visit'].forEach(function (k) { put(k, null, 'ask'); });

  F._model = model;
  F._coverage = cov;
  F._prevPct = pct(r.trims_prev, r.trims);
  F._winPct = pct(r.gap_win, r.gap_n);
  F._coverPct = pct(r.trimmed, r.herd_cows);
  return F;
}
if (typeof module !== 'undefined') module.exports = fillHoof;
