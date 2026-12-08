# Python 3 | Silver language emblems | Standard library
from html import escape
from pathlib import Path
import re

art=Path(__file__).resolve().parents[1]/'art'
previous=(art/'toolbox.svg').read_text()
icons=[]
for graphic,label in re.findall(r'(<svg xmlns="http://www.w3.org/2000/svg"[^>]*?viewBox="[^"]+" x="33" y="8" width="33" height="33">.*?)</svg>(.*?)</g>',previous,re.S):
    name=re.search(r'<text[^>]*>([^<]+)',label).group(1)
    graphic=graphic.replace('x="33" y="8" width="33" height="33"', 'x="31" y="21" width="38" height="38"',1)
    icons.append((name,graphic+'</svg>'))
assert len(icons)==19, len(icons)
defs='''<defs>
  <linearGradient id="edge" x1="0" y1="0" x2="1" y2="1" gradientUnits="objectBoundingBox">
    <stop stop-color="#777b82"/><stop offset=".26" stop-color="#fafbfc"/><stop offset=".49" stop-color="#969aa2"/><stop offset=".67" stop-color="#394048"/><stop offset=".84" stop-color="#e6e9ed"/><stop offset="1" stop-color="#7c8088"/>
  </linearGradient>
  <linearGradient id="face" x1="0" y1="0" x2=".7" y2="1" gradientUnits="objectBoundingBox">
    <stop stop-color="#4f565f"/><stop offset=".4" stop-color="#272d35"/><stop offset=".44" stop-color="#1a1e24"/><stop offset="1" stop-color="#12151a"/>
  </linearGradient>
  <filter id="nickel" color-interpolation-filters="sRGB">
    <feColorMatrix type="saturate" values=".17"/>
    <feComponentTransfer>
      <feFuncR type="linear" slope=".69" intercept=".30"/>
      <feFuncG type="linear" slope=".70" intercept=".31"/>
      <feFuncB type="linear" slope=".71" intercept=".32"/>
    </feComponentTransfer>
  </filter>
  <style>.caption{fill:#5b6069}@media(prefers-color-scheme:dark){.caption{fill:#c6cbd4}}</style>
</defs>'''
def save(entries,cols,filename):
    rows=(len(entries)+cols-1)//cols
    w=cols*100; h=rows*107
    title=', '.join(name for name,_ in entries)
    body=[]
    for i,(name,graphic) in enumerate(entries):
        row,col=divmod(i,cols)
        last=len(entries)-row*cols
        x=col*100+max(cols-last,0)*50; y=row*107
        size=13 if len(name)>8 else 16
        body.append(f'''<g transform="translate({x} {y})">
  <path d="M29 8H71L83 20V59L71 71H29L17 59V20Z" fill="url(#face)" stroke="#31363d" stroke-width="4" stroke-linejoin="round"/>
  <path d="M29 8H71L83 20V59L71 71H29L17 59V20Z" fill="none" stroke="url(#edge)" stroke-width="2.6" stroke-linejoin="round"/>
  <path d="M31 12H69L79 22V57L69 67H31L21 57V22Z" fill="none" stroke="#78808b" stroke-opacity=".55"/>
  <path d="M27 14l4-4h10" fill="none" stroke="#fff" stroke-opacity=".85" stroke-width="1.4"/>
  <g filter="url(#nickel)">{graphic}</g>
  <text class="caption" x="50" y="95" text-anchor="middle" font-family="Arial,Helvetica,sans-serif" font-weight="600" font-size="{size}">{escape(name)}</text>
</g>''')
    (art/filename).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n<title>{escape(title)}</title>\n'+defs+'\n'+'\n'.join(body)+'\n</svg>\n')
save(icons[:7],7,'silver-languages.svg')
save(icons[:7],4,'silver-languages-mobile.svg')
save(icons[7:],4,'silver-languages-extra.svg')
