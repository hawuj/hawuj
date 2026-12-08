# Python 3 + Pillow: build the Profile README's 12 exploration badges.
import json, math
from pathlib import Path
from html import escape
from PIL import Image, ImageDraw, ImageFont

LANGUAGES = json.loads('[["javascript","JavaScript","JS","#f1d779","web"],["typescript","TypeScript","TS","#91c5ff","web"],["bash","Bash",">_","#ace7b7","web"],["sql","SQL","DB","#ffc18f","web"],["java","Java","JV","#ffb58f","app"],["kotlin","Kotlin","KT","#d6b2ff","app"],["swift","Swift","SW","#ffb0a1","app"],["dart","Dart","DT","#8cd7ff","app"],["rust","Rust","RS","#f3b192","systems"],["zig","Zig","ZG","#f0c87c","systems"],["lua","Lua","LU","#a6b9ff","systems"],["ruby","Ruby","RB","#ff9fbb","systems"]]')
BG, LINE, TEXT = '#14241e','#3e584a','#f5f0dd'
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
LABEL = ImageFont.truetype(FONT, 19)
GLYPH = ImageFont.truetype(FONT, 16)
ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / 'badges'

def make_badge(i, key, label, symbol, accent, group):
    width = 66 + 12 * len(label)
    frames = []
    for k in range(11):
        shift = round(4 * math.sin(k*math.tau/10))
        im = Image.new('RGB', (width, 50), BG)
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((0,0,width-1,49), 7, outline=LINE, width=2)
        slot = (11,11+shift,42,38+shift)
        if group == 'web':
            d.rounded_rectangle(slot, 4, outline=accent, width=2)
        elif group == 'app':
            d.ellipse(slot, outline=accent, width=2)
        else:
            d.polygon([(26,9+shift),(43,24+shift),(26,40+shift),(9,24+shift)], outline=accent, width=2)
        d.text((26,24+shift), symbol, font=GLYPH, fill=accent, anchor='mm')
        d.line((52,9,52,40), fill=LINE, width=2)
        d.text((60,25), label, font=LABEL, fill=TEXT, anchor='lm')
        frames.append(im)
    path = DEST / f'{key}.gif'
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=[100]*10+[200], optimize=True)
    with Image.open(path) as loaded:
        assert loaded.n_frames >= 7 and 'loop' not in loaded.info
    border = {'web':f'<rect x="11" y="11" width="31" height="27" rx="4"/>','app':'<ellipse cx="26" cy="24" rx="15" ry="13"/>','systems':'<path d="M26 9l17 15-17 16L9 24Z"/>'}[group]
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="50" viewBox="0 0 {width} 50"><rect width="{width}" height="50" rx="7" fill="{BG}"/><rect x="1" y="1" width="{width-2}" height="48" rx="6" fill="none" stroke="{LINE}" stroke-width="2"/><g fill="none" stroke="{accent}" stroke-width="2">{border}</g><path d="M52 9v31" stroke="{LINE}" stroke-width="2"/><text x="26" y="30" fill="{accent}" text-anchor="middle" font-family="monospace" font-weight="bold" font-size="16">{escape(symbol)}</text><text x="60" y="31" fill="{TEXT}" font-family="monospace" font-weight="bold" font-size="19">{escape(label)}</text></svg>\n'
    (DEST / f'{key}.svg').write_text(svg)
if __name__ == '__main__':
    DEST.mkdir(exist_ok=True)
    for i, row in enumerate(LANGUAGES): make_badge(i, *row)
