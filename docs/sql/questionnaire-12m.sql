WITH tr12 AS (SELECT farm_no, animal_key, treatment_date AS td, LAG(treatment_date) OVER (PARTITION BY farm_no, animal_key ORDER BY treatment_date) AS prev FROM `hachaklait_mart.treatments` WHERE treatment_code = 702 AND treatment_date >= DATE_SUB(CURRENT_DATE('Asia/Jerusalem'), INTERVAL 1095 DAY)),
lamall AS (SELECT farm_no, animal_key, diagnosis_date FROM `hachaklait_mart.diagnoses` WHERE health_event = 'lameness'),
hooftx AS (SELECT farm_no, animal_key, treatment_date FROM `hachaklait_mart.treatments` WHERE treatment_code IN (561, 562, 598, 541, 542)),
kb AS (SELECT t.farm_no AS farm_no, t.animal_key AS animal_key, t.td AS td, t.prev AS prev, MAX(IF(l.diagnosis_date IS NULL, 0, 1)) AS lb, MAX(IF(x.treatment_date IS NULL, 0, 1)) AS tn FROM tr12 t LEFT JOIN lamall l ON l.farm_no = t.farm_no AND l.animal_key = t.animal_key AND l.diagnosis_date BETWEEN DATE_SUB(t.td, INTERVAL 14 DAY) AND t.td LEFT JOIN hooftx x ON x.farm_no = t.farm_no AND x.animal_key = t.animal_key AND x.treatment_date BETWEEN DATE_SUB(t.td, INTERVAL 3 DAY) AND DATE_ADD(t.td, INTERVAL 3 DAY) GROUP BY 1, 2, 3, 4),
k AS (SELECT farm_no, animal_key, td, prev, IF(lb = 1 OR tn = 1 OR (prev IS NOT NULL AND DATE_DIFF(td, prev, DAY) <= 60), 0, 1) AS is_prev FROM kb WHERE td >= DATE_SUB(CURRENT_DATE('Asia/Jerusalem'), INTERVAL 365 DAY)),
day12 AS (SELECT farm_no, td, COUNT(DISTINCT animal_key) AS cows FROM k GROUP BY 1, 2),
dz AS (SELECT farm_no, animal_key, diagnosis_date AS dt, days_from_calving AS dim, EXTRACT(MONTH FROM diagnosis_date) AS mo, REGEXP_REPLACE(diagnosis, r'[\s".,\-]', '') AS z FROM `hachaklait_mart.diagnoses` WHERE health_event = 'lameness' AND diagnosis_date >= DATE_SUB(CURRENT_DATE('Asia/Jerusalem'), INTERVAL 1095 DAY)),
cl AS (SELECT farm_no, animal_key, dt, dim, mo, z,
   CASE WHEN z LIKE '%פרק%' OR z LIKE '%פריק%' OR z LIKE '%גיד%' OR z LIKE '%גוניטיס%' OR z LIKE '%שבר%' THEN 'upper'
        WHEN z LIKE '%עורהטלף%' OR z LIKE '%DD%' OR z LIKE '%פנריציום%' OR z LIKE '%עורביןטלפית%' OR z LIKE '%שחיקתעקב%' THEN 'dd'
        WHEN z LIKE '%נמק%' OR z LIKE '%גוףזר%' THEN 'toe'
        WHEN z LIKE '%צליעה%' THEN 'plain' ELSE 'horn' END AS cls FROM dz),
mix AS (SELECT farm_no, COUNTIF(cls = 'dd') AS n_dd, COUNTIF(cls = 'horn') AS n_horn, COUNTIF(cls = 'toe') AS n_toe, COUNTIF(cls = 'upper') AS n_upper, COUNTIF(cls = 'plain') AS n_plain, COUNT(*) AS n_all,
   COUNTIF(dim IS NOT NULL) AS n_dim, COUNTIF(dim <= 60) AS dim_early, COUNTIF(dim BETWEEN 61 AND 150) AS dim_mid,
   COUNTIF(mo IN (6, 7, 8, 9)) AS n_summer, COUNTIF(mo IN (12, 1, 2, 3)) AS n_winter FROM cl GROUP BY 1),
tr1y AS (SELECT farm_no, animal_key FROM `hachaklait_mart.treatments` WHERE treatment_code = 702 AND treatment_date >= DATE_SUB(CURRENT_DATE('Asia/Jerusalem'), INTERVAL 365 DAY) GROUP BY 1, 2),
d1y AS (SELECT farm_no, animal_key,
   MAX(IF(z LIKE '%עורהטלף%' OR z LIKE '%DD%', 1, 0)) AS dd, MAX(IF(z LIKE '%כיבסוליה%' OR z LIKE '%אבצססוליה%', 1, 0)) AS su,
   MAX(IF(z LIKE '%קולבן%', 1, 0)) AS wld, MAX(IF(z LIKE '%נמק%', 1, 0)) AS toe,
   MAX(IF(z LIKE '%פנריציום%', 1, 0)) AS fr, MAX(IF(z LIKE '%שחיקתעקב%', 1, 0)) AS hhe,
   MAX(IF(z NOT LIKE '%צליעה%' AND NOT (z LIKE '%פרק%' OR z LIKE '%פריק%' OR z LIKE '%גיד%' OR z LIKE '%גוניטיס%' OR z LIKE '%שבר%'), 1, 0)) AS anyles
 FROM (SELECT farm_no, animal_key, REGEXP_REPLACE(diagnosis, r'[\s".,\-]', '') AS z FROM `hachaklait_mart.diagnoses` WHERE health_event = 'lameness' AND diagnosis_date >= DATE_SUB(CURRENT_DATE('Asia/Jerusalem'), INTERVAL 365 DAY)) GROUP BY 1, 2),
prev90 AS (SELECT farm_no, COUNT(*) AS n, COUNTIF(gap <= 90) AS rep FROM (SELECT farm_no, DATE_DIFF(dt, LAG(dt) OVER (PARTITION BY farm_no, animal_key ORDER BY dt), DAY) AS gap FROM cl WHERE cls <> 'upper') WHERE gap IS NOT NULL GROUP BY 1),
cowex AS (SELECT x.farm_no AS farm_no, COUNT(*) AS n, COUNTIF(x.reason LIKE '%רגל%' OR x.reason LIKE '%צולע%') AS leg FROM `hachaklait_mart.exits` x JOIN (SELECT DISTINCT farm_no, animal_key FROM `hachaklait_mart.calvings` WHERE event_type = 'calving' AND opened_lactation) c ON c.farm_no = x.farm_no AND c.animal_key = x.animal_key WHERE NOT x.is_transfer AND x.exit_date >= DATE_SUB(CURRENT_DATE('Asia/Jerusalem'), INTERVAL 365 DAY) GROUP BY 1),
herd AS (SELECT farm_no, COUNTIF(is_milking OR is_dry) AS cows FROM `hachaklait_mart.herd_now` GROUP BY 1),
camp AS (SELECT farm_no, STRING_AGG(CAST(m AS STRING), ',' ORDER BY cows DESC LIMIT 2) AS top_months FROM (SELECT farm_no, EXTRACT(MONTH FROM td) AS m, SUM(cows) AS cows FROM day12 GROUP BY 1, 2) GROUP BY 1),
caps AS (SELECT farm_no, COUNTIF(cows >= 20) AS round_days, APPROX_QUANTILES(IF(cows >= 20, cows, NULL), 2)[OFFSET(1)] AS cap_med, SUM(cows) AS all_cows, SUM(IF(cows >= 20, cows, 0)) AS round_cows FROM day12 GROUP BY 1),
gaps AS (SELECT farm_no, COUNT(*) AS n, COUNTIF(d BETWEEN 151 AND 210) AS win, COUNTIF(d <= 30) AS ret FROM (SELECT farm_no, DATE_DIFF(td, prev, DAY) AS d FROM k WHERE is_prev = 1 AND prev IS NOT NULL AND DATE_DIFF(td, prev, DAY) BETWEEN 1 AND 900) GROUP BY 1)
SELECT h.farm_no AS farm_no, h.cows AS herd_cows,
  (SELECT COUNT(*) FROM tr1y t WHERE t.farm_no = h.farm_no) AS trimmed,
  (SELECT COUNT(*) FROM k WHERE k.farm_no = h.farm_no) AS trims,
  (SELECT COUNTIF(is_prev = 1) FROM k WHERE k.farm_no = h.farm_no) AS trims_prev,
  c.round_days AS round_days, c.cap_med AS cap_med, c.all_cows AS all_cows, c.round_cows AS round_cows, cp.top_months AS top_months,
  g.n AS gap_n, g.win AS gap_win, g.ret AS gap_ret,
  (SELECT SUM(anyles) FROM d1y WHERE d1y.farm_no = h.farm_no) AS cows_lesion,
  (SELECT SUM(dd) FROM d1y WHERE d1y.farm_no = h.farm_no) AS n_dd1, (SELECT SUM(su) FROM d1y WHERE d1y.farm_no = h.farm_no) AS n_su1,
  (SELECT SUM(wld) FROM d1y WHERE d1y.farm_no = h.farm_no) AS n_wld1, (SELECT SUM(toe) FROM d1y WHERE d1y.farm_no = h.farm_no) AS n_toe1,
  (SELECT SUM(fr) FROM d1y WHERE d1y.farm_no = h.farm_no) AS n_fr1, (SELECT SUM(hhe) FROM d1y WHERE d1y.farm_no = h.farm_no) AS n_hhe1,
  m.n_dd AS n_dd, m.n_horn AS n_horn, m.n_toe AS n_toe, m.n_upper AS n_upper, m.n_plain AS n_plain, m.n_all AS n_all,
  m.n_dim AS n_dim, m.dim_early AS dim_early, m.dim_mid AS dim_mid, m.n_summer AS n_summer, m.n_winter AS n_winter,
  p.n AS recur_n, p.rep AS recur_rep, e.n AS cow_exits, e.leg AS leg_exits
FROM herd h LEFT JOIN caps c ON c.farm_no = h.farm_no LEFT JOIN camp cp ON cp.farm_no = h.farm_no
LEFT JOIN gaps g ON g.farm_no = h.farm_no LEFT JOIN mix m ON m.farm_no = h.farm_no
LEFT JOIN prev90 p ON p.farm_no = h.farm_no LEFT JOIN cowex e ON e.farm_no = h.farm_no
ORDER BY 1
