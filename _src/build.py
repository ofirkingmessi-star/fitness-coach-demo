# python3 -I build.py  →  index.html (כל המדיה מוטמעת)
import base64, re, pathlib
s = pathlib.Path('src.html').read_text()
b64 = lambda f: base64.b64encode(pathlib.Path('media/' + f).read_bytes()).decode()
MT = {'webp': 'image/webp', 'jpg': 'image/jpeg', 'mp4': 'video/mp4'}
s = re.sub(r'\{\{F:(\w+)\}\}', lambda m: 'data:font/woff2;base64,' + b64(m[1] + '.woff2'), s)
s = re.sub(r'\{\{M:([\w.]+)\}\}', lambda m: f'data:{MT[m[1].rsplit(".",1)[1]]};base64,' + b64(m[1]), s)
s = s.replace('{{NP_WA}}', pathlib.Path('np_wa.txt').read_text().strip())
assert '{{' not in s
pathlib.Path('index.html').write_text(s); print('index.html', round(len(s) / 1024), 'KB')
