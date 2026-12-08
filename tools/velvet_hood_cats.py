# Python 3 | Chrome Hearts hoodie mascots for GitHub cover | Pillow and librsvg
from pathlib import Path
from tempfile import TemporaryDirectory
import math

from PIL import Image, ImageOps
from animate_engraving import raster

DEFS = """
<defs>
 <linearGradient id="cloth" x1="0" y1="0" x2="1" y2="1">
  <stop stop-color="#626160"/><stop offset=".27" stop-color="#323133"/>
  <stop offset=".6" stop-color="#201f22"/><stop offset="1" stop-color="#111013"/>
 </linearGradient>
 <linearGradient id="hood" x1="0" y1="0" x2=".8" y2="1">
  <stop stop-color="#777475"/><stop offset=".23" stop-color="#454247"/>
  <stop offset=".58" stop-color="#222125"/><stop offset="1" stop-color="#141316"/>
 </linearGradient>
 <radialGradient id="fur" cx=".38" cy=".36" r=".67">
  <stop stop-color="#494649"/><stop offset=".72" stop-color="#29262a"/><stop offset="1" stop-color="#18161b"/>
 </radialGradient>
 <linearGradient id="silver" x1="0" y1="0" x2="1" y2="1">
  <stop stop-color="#fff6e3"/><stop offset=".34" stop-color="#ddd2c0"/>
  <stop offset=".54" stop-color="#999084"/><stop offset=".79" stop-color="#eee7da"/><stop offset="1" stop-color="#887e72"/>
 </linearGradient>
</defs>
"""
CROSS = "M0-10 Q3-9 3-6L2-3 5-4Q8-4 9 0 8 4 5 4L2 3 3 6Q3 9 0 10-3 9-3 6L-2 3-5 4Q-8 4-9 0-8-4-5-4L-2-3-3-6Q-3-9 0-10Z"

def star(x, y, radius, power):
    if power < .03:
        return ""
    return f'<path d="M0-1 .18-.17 .78 0 .18.17 0 1-.18.17-.78 0-.18-.17Z" transform="translate({x} {y}) scale({radius})" fill="#fff4dd" opacity="{power:.3f}"/>'

def shoe(x, y, angle):
    return f"""<g transform="translate({x:.2f} {y:.2f}) rotate({angle:.2f})">
      <path d="M-8-8Q-7-12 0-11 7-10 6-4Q12-2 13 3T4 7H-8Q-12 6-11 1Z" fill="url(#cloth)" stroke="#a09991" stroke-width="1.35"/>
      <path d="M-10 4Q0 6 12 4M-3-5 4-5M-4-2 5-2" fill="none" stroke="#c0b5a7" stroke-linecap="round" stroke-width="1.1"/>
    </g>"""

def sleeve(x, angle, flip=False):
    return f"""<g transform="translate({x} 72) rotate({angle:.2f}) scale({-1 if flip else 1} 1)">
      <path d="M-3-4Q-12-5-16 4-22 14-18 25-16 32-8 30L1 24Q-4 16 3 8Z" fill="url(#cloth)" stroke="#a19890" stroke-width="1.6"/>
      <path d="M-14 7Q-17 13-16 18M-16 23l9-4M-15 26l9-4" fill="none" stroke="#807873" stroke-width="1.2" stroke-linecap="round"/>
      <path d="M-15 28Q-16 33-10 35-5 36-2 31L-1 26Q-7 24-15 28Z" fill="url(#fur)" stroke="#a6988e" stroke-width="1.25"/>
      <path d="{CROSS}" fill="url(#silver)" transform="translate(-12 12) scale(.30)"/>
    </g>"""

def frame_svg(t, right):
    # Opposite footwork on one clock. Periodic expressions join without a reset jump.
    beat = math.tau * t
    lead = 1 if right else -1
    rock = math.sin(beat + lead * .25)
    two_step = math.cos(2 * beat + lead * .27)
    rise = 3.4 * (1 - two_step)
    shuffle = 5.7 * rock
    paw = 47 * math.sin(beat - .8 + lead * .3)
    tail = 14 * math.sin(beat - .96)
    foot = 4.0 * math.sin(beat + .4)
    lookout = math.sin(beat + .9)
    blink = math.exp(-((math.cos(beat - 4.1) - 1) / .023) ** 2)
    sparkle = max(0, math.cos(2 * beat - .7)) ** 7
    face = ""
    for cx in (69, 90):
        face += f'<ellipse cx="{cx+1.5*lookout:.2f}" cy="48" rx="4.0" ry="{max(.65, 4.5*(1-blink)):.2f}" fill="#f3ebdb"/>'
        if blink < .32:
            face += f'<ellipse cx="{cx+1.5*lookout+1.05:.2f}" cy="48.1" rx="1.15" ry="2.32" fill="#655951"/>'
    if right:
        front = f"""<path d="M60 80Q79 64 100 80M60 81Q64 95 80 96 95 95 100 81" fill="none" stroke="#b3a79c" stroke-width="2.1" stroke-dasharray="1.5 2"/>
          <path d="{CROSS}" fill="url(#silver)" transform="translate(80 83) scale(.96)"/>
          <path d="M80 75v16m-7-8h14" fill="none" stroke="#76695f" stroke-width=".8"/>"""
    else:
        front = f"""<path d="M78 75Q82 89 80 104M65 83l6 12m23-13-5 13" fill="none" stroke="#807973" stroke-width="1.2"/>
          <path d="M78 76Q84 80 78 86Q72 81 78 76Z" fill="none" stroke="#beb1a3" stroke-width="1.2"/>
          <path d="{CROSS}" fill="url(#silver)" transform="translate(93 82) scale(.64)"/>"""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 132">
    {DEFS}
    <ellipse cx="{80+shuffle*.7:.2f}" cy="119" rx="{34-rise*.8:.2f}" ry="3.7" fill="#040405" opacity="{.66-rise*.031:.2f}"/>
    <g transform="translate({shuffle:.2f} {-rise:.2f}) rotate({4.8*rock:.2f} 80 103)">
      <g transform="rotate({tail:.2f} 105 99)">
        <path d="M102 96Q119 108 128 98 132 93 127 85" fill="none" stroke="#a2988d" stroke-width="7.5" stroke-linecap="round"/>
        <path d="M102 96Q119 108 128 98 132 93 127 85" fill="none" stroke="url(#fur)" stroke-width="5.1" stroke-linecap="round"/>
      </g>
      {shoe(64-foot,109-max(0,foot),2-foot*2)}
      {shoe(93+foot,109+min(0,foot),-4+foot*2)}
      {sleeve(58,paw-7)}
      {sleeve(102,paw+12,True)}
      <path d="M60 66Q78 61 100 67L106 81 105 101Q94 109 80 108 61 109 55 102L54 84Z" fill="url(#cloth)" stroke="#afaaa1" stroke-width="1.65" stroke-linejoin="round"/>
      <path d="M58 98Q78 103 103 97M58 102Q81 106 103 101M65 73 61 85m38-12 3 16" fill="none" stroke="#7c746e" stroke-width="1.15" stroke-linecap="round"/>
      {front}
      <g transform="rotate({-5.2*rock:.2f} 80 62)">
        <path d="M51 34Q50 20 49 13 57 13 68 23 78 20 91 23 102 12 111 13L110 35Q120 57 108 66 97 76 80 74 62 76 52 66 40 58 51 34Z" fill="url(#hood)" stroke="#b5aaa0" stroke-width="1.75" stroke-linejoin="round"/>
        <path d="M55 31l-2-12q7 2 11 8m31 0q6-6 12-8l-2 12" fill="#52474c" stroke="#a28f89" stroke-width="1.1" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M59 34Q67 28 80 30 94 28 101 34L108 47Q111 61 99 66 92 69 80 68 66 70 58 65 49 61 52 47Z" fill="url(#fur)" stroke="#928780" stroke-width="1.55"/>
        <path d="M60 36Q78 28 100 36M53 58Q62 73 79 73m29-15Q98 73 81 73" fill="none" stroke="#6b6463" stroke-width="1.3" stroke-linecap="round"/>
        {face}
        <path d="M77 54Q80 53 83 54L80 57Z" fill="#a4978b"/>
        <path d="M76 58q2 3 4 0 2 3 4 0m-21-3-7-2m7 5-7 .5m41-3.5 7-2m-7 5 7 .5" fill="none" stroke="#a1948a" stroke-width="1.05" stroke-linecap="round"/>
        <path d="M105 38q8-1 5 6t-5-1" fill="none" stroke="url(#silver)" stroke-width="1.9"/>
      </g>
    </g>
    {star(123 if not right else 40,33,5.4,sparkle*.74)}
    {star(35 if not right else 131,66,3.8,(max(0, -math.cos(2*beat-.7))**8)*.63)}
    </svg>"""

def hood_pair(t, width):
    # Mirror the second character so both face inward toward the portfolio link.
    with TemporaryDirectory() as tmp:
        asset = Path(tmp) / "cat.svg"
        layers = []
        for right in (False, True):
            asset.write_text(frame_svg(t, right), encoding="utf-8")
            tile, _, _ = raster(asset, 2 * width)
            tile = tile.resize((width, round(width * 132 / 160)), Image.Resampling.LANCZOS)
            layers.append(ImageOps.mirror(tile) if right else tile)
        return layers
