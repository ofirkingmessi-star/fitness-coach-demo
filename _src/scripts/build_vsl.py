# python3 -I build_vsl.py  →  vsl.mp4 + poster.jpg
# כל שורה: קליפ, שנייה שממנה מתחילים, משך, כתובית
import subprocess, pathlib, base64
from playwright.sync_api import sync_playwright
R = pathlib.Path('/home/claude/omri/raw'); O = pathlib.Path(__file__).parent; T = O / 'tmp'; T.mkdir(exist_ok=True)
SHOTS = [
 ('5319098', 8,  3.5, '3 שנים התאמנתי<br>5 פעמים בשבוע.'),
 ('5319094', 16, 3.5, 'ובמראה?<br>אותו דבר.'),
 ('5319433', 4,  3.5, 'אכלתי ״נקי״, ספרתי חלבון,<br>ראיתי כל סרטון.'),
 ('5320013', 8,  3.5, 'הבעיה לא הייתה המאמץ.<br><u>הבעיה הייתה התוכנית.</u>'),
 ('5319100', 4,  3.5, 'כשעברתי לתוכנית אחת,<br>עם מעקב כל שבוע,'),
 ('5319095', 12, 3.5, 'הגוף התחיל להשתנות<br>תוך כמה חודשים.'),
 ('5319090', 4,  3.5, 'היום זה מה שאני עושה<br>עם מתאמנים:'),
 ('5319761', 8,  3.5, 'תוכנית אימונים ותזונה<br>לפי המטרה שלך,'),
 ('5320013', 24, 3.5, 'וצ\'ק-אין כל שבוע,<br>עד שרואים את זה במראה.'),
 ('5319094', 24, 4.5, '2 שאלות למטה,<br>ואגיד לך אם זה מתאים לך.'),
]
font = base64.b64encode((pathlib.Path('/home/claude/omri/site/media/kar.woff2')).read_bytes()).decode()
fontl = base64.b64encode((pathlib.Path('/home/claude/omri/site/media/karl.woff2')).read_bytes()).decode()
CSS = f"""@font-face{{font-family:K;src:url(data:font/woff2;base64,{font})}}
@font-face{{font-family:K;src:url(data:font/woff2;base64,{fontl});unicode-range:U+0000-00FF}}
html,body{{margin:0;width:540px;height:960px;background:transparent}}
.g{{position:absolute;inset:auto 0 0 0;height:520px;background:linear-gradient(transparent,rgba(11,9,9,.82) 70%)}}
p{{position:absolute;right:32px;left:32px;bottom:150px;margin:0;direction:rtl;text-align:right;font:700 58px/1.04 K;color:#fff;letter-spacing:-.01em}}
u{{text-decoration:none;background:linear-gradient(#c8321e,#c8321e) no-repeat 0 92%/100% .11em}}"""
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 540, 'height': 960})
    for i, s in enumerate(SHOTS):
        pg.set_content(f'<style>{CSS}</style><div class="g"></div><p>{s[3]}</p>'); pg.wait_for_timeout(150)
        pg.screenshot(path=str(T / f'c{i}.png'), omit_background=True)
    b.close()
parts = []
for i, (cid, ss, d, _) in enumerate(SHOTS):
    out = T / f's{i}.mp4'; n = int(d * 25)
    vf = (f"scale=540:960,zoompan=z='1+0.05*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=540x960:fps=25,"
          f"eq=contrast=1.05:saturation=0.92,colorbalance=rs=.03:bs=-.03[v];"
          f"[1:v]format=rgba,fade=in:st=0.15:d=0.25:alpha=1[c];[v][c]overlay=0:0,format=yuv420p")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-t', str(d), '-i', str(R / f'{cid}.mp4'),
                    '-loop', '1', '-t', str(d), '-i', str(T / f'c{i}.png'), '-filter_complex', '[0:v]' + vf,
                    '-an', '-r', '25', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', str(out)], check=True)
    parts.append(out)
(T / 'list.txt').write_text(''.join(f"file '{x}'\n" for x in parts))
total = sum(s[2] for s in SHOTS)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(T / 'list.txt'), '-i', str(R / 'music.mp3'),
                '-filter_complex', f'[1:a]atrim=0:{total},afade=out:st={total-1.5}:d=1.5,volume=0.85[a]', '-map', '0:v', '-map', '[a]',
                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '27', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', '-shortest', str(O / 'vsl.mp4')], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '4.5', '-i', str(O / 'vsl.mp4'), '-frames:v', '1', '-q:v', '4', str(O / 'poster.jpg')], check=True)
print('vsl.mp4', round((O / 'vsl.mp4').stat().st_size / 1024), 'KB,', total, 'שניות')
