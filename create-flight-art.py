"""Generate the two original illustrations for the static site. No external assets or fonts."""
from math import sin, cos, pi, hypot
from pathlib import Path
HERE = Path(__file__).resolve().parent
P = [(-58,288),(38,291),(148,263),(225,195),(284,99),(255,65),(205,86),(183,150),(218,204),(294,225),(372,183),(440,83),(428,51),(397,46),(347,66),(317,131),(349,172),(410,182),(503,139),(572,79),(653,54),(735,60)]
def point(t):
    i = min(int(t),len(P)-2)
    f=t-i
    a,b,c,d=(P[max(0,min(len(P)-1,j))] for j in (i-1,i,i+1,i+2))
    return tuple(.5*((2*b[k])+(-a[k]+c[k])*f+(2*a[k]-5*b[k]+4*c[k]-d[k])*f*f+(-a[k]+3*b[k]-3*c[k]+d[k])*f**3) for k in (0,1))
def row(t):
    x,y=point(t); x1,y1=point(min(len(P)-1,t+.002));x0,y0=point(max(t-.002,0)); dx,dy=x1-x0,y1-y0;l=hypot(dx,dy) or 1
    phase=t*.62-.72; amplitude=26+6*cos(t*.39)
    # A twisting strip with visible thickness and an oblique light.
    wx=amplitude*(-dy/l*cos(phase)+.83*sin(phase));wy=amplitude*(dx/l*cos(phase)-.48*sin(phase))
    return (x,y,wx,wy,phase)
def p2(x,y):return f'{x:.1f},{y:.1f}'
def at(r,w,z=0):x,y,wx,wy,ph=r;return p2(x+wx*w,y+wy*w+z)
def mix(a,b,k):return '#'+''.join(f'{int(x+(y-x)*k):02x}' for x,y in zip(a,b))
def net(lines):
    for j in range(24): 
        x=(j-9)*62
        lines.append(f'<path d="M{x} 380l220 -96"/>')
    for y in [282,292,303,318,337,361,394]: lines.append(f'<path d="M0 {y}H680"/>')
def art():
    lines=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 680 380" fill="none"><defs><pattern id="d" width="9" height="9" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r=".65" fill="#a1abb0"/></pattern><linearGradient id="sky" x2=".8" y2="1" gradientUnits="objectBoundingBox"><stop stop-color="#edeede"/><stop offset="1" stop-color="#c5d3cf"/></linearGradient></defs><path fill="url(#sky)" d="M0 0h680v380H0z"/><path fill="url(#d)" d="M0 0h680v380H0z" opacity=".62"/><g stroke="#a1b2ad" stroke-width=".6">']
    net(lines)
    lines+=['</g><g stroke="#879c91" opacity=".65" stroke-width=".7"><circle cx="319" cy="166" r="132" stroke-dasharray="2 5"/><path d="M66 244H586 M298 24v263" stroke-dasharray="1 8"/></g>']
    for x,y in [(80,41),(610,41),(80,308),(610,308)]:
        lines += [f'<path d="M{x-5} {y}h10m-5 -5v10" stroke="#637c73" stroke-width="1"/>']
    rows=[row((len(P)-1)*i/270) for i in range(271)]
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        k=(1+sin((a[4]+b[4])/2+.4))*.5
        hi=mix((116,44,26),(255,187,92),k**.76); lo=mix((77,36,30),(217,77,31),k)
        # Two broad material faces and a bronze edge. The small overlap removes anti-aliased pinholes.
        for w,v,color,z in [(-1,.08,hi,0),(.08,1,lo,0),(1,1,lo,3.3)]:
            pts=' '.join([at(a,w),at(b,w),at(b,v,z),at(a,v,z)])
            lines.append(f'<polygon points="{pts}" fill="{color}" stroke="{color}" stroke-width=".72"/>')
        if i%3==0:lines.append(f'<path d="M{at(a,-.96)} L{at(a,.98)}" stroke="#36281b" stroke-width=".67" opacity=".61"/>')
        lines.append(f'<path d="M{at(a,-1)} L{at(b,-1)}" stroke="#fff0be" stroke-width="1.1" opacity=".85"/>')
    lines+=['</svg>']
    (HERE/'flight-ribbon.svg').write_text('\n'.join(lines)+'\n')
art()
