# משקפת

אפליקציית ההדרכה של החקלאית לביקורי רפת: טלף, יונקיה, בריאות העטין ואחרי המלטה.

- המקור נמצא ב-`src/mishkefet.html`. את השורש בונים מהמקור עם `python3 tools/build.py`.
- האפליקציה מוגשת ב-GitHub Pages מתוך `main`, בכתובת https://shayltd.github.io/mishkefet/
- נתוני המשקים נשמרים רק במכשיר (IndexedDB), עם גיבוי לקובץ. אין שרת, ואין נתונים במאגר.
- בדיקות: `tests/check.py`, `tests/lint.py`, `tests/pwa.js`. פירוט ב-`CLAUDE.md`.
