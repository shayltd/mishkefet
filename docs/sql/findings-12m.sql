WITH t AS (SELECT farm_no, animal_key, treatment_date AS td, LAG(treatment_date) OVER (PARTITION BY farm_no, animal_key ORDER BY treatment_date) AS prev FROM `hachaklait_mart.treatments` WHERE treatment_code = 702 AND treatment_date >= DATE_SUB(CURRENT_DATE('Asia/Jerusalem'), INTERVAL 1095 DAY)),
lam AS (SELECT farm_no, animal_key, diagnosis_date FROM `hachaklait_mart.diagnoses` WHERE health_event = 'lameness'),
tx AS (SELECT farm_no, animal_key, treatment_date FROM `hachaklait_mart.treatments` WHERE treatment_code IN (561, 562, 598, 541, 542)),
kb AS (SELECT t.farm_no AS farm_no, t.animal_key AS animal_key, t.td AS td, t.prev AS prev, MAX(IF(l.diagnosis_date IS NULL, 0, 1)) AS lam_before, MAX(IF(x.treatment_date IS NULL, 0, 1)) AS tx_near FROM t LEFT JOIN lam l ON l.farm_no = t.farm_no AND l.animal_key = t.animal_key AND l.diagnosis_date BETWEEN DATE_SUB(t.td, INTERVAL 14 DAY) AND t.td LEFT JOIN tx x ON x.farm_no = t.farm_no AND x.animal_key = t.animal_key AND x.treatment_date BETWEEN DATE_SUB(t.td, INTERVAL 3 DAY) AND DATE_ADD(t.td, INTERVAL 3 DAY) GROUP BY 1, 2, 3, 4),
kk AS (SELECT farm_no, animal_key, td, prev, IF(lam_before = 1 OR tx_near = 1 OR (prev IS NOT NULL AND DATE_DIFF(td, prev, DAY) <= 60), 'טיפולי', 'מניעתי') AS kind FROM kb WHERE td >= DATE_SUB(CURRENT_DATE('Asia/Jerusalem'), INTERVAL 365 DAY)),
cv AS (SELECT farm_no, animal_key, event_date FROM `hachaklait_mart.calvings` WHERE event_type = 'calving' AND opened_lactation),
tdim AS (SELECT kk.farm_no AS farm_no, DATE_DIFF(kk.td, MAX(cv.event_date), DAY) AS dim FROM kk JOIN cv ON cv.farm_no = kk.farm_no AND cv.animal_key = kk.animal_key AND cv.event_date <= kk.td AND cv.event_date > DATE_SUB(kk.td, INTERVAL 700 DAY) GROUP BY 1, kk.animal_key, kk.td HAVING dim BETWEEN 0 AND 700),
gaps AS (SELECT farm_no, DATE_DIFF(td, prev, DAY) AS d FROM kk WHERE prev IS NOT NULL AND DATE_DIFF(td, prev, DAY) BETWEEN 1 AND 900),
dn AS (SELECT farm_no, treatment_date, COUNT(*) AS per_day FROM `hachaklait_mart.treatments` WHERE treatment_code = 702 AND treatment_date >= DATE_SUB(CURRENT_DATE('Asia/Jerusalem'), INTERVAL 365 DAY) GROUP BY 1, 2),
rdz AS (SELECT farm_no, COUNT(DISTINCT IF(per_day >= 20, treatment_date, NULL)) AS rounds FROM dn GROUP BY 1),
dz AS (SELECT farm_no, animal_key, diagnosis_date, REGEXP_REPLACE(diagnosis, r'[\s".,\-]', '') AS z FROM `hachaklait_mart.diagnoses` WHERE health_event = 'lameness' AND diagnosis_date >= DATE_SUB(CURRENT_DATE('Asia/Jerusalem'), INTERVAL 365 DAY)),
dk AS (SELECT farm_no, animal_key, diagnosis_date, CASE WHEN z LIKE '%פרק%' OR z LIKE '%פריק%' OR z LIKE '%גיד%' OR z LIKE '%גוניטיס%' THEN 3 WHEN z LIKE '%פנריציום%' OR z LIKE '%עורהטלף%' OR z LIKE '%עורביןטלפית%' THEN 1 WHEN z LIKE '%צליעה%' THEN 4 ELSE 2 END AS kind FROM dz),
trt AS (SELECT dk.farm_no AS farm_no, dk.animal_key AS animal_key, dk.diagnosis_date AS dd, MAX(IF(r.treatment_date IS NULL, 0, 1)) AS treated FROM dk LEFT JOIN `hachaklait_mart.treatments` r ON r.farm_no = dk.farm_no AND r.animal_key = dk.animal_key AND r.treatment_code IN (702, 561, 562, 541, 542) AND r.treatment_date BETWEEN dk.diagnosis_date AND DATE_ADD(dk.diagnosis_date, INTERVAL 30 DAY) WHERE dk.kind <> 3 GROUP BY 1, 2, 3),
base AS (
  SELECT farm_no, COUNT(*) AS trims, COUNTIF(kind = 'מניעתי') AS prev_n, 0 AS gap_n, 0 AS ret_n, 0 AS win_n, 0 AS dim_n, 0 AS fresh_n, 0 AS mid_n, 0 AS dry_n, 0 AS dx_n, 0 AS inf_n, 0 AS unc_n, 0 AS tr_n, 0 AS tr_g FROM kk GROUP BY 1
  UNION ALL SELECT farm_no, 0, 0, COUNT(*), COUNTIF(d <= 30), COUNTIF(d BETWEEN 151 AND 210), 0, 0, 0, 0, 0, 0, 0, 0, 0 FROM gaps GROUP BY 1
  UNION ALL SELECT farm_no, 0, 0, 0, 0, 0, COUNT(*), COUNTIF(dim <= 30), COUNTIF(dim BETWEEN 71 AND 150), COUNTIF(dim >= 231), 0, 0, 0, 0, 0 FROM tdim GROUP BY 1
  UNION ALL SELECT farm_no, 0, 0, 0, 0, 0, 0, 0, 0, 0, COUNT(*), COUNTIF(kind = 1), COUNTIF(kind = 4), 0, 0 FROM dk GROUP BY 1
  UNION ALL SELECT farm_no, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, COUNT(*), SUM(treated) FROM trt GROUP BY 1
),
agg AS (SELECT IF(k = 0, farm_no, 0) AS fn, SUM(trims) AS trims, SUM(prev_n) AS prev_n, SUM(gap_n) AS gap_n, SUM(ret_n) AS ret_n, SUM(win_n) AS win_n, SUM(dim_n) AS dim_n, SUM(fresh_n) AS fresh_n, SUM(mid_n) AS mid_n, SUM(dry_n) AS dry_n, SUM(dx_n) AS dx_n, SUM(inf_n) AS inf_n, SUM(unc_n) AS unc_n, SUM(tr_n) AS tr_n, SUM(tr_g) AS tr_g FROM base, UNNEST([0, 1]) AS k GROUP BY 1)
SELECT a.fn AS farm_no, a.trims AS trims, a.gap_n AS gaps,
  ROUND(100 * a.prev_n / NULLIF(a.trims, 0), 1) AS prev_pct,
  ROUND(100 * a.ret_n / NULLIF(a.gap_n, 0), 1) AS ret_pct,
  ROUND(100 * a.win_n / NULLIF(a.gap_n, 0), 1) AS win_pct,
  ROUND(100 * a.fresh_n / NULLIF(a.dim_n, 0), 1) AS fresh_pct,
  ROUND(100 * a.mid_n / NULLIF(a.dim_n, 0), 1) AS mid_pct,
  ROUND(100 * a.dry_n / NULLIF(a.dim_n, 0), 1) AS dry_pct,
  a.dx_n AS lame_dx,
  ROUND(100 * a.inf_n / NULLIF(a.dx_n, 0), 1) AS inf_pct,
  ROUND(100 * a.unc_n / NULLIF(a.dx_n, 0), 1) AS unclass_pct,
  a.tr_n AS hoof_n,
  ROUND(100 * a.tr_g / NULLIF(a.tr_n, 0), 1) AS treated_pct,
  IF(a.fn = 0, NULL, (SELECT rounds FROM rdz WHERE rdz.farm_no = a.fn)) AS rounds_year
FROM agg a ORDER BY 1
