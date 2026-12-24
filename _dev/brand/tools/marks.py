"""Draws every logo option as SVG outlines from the open fonts in ../fonts.
Needs: pip install fonttools uharfbuzz skia-pathops brotli.   Run: python tools/marks.py
Writes ../svg/*.svg and ../fonts/*.woff2. Colours are CSS variables with fallbacks, so one file does every version."""
import os, uharfbuzz as hb, pathops
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); F=R+'/fonts/'; O=R+'/svg/'
TMP=os.environ.get('TMPDIR','/tmp')
def font(name,**ax):
    if not ax: return F+name+'.ttf'
    p=f'{TMP}/{name}-{"-".join(map(str,ax.values()))}.ttf'
    instantiateVariableFont(TTFont(F+name+'.ttf'),ax).save(p); return p
def shape(path,text,size=1000,x=0,y=0,track=0):
    """-> list of (pathops.Path) contours-per-glyph in SVG space (y down), and advance"""
    face=hb.Face(hb.Blob.from_file_path(path)); f=hb.Font(face); b=hb.Buffer(); b.add_str(text); b.guess_segment_properties(); hb.shape(f,b)
    tt=TTFont(path); gs=tt.getGlyphSet(); order=tt.getGlyphOrder(); s=size/tt['head'].unitsPerEm; out=[]
    for i,p in zip(b.glyph_infos,b.glyph_positions):
        P=pathops.Path(); gs[order[i.codepoint]].draw(TransformPen(P.getPen(glyphSet=gs),(s,0,0,-s,x+p.x_offset*s,y-p.y_offset*s))); P.simplify(); out.append(P)
        x+=p.x_advance*s+(track if p.x_advance else 0)
    return out,x-track
def contours(P):
    r=[]
    for c in P.contours:
        q=pathops.Path(); c.draw(q.getPen()); r.append(q)
    return r
def union(ps):
    q=pathops.Path(); pathops.union([c for p in ps for c in p.contours],q.getPen()); return q
def move(P,dx,dy,s=1):
    q=pathops.Path(); P.draw(TransformPen(q.getPen(),(s,0,0,s,dx,dy))); return q
def d(P):
    p=SVGPathPen(None,ntos=lambda v:f'{v:.1f}'.rstrip('0').rstrip('.')); P.draw(p); return p.getCommands()
def box(ps):
    bs=[p.bounds for p in ps if p.bounds]; return min(b[0] for b in bs),min(b[1] for b in bs),max(b[2] for b in bs),max(b[3] for b in bs)
def save(name,layers,pad=0,frame=None):
    x0,y0,x1,y1=frame or box([p for p,_ in layers]); x0-=pad;y0-=pad;x1+=pad;y1+=pad
    body=''.join(f'<path fill="{c}" d="{d(p)}"/>' for p,c in layers)
    open(O+name+'.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.0f} {y0:.0f} {x1-x0:.0f} {y1-y0:.0f}" role="img" aria-label="Zaika Cafe">{body}</svg>\n')
A='var(--a,#111)'; C='var(--b,#111)'; W='var(--c,#fff)'
def fit(ps,x0,x1,top=None,bottom=None):
    b=box(ps); s=(x1-x0)/(b[2]-b[0]); return [move(p,x0-b[0]*s,(top-b[1]*s) if top is not None else bottom-b[3]*s,s) for p in ps]
def height(ps,h,left=None,right=None,top=0):
    b=box(ps); s=h/(b[3]-b[1]); dx=left-b[0]*s if left is not None else right-b[2]*s; return [move(p,dx,top-b[1]*s,s) for p in ps]
def split(ps,low=False,idx=None):
    """separate one dot: highest contour of glyph idx, or the lowest contour of all"""
    rest=[];dot=None
    cs=[(c,i) for i,p in enumerate(ps) for c in contours(p)]
    pick=max(cs,key=lambda t:t[0].bounds[1]) if low else min([t for t in cs if t[1]==idx],key=lambda t:t[0].bounds[1])
    return [c for c,_ in cs if c is not pick[0]],pick[0]
def join(cs):
    q=pathops.Path()
    for c in cs: c.draw(q.getPen())
    return q
HI='ज़ायका'

# 1 The dot -------------------------------------------------------------
cap=font('caprasimo'); bal=font('baloo',wght=800)
w,_=shape(cap,'Zaika',track=-6); rest,dot=split(w,idx=2)
save('1-word',[(join(rest),A),(dot,C)])
b=box(w); h,_=shape(bal,HI); h=height(h,250,right=b[2],top=b[3]+80); hr,hd=split(h,low=True)
c,_=shape(cap,'Cafe'); c=height(c,190,left=b[0]+6,top=b[3]+92)
save('1-lockup',[(join(rest),A),(dot,C),(join(c),A),(join(hr),A),(hd,C)])
z,_=shape(cap,'Z'); zb=box(z); db=dot.bounds; k=1.25
nd=move(dot,(zb[0]+zb[2])/2-(db[0]+db[2])/2*k,zb[3]+60-db[1]*k,k)
save('1-symbol',[(join(z),A),(nd,C)])

# 2 The plate -----------------------------------------------------------
roz=font('rozha')
w,_=shape(roz,'ZAIKA',track=8); b=box(w); save('2-word',[(join(w),A)])
h,_=shape(roz,HI); h=height(h,215,left=b[0]+4,top=b[3]+75)
c,_=shape(roz,'CAFE',track=40); c=height(c,140,right=b[2]-4,top=b[3]+80)
hb_,cb=box(h),box(c); m=(hb_[2]+cb[0])/2; my=b[3]+150; dm=pathops.Path(); p=dm.getPen(); p.moveTo((m-46,my));p.lineTo((m,my-26));p.lineTo((m+46,my));p.lineTo((m,my+26));p.closePath()
save('2-lockup',[(join(w),A),(join(h),A),(dm,C),(join(c),A)])
def oval(cx,cy,rx,ry):
    q=pathops.Path();p=q.getPen();k=.5523
    p.moveTo((cx+rx,cy));p.curveTo((cx+rx,cy+k*ry),(cx+k*rx,cy+ry),(cx,cy+ry));p.curveTo((cx-k*rx,cy+ry),(cx-rx,cy+k*ry),(cx-rx,cy));p.curveTo((cx-rx,cy-k*ry),(cx-k*rx,cy-ry),(cx,cy-ry));p.curveTo((cx+k*rx,cy-ry),(cx+rx,cy-k*ry),(cx+rx,cy));p.closePath();return q
z,_=shape(roz,'Z'); z=height(z,520,left=0,top=-260); zb=box(z); z=[move(q,-(zb[0]+zb[2])/2,0) for q in z]
save('2-symbol',[(oval(0,0,600,440),A),(oval(0,0,560,400),W),(oval(0,0,535,375),A),(join(z),W)],pad=6)

# 3 The painted sign ----------------------------------------------------
shr=font('shrikhand'); yat=font('yatra')
def shade(P,n=46,step=2):
    return union([move(P,-i,i) for i in range(0,n+1,step)])
w,_=shape(shr,'Zaika'); W3=join(w); sh=shade(W3); save('3-word',[(sh,C),(W3,A)])
b=box(w); h,_=shape(yat,HI); h=height(h,220,right=b[2]-10,top=b[3]+110)
c,_=shape(shr,'Cafe'); c=height(c,205,left=b[0]+10,top=b[3]+112)
save('3-lockup',[(sh,C),(W3,A),(join(c),A),(join(h),A)])
z,_=shape(shr,'Z'); Z=join(z); save('3-symbol',[(shade(Z,70),C),(Z,A)])

# 4 One line ------------------------------------------------------------
an=font('anekD',wdth=125,wght=800); an1=font('anekD',wdth=100,wght=800)
w,_=shape(an,'ZAIKA',track=4); b=box(w); save('4-word',[(join(w),A)])
h,_=shape(an1,HI); h=height(h,250,right=b[2],top=b[3]+70)
c,_=shape(an1,'CAFE',track=6); c=height(c,185,left=b[0],top=b[3]+70)
save('4-lockup',[(join(w),A),(join(c),A),(join(h),A)])
z,_=shape(an1,'Z'); j,_=shape(an1,'ज़'); zb,jb=box(z),box(j)
# the Z's top bar runs straight on into the headline of the Hindi letter; 45 units of air at the foot
j=[move(q,zb[2]+45-jb[0],zb[1]-jb[1]) for q in j]; bar=pathops.Path(); p=bar.getPen()
p.moveTo((zb[0]+200,zb[1]));p.lineTo((zb[2]+145,zb[1]));p.lineTo((zb[2]+145,zb[1]+122));p.lineTo((zb[0]+200,zb[1]+122));p.closePath()
save('4-symbol',[(union(z+j+[bar]),A)])

# web fonts
from fontTools import subset
for n in ('caprasimo','rozha','shrikhand','anekD','baloo','yatra'):
    o=subset.Options(); o.flavor='woff2'; o.layout_features=['*']; o.notdef_outline=True
    f=subset.load_font(F+n+'.ttf',o); s=subset.Subsetter(o); s.populate(unicodes=[*range(0x20,0x7f),*range(0x900,0x980),0x20b9,0x2019,0x2013,0xb7,0xe9,0x200c,0x200d]); s.subset(f); subset.save_font(f,F+n+'.woff2',o)
