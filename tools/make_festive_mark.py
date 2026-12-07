"""Builds the Christmas logos (public/img/mark-festive.png and -dark.png): the dart flight wears a
Santa hat. Run: python tools/make_festive_mark.py"""
import base64, os
from playwright.sync_api import sync_playwright
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
mark = base64.b64encode(open(os.path.join(ROOT, 'public/img/mark.png'), 'rb').read()).decode()
DARK_FILTER = 'brightness(0) invert(.85) sepia(.3) hue-rotate(140deg)'   # same as the site's dark-mode logo
S = 4
CHROME = '/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None

def svg(col, filt):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{195*S}" height="{320*S}" viewBox="0 0 195 320">
<defs>
 <linearGradient id="red" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#E8373A"/><stop offset="1" stop-color="#A9161C"/></linearGradient>
 <radialGradient id="fur" cx="40%" cy="35%" r="75%"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#E4ECEE"/></radialGradient>
</defs>
<image href="data:image/png;base64,{mark}" width="195" height="320" style="filter:{filt}"/>
<g transform="rotate(-9 97 56)">
 <!-- cone: sits on the flight, flops over to the right -->
 <path d="M44,58 C52,30 74,6 108,4 C138,3 160,18 170,36 C158,30 146,27 136,30 C142,40 148,50 152,58 Z" fill="url(#red)"/>
 <path d="M108,4 C126,4 140,12 146,22" fill="none" stroke="#FF6B6B" stroke-width="2.4" stroke-linecap="round" opacity=".55"/>
 <!-- white fur brim -->
 <rect x="34" y="50" width="126" height="22" rx="11" fill="url(#fur)" stroke="{col}" stroke-width="1.6"/>
 <!-- pompom -->
 <circle cx="172" cy="40" r="12" fill="url(#fur)" stroke="{col}" stroke-width="1.6"/>
</g>
</svg>'''

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME) if CHROME else p.chromium.launch()
    pg = b.new_page(viewport={'width': 195 * S, 'height': 320 * S})
    for name, col, filt in [('mark-festive.png', '#1E4B57', 'none'), ('mark-festive-dark.png', '#D4EBEF', DARK_FILTER)]:
        pg.set_content(f'<html><body style="margin:0;background:transparent">{svg(col, filt)}</body></html>'); pg.wait_for_timeout(300)
        tmp = os.path.join(ROOT, '.dev', name); os.makedirs(os.path.dirname(tmp), exist_ok=True)
        pg.screenshot(path=tmp, omit_background=True)
        Image.open(tmp).convert('RGBA').resize((390, 640), Image.LANCZOS).save(os.path.join(ROOT, 'public/img', name), optimize=True)
    b.close()
print('ok')
