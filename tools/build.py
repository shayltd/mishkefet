"""Build the GitHub Pages app (repo root) from src/mishkefet.html.
Run from the repo root:  python3 tools/build.py
"""
import json, os, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = lambda *p: os.path.join(ROOT, *p)
s = open(T('src', 'mishkefet.html')).read()
ver = datetime.datetime.now().strftime('%Y%m%d-%H%M')
head = '''<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<link rel="icon" type="image/png" sizes="192x192" href="icons/icon-192.png">
<meta name="theme-color" content="#f5f2ec">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="משקפת">
<meta name="robots" content="noindex">
<script>''' + open(T('tools', 'shim.js')).read() + '</script>\n'
i = s.index('<title>')
open(T('index.html'), 'w').write(s[:i] + head + s[i:])
open(T('sw.js'), 'w').write(open(T('tools', 'sw.template.js')).read().replace('__VER__', ver))
json.dump({"name": "משקפת", "short_name": "משקפת", "description": "במה מתמקדים עכשיו? החקלאית",
           "lang": "he", "dir": "rtl", "start_url": "./", "scope": "./", "display": "standalone",
           "background_color": "#f5f2ec", "theme_color": "#f5f2ec",
           "icons": [{"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
                     {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png"},
                     {"src": "icons/maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]},
          open(T('manifest.webmanifest'), 'w'), ensure_ascii=False, indent=1)
open(T('.nojekyll'), 'w').write('')
print('built', ver)
