"""Generate the masthead and line icons with Python's standard library."""
from math import sin, cos, exp, pi
from pathlib import Path
import random

OUT = Path(__file__).resolve().parents[1]/'assets'
rng = random.Random(15)
topics = ['Data Science','Artificial Intelligence','Machine Learning','Deep Learning',
          'Generative AI','Computer Vision','Cloud Computing','AI Engineering']
svg = ['''<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="400" viewBox="0 0 1100 400">
<title>Arham Hassan • Areas of interest</title>
<defs>
<radialGradient id="sky" cy=".86" r=".82"><stop stop-color="#06432d"/><stop offset=".56" stop-color="#091712"/><stop offset="1" stop-color="#060807"/></radialGradient>
<radialGradient id="halo"><stop stop-color="#adffda"/><stop offset=".16" stop-color="#26ff9c" stop-opacity=".7"/><stop offset="1" stop-color="#00dc82" stop-opacity="0"/></radialGradient>
<linearGradient id="metal" x2="0" y2="1"><stop stop-color="white"/><stop offset=".5" stop-color="#f2f7f4"/><stop offset="1" stop-color="#9baea6"/></linearGradient>
<clipPath id="frame"><rect width="1100" height="400" rx="22"/></clipPath>
</defs><g clip-path="url(#frame)"><rect width="1100" height="400" fill="url(#sky)"/>''']
put=svg.append
for i in range(155):
    put(f'<circle cx="{rng.randrange(1100)}" cy="{rng.randrange(390)}" r=".8" fill="#a1ffcf" opacity="{rng.random()*.42:.2f}"/>')

def point(x,z,t):
    # Perspective projection of a travelling wave with two localized peaks.
    a=x/550
    y=80+38*sin(4*a+z*4+t)+23*cos(7*a-z*4-t)
    y*=exp(-((abs(a)-.83)*3.7)**2)
    return round(550+x*(.91+.19*z)),round(303+117*z-y+13*sin(5*a+5*z+t))

for j in range(36):
    z=j/35
    paths=[]
    for t in [0,pi/2,pi,pi*1.5,0]:
        paths.append('M'+' '.join('%d,%d'%point(x,z,t) for x in range(-640,641,16)))
    d=paths[0]
    put(f'<path d="{d}" fill="none" stroke="#42ffab" opacity="{.15+.52*(1-z)**2:.2f}" stroke-width="1.2"><animate attributeName="d" dur="16s" repeatCount="indefinite" values="{";".join(paths)}"/></path>')
    if j%4==0:
        put(f'<path d="{d}" fill="none" stroke="#ccffe4" stroke-width="3" stroke-linecap="round" stroke-dasharray="1 138"><animate attributeName="d" dur="16s" repeatCount="indefinite" values="{";".join(paths)}"/><animate attributeName="stroke-dashoffset" from="0" to="-139" dur="4s" repeatCount="indefinite"/></path>')
for side in (0,1):
    put(f'<g transform="translate({1100*side} 0) scale({1-2*side} 1)">')
    nodes=[]
    for layer in range(5):
        for i in range(5-layer):
            depth=rng.random()
            nodes.append((int(7+layer*49+rng.uniform(-18,18)),int(42+i*49+layer*52+rng.uniform(-22,22)),depth))
    for x,y,z in nodes:
        put(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;{int(12*z)} {int(20*z)-10};0 0" dur="8s" repeatCount="indefinite"/>')
        for a,b,c in nodes:
            if 0<a-x<82 and abs(y-b)<85 and abs(c-z)<.68:
                d=f'M{x} {y}L{a} {b}'
                put(f'<path d="{d}" stroke="#51ebaa" stroke-opacity=".32"/><circle r="1.5" fill="#88ffcd"><animateMotion path="{d}" begin="-{a%4}s" dur="4s" repeatCount="indefinite"/></circle>')
        put(f'<circle cx="{x}" cy="{y}" r="{int(7+16*z)}" fill="url(#halo)"><animate attributeName="opacity" values=".32;1;.32" begin="-{y%4}s" dur="4s" repeatCount="indefinite"/></circle><circle cx="{x}" cy="{y}" r="{1+z*2:.1f}" fill="#caffea"/></g>')
    put('</g>')
put('''<g font-family="Arial, sans-serif" text-anchor="middle">
<path d="M391 61h45m228 0h45" stroke="#439a75"/>
<text x="550" y="66" font-size="16" fill="#99c5af" letter-spacing="4">LUCKNOW  /  INDIA</text>
<text x="550" y="166" font-size="86" letter-spacing="-3" font-weight="700" fill="url(#metal)">ARHAM HASSAN</text>
<text x="550" y="211" font-size="15" letter-spacing="5" fill="#bfcec6">EXPLORING</text>''')
for i,topic in enumerate(topics):
    begin=i*2-16.3
    put(f'''<text x="550" y="254" font-size="34" fill="#69ffb4" opacity="{int(i==0)}">{topic}
<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.01875;.11;.12875;1" begin="{begin}s" dur="16s" repeatCount="indefinite"/>
<animateTransform attributeName="transform" type="translate" values="0 10;0 0;0 0;0 -10;0 -10" keyTimes="0;.01875;.11;.12875;1" begin="{begin}s" dur="16s" repeatCount="indefinite"/></text>''')
put('</g></g></svg>')
(OUT/'hero.svg').write_text(''.join(svg),encoding='utf8')
import re
(OUT/'still.svg').write_text(re.sub(r'<animate[^>]*/>', '', ''.join(svg)),encoding='utf8')
for name,d in {
 'code':'M7 6l-6 6 6 6m10-12 6 6-6 6M14 3l-4 18',
 'data':'M4 20V9m8 11V3m8 17v-7',
 'model':'M4 5l16 7L4 19V5zm-2-2h4v4H2zM2 17h4v4H2zm16-7h4v4h-4z',
 'vision':'M2 8V3h5m10 0h5v5M2 16v5h5m10 0h5v-5M7 12a5 5 0 1 0 10 0a5 5 0 1 0-10 0',
 'api':'M3 4h18v6H3zM3 14h18v6H3zM7 7h1M7 17h1',
 'cloud':'M7 19a5 5 0 0 1-1-10 7 7 0 0 1 14 2 4 4 0 0 1-1 8z',
 'tools':'M3 5h18v14H3zM6 9l3 3-3 3m6 0h5',
 'study':'M2 9l10-5 10 5-10 5zM6 12v5l6 3 6-3v-5'
}.items():
    (OUT/f'{name}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24"><path d="{d}" fill="none" stroke="#19b77a" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/></svg>')

