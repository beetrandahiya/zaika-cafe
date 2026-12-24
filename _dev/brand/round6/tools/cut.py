"""python cut.py <step>... : cuts the artworks out of the downloaded scans (o/) into cut/. Run in a folder with o/, cut/ and f/ (fonts)."""
import cv2, numpy as np, sys
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
def rd(n):
    import os; f=f'o/{n}.tif' if os.path.exists(f'o/{n}.tif') else f'o/{n}.jpg'; return np.array(Image.open(f).convert('RGB'))
def save(n,rgb,a): 
    ys,xs=np.where(a>20); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; Image.fromarray(np.dstack([rgb,a])[y0:y1,x0:x1]).save(f'cut/{n}.png'); print(n,(x1-x0,y1-y0))
def grab(img,poly_fg=None,rect=None,sure=[],bg=[],it=5,scale=900):
    h,w=img.shape[:2]; k=scale/max(h,w); s=cv2.resize(img,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); H,W=s.shape[:2]; m=np.full((H,W),cv2.GC_BGD,np.uint8)
    P=lambda p:np.array([[x*W,y*H] for x,y in p],np.int32)
    if poly_fg: cv2.fillPoly(m,[P(poly_fg)],cv2.GC_PR_FGD)
    for p in sure: cv2.fillPoly(m,[P(p)],cv2.GC_FGD)
    for p in bg: cv2.fillPoly(m,[P(p)],cv2.GC_BGD)
    b=np.zeros((1,65));f=np.zeros((1,65)); cv2.grabCut(cv2.cvtColor(s,cv2.COLOR_RGB2BGR),m,None,b,f,it,cv2.GC_INIT_WITH_MASK)
    a=((m==1)|(m==3)).astype(np.uint8)*255; n,l,st,_=cv2.connectedComponentsWithStats(a); a=np.where(np.isin(l,[i for i in range(1,n) if st[i,4]>250]),a,0).astype(np.uint8)
    a=cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC); a=cv2.GaussianBlur(a,(0,0),max(1,1/k*.6)); return np.clip((a.astype(float)-110)*4,0,255).astype(np.uint8)
def ape():
    im=rd('ape'); im=cv2.resize(im,None,fx=2.5,fy=2.5,interpolation=cv2.INTER_CUBIC); im=cv2.GaussianBlur(im,(0,0),2); r,g,b=[im[...,i].astype(int) for i in range(3)]
    dark=((r+g+b)<330)&(r>b-14)&(b<115); d=dark.astype(np.uint8)*255; H,W=d.shape; d[int(.9*H):]=0; d[:int(.2*H)]=0; d[int(.865*H):,:]=0
    n,l,st,_=cv2.connectedComponentsWithStats(d); big=1+np.argmax(st[1:,4]); body=(l==big); 
    for i in range(1,n):
        x,y,w,h,A=st[i]
        if A>300 and x>.1*W and x+w<.9*W and y>.2*H and y+h<.86*H: body|=(l==i)
    body=body.astype(np.uint8)*255; body=(cv2.GaussianBlur(body,(0,0),2.2)>127).astype(np.uint8)*255
    # face: light areas closed in by the body
    f=body.copy(); f=cv2.copyMakeBorder(f,1,1,1,1,cv2.BORDER_CONSTANT); cv2.floodFill(f,None,(0,0),255); hole=(f[1:-1,1:-1]==0).astype(np.uint8)*255
    cl=cv2.morphologyEx(body,cv2.MORPH_CLOSE,np.ones((25,25)))
    a=cv2.GaussianBlur(cv2.max(body,hole),(0,0),1.2); rgb=np.zeros((H,W,3),np.uint8); rgb[:]=(0xF6,0xEE,0xDC); t=cv2.GaussianBlur(body,(0,0),1.2)[...,None]/255; rgb=(rgb*(1-t)+np.array([0x4A,0x1C,0x16])*t).astype(np.uint8); save('ape',rgb,a)
def cats():
    im=rd('cats'); a=grab(im,[(.5,.17),(.57,0.0),(.63,0),(.7,.12),(.8,.3),(.92,.42),(.93,.92),(.7,.97),(.5,.86),(.42,.75),(.33,.56),(.34,.38),(.45,.42),(.53,.38)],sure=[[(.57,.12),(.61,.12),(.72,.3),(.86,.45),(.88,.7),(.8,.6),(.7,.4),(.6,.3)],[(.42,.6),(.5,.5),(.62,.46),(.75,.55),(.79,.7),(.75,.85),(.6,.84),(.55,.72)]]); save('cats',im,a)
def fruit():
    im=rd('fruit'); a=grab(im,[(.1,.35),(.3,.2),(.42,.08),(.62,.2),(.75,.15),(.88,.3),(.93,.42),(.93,.95),(.6,.94),(.45,.93),(.28,.9),(.05,.84),(.05,.6),(.2,.5)],sure=[[(.22,.52),(.5,.45),(.55,.7),(.6,.88),(.48,.85),(.3,.86),(.15,.8),(.15,.7)],[(.28,.38),(.4,.33),(.5,.42),(.4,.5),(.3,.48)],[(.66,.56),(.75,.55),(.74,.75),(.68,.75)],[(.75,.7),(.88,.65),(.88,.78),(.76,.85)]],bg=[[(0,0),(.2,0),(.1,.3),(0,.4)],[(.8,0),(1,0),(1,.3),(.9,.25)],[(0,.93),(.2,.95),(.4,1),(0,1)]]); save('fruit',im,a)
def banana():
    im=rd('jungle'); h,w=im.shape[:2]; c=im[int(.0*h):int(.66*h),int(.2*w):int(.68*w)]; Image.fromarray(c).resize((900,int(900*c.shape[0]/c.shape[1]))).save('cut/_ban.jpg')

def flat(im,k,blur=9,up=1):
    s=cv2.medianBlur(im,blur); q=cv2.resize(s,None,fx=.2,fy=.2,interpolation=cv2.INTER_AREA).reshape(-1,3).astype(np.float32); _,_,c=cv2.kmeans(q,k,None,(3,40,.5),4,cv2.KMEANS_PP_CENTERS); return s,c

def panda():
    im=rd('panda')[380:4640,350:2950]; im=cv2.resize(im,(1600,int(1600*4260/2600)),interpolation=cv2.INTER_AREA); im=cv2.medianBlur(im,9); h,w=im.shape[:2]
    sc=im[int(.012*h):int(.705*h),int(.012*w):int(.955*w)].copy(); y,x=int(.59*h)-int(.012*h),int(.6*w); sc[y:y+int(.03*h),x:x+int(.08*w)]=np.median(sc[y-60:y-20,x:x+100].reshape(-1,3),0)  # signature patch
    cv2.imwrite('cut/panda_scene.png',sc[...,::-1])
    P=np.zeros((h,w),np.uint8); cv2.fillPoly(P,[np.array([[x*w,y*h] for x,y in ((.13,.5),(.2,.29),(.3,.27),(.42,.235),(.52,.232),(.56,.205),(.64,.205),(.72,.3),(.78,.41),(.77,.5),(.62,.54),(.56,.57),(.56,.75),(.52,.785),(.25,.77),(.16,.66))],np.int32)],255)
    f=im.astype(int); wh=(f.sum(2)>560)&(f[...,2]>175); bk=(f.sum(2)<165)&(f[...,2]-f[...,0]<42); m=((wh|bk)&(P>0)).astype(np.uint8)*255; m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9))); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9))); n,l,st,_=cv2.connectedComponentsWithStats(m); m=(l==1+np.argmax(st[1:,4])).astype(np.uint8)*255; q=cv2.copyMakeBorder(m,1,1,1,1,cv2.BORDER_CONSTANT); cv2.floodFill(q,None,(0,0),128); hh=q[1:-1,1:-1]==0; n2,l2,s2,_=cv2.connectedComponentsWithStats(hh.astype(np.uint8)); m[np.isin(l2,[z for z in range(1,n2) if s2[z,4]<4000])]=255; m=cv2.GaussianBlur(m,(0,0),3); save('panda',im,np.clip((m.astype(float)-110)*8,0,255).astype(np.uint8))
    lf=im[:int(.36*h),:int(.93*w)]; g=lf.astype(int); a=((g[...,0]<150)).astype(np.uint8)*255; a=cv2.medianBlur(a,9); n,l,st,_=cv2.connectedComponentsWithStats(a); 
    q=np.zeros(a.shape,np.uint8); cv2.fillPoly(q,[np.array([[x*w,y*h] for x,y in ((0,0),(.8,0),(.8,.05),(.6,.115),(.57,.16),(.5,.2),(.48,.235),(.36,.27),(.3,.28),(.2,.36),(0,.28))],np.int32)],255); save('palm',lf,cv2.GaussianBlur(cv2.bitwise_and(a,q),(0,0),1))
def market():
    im=rd('market'); h,w=im.shape[:2]; f=im.astype(int); ye=((f[...,0]>170)&(f[...,1]>150)&(f[...,2]<130)).astype(np.uint8); ye=cv2.dilate(ye,np.ones((3,3))); n,l,st,ce=cv2.connectedComponentsWithStats(ye); red=np.median(im[int(.36*h):int(.38*h),int(.115*w):int(.13*w)].reshape(-1,3),0); M=np.zeros((h,w),np.uint8)
    for i in range(1,n):
        x,y=ce[i]/[w,h]; top=.305+(x-.11)*(-.2/.77)
        if .12<x<.86 and top+.015<y<top+.1 and st[i,4]<14000 and st[i,4]>60: M[l==i]=1
    M=cv2.dilate(M,np.ones((5,5))); im[M>0]=red; b=im[int(.1*h):int(.898*h),int(.105*w):int(.885*w)]; b=cv2.resize(b,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); cv2.imwrite('cut/market.png',b[...,::-1])
    s=.2*h/(.77*w); A=np.float32([[1,0,0],[s,1,0]]); u=cv2.warpAffine(im,A,(w,int(h+s*w)),flags=cv2.INTER_CUBIC); u=cv2.resize(u,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); 
    H,W=u.shape[:2]; u[int(.271*H):int(.318*H),int(.13*W):int(.872*W)]=red; cv2.imwrite('cut/market_flat.png',u[...,::-1]); fr=u[int(.283*H):int(.772*H),int(.118*W):int(.875*W)]; cv2.imwrite('cut/market_front.png',fr[...,::-1])
    for nm,x0,x1,y0,y1 in (('grape',.298,.5,.458,.616),('lemon',.535,.737,.457,.616),('apple',.415,.617,.608,.766),('pear',.652,.855,.606,.766)):
        ln=.1; yb=y1-.041; m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.array([[x*W,y*H] for x,y in ((x0-ln,y0),(x1-ln+.012,y0),(x1+.003,yb),(x1+.003,y1+.002),(x0-.003,y1+.002),(x0-.003,yb))],np.int32)],255)
        blk=(u.astype(int).sum(2)<130)&(m>0); a=np.where(blk,0,m).astype(np.uint8); a=cv2.GaussianBlur(a,(0,0),1); save('crate_'+nm,u,a)
def thief():
    im=rd('thief'); k=1/.35; im=im[int(265*k):int(850*k)+60,int(327*k):int(861*k)+60]; H,W=im.shape[0]-60,im.shape[1]-60; o=im[:H,:W].astype(float); r=np.linspace(0,1,60)[None,:,None]; o[:,:60]=o[:,:60]*r+im[:H,W:W+60]*(1-r); r=r.transpose(1,0,2); o[:60]=o[:60]*r+im[H:H+60,:W]*(1-r); cv2.imwrite('cut/thief.jpg',o[...,::-1].astype(np.uint8),[1,93])
def en(c,sat=1.35,con=1.25,lift=12):
    c=c.astype(np.float32); m=c.mean(2,keepdims=True); c=m+(c-m)*sat; return np.clip((c-90)*con+90+lift,0,255).astype(np.uint8)
def jungle():
    im=rd('jungle'); h,w=im.shape[:2]; E=en(im); cv2.imwrite('cut/jungle_top.jpg',E[int(.012*h):int(.45*h),int(.015*w):int(.985*w)][...,::-1],[1,92]); cv2.imwrite('cut/jungle_side.jpg',E[int(.012*h):int(.8*h),int(.655*w):int(.985*w)][...,::-1],[1,92]); s=cv2.resize(E,(1000,int(1000*h/w))); cv2.imwrite('cut/_j.jpg',s[:520][...,::-1])
def leaf():
    im=en(rd('jungle')); h,w=im.shape[:2]; c=im[int(.2*h):int(.56*h),int(.24*w):int(.62*w)]; cv2.imwrite('cut/_l.jpg',cv2.resize(c,(900,int(900*c.shape[0]/c.shape[1])))[...,::-1])
    a=grab(c,[(.12,.12),(.22,.1),(.4,.3),(.6,.4),(.8,.5),(.9,.5),(.98,.62),(.98,.85),(.9,.9),(.78,.85),(.74,.72),(.5,.66),(.3,.55),(.18,.35)],sure=[[(.2,.2),(.35,.36),(.6,.5),(.75,.58),(.6,.6),(.4,.52),(.25,.35)],[(.82,.62),(.9,.6),(.93,.75),(.85,.8)]],scale=800); save('leaf',c,a)
def light():
    import cv2; im=cv2.imread('cut/thief.jpg').astype(np.float32); nav=np.median(im.reshape(-1,3)[(im.reshape(-1,3).sum(1)<260)],0); lab=cv2.cvtColor((im/255).astype(np.float32),cv2.COLOR_BGR2LAB); n=cv2.cvtColor((nav[None,None]/255).astype(np.float32),cv2.COLOR_BGR2LAB); d=np.linalg.norm((lab-n)*[1.25,1,1],axis=2); a=np.clip((30-d)/14,0,1)[...,None]; a=cv2.GaussianBlur(a.astype(np.float32),(0,0),1)[...,None]; out=im*(1-a)+np.array([214,236,248],np.float32)*a; cv2.imwrite('cut/thief_light.jpg',out.astype(np.uint8),[1,93])
def fuji():
    im=en(rd('fuji'),1.3,1.1,4); h,w=im.shape[:2]; cv2.imwrite('cut/fuji.jpg',im[int(.035*h):int(.965*h),int(.135*w):int(.985*w)][...,::-1],[1,92])
def quilt():
    im=en(rd('quiltc'),1.2,1.1,6); h,w=im.shape[:2]; cv2.imwrite('cut/quilt.jpg',cv2.resize(im[int(.15*h):int(.85*h),int(.16*w):int(.85*w)],(2000,2030),interpolation=cv2.INTER_AREA)[...,::-1],[1,92])

def birds():
    im=cv2.imread('o/thief.jpg')[...,::-1]; k=1/.35
    for n,(x0,y0,x1,y1),P,S in (('birdL',(68,478,242,640),[(.06,.92),(.03,.8),(.35,.42),(.62,.08),(.86,.05),(.98,.16),(.9,.3),(.9,.5),(.8,.72),(.62,.78),(.4,.74)],[[(.42,.5),(.68,.2),(.8,.2),(.82,.5),(.7,.66),(.45,.66)]]),('birdR',(412,474,612,640),[(.03,.18),(.12,.05),(.38,.08),(.56,.4),(.82,.72),(.97,.9),(.88,.95),(.62,.8),(.4,.8),(.2,.72),(.08,.5),(.1,.3)],[[(.2,.2),(.33,.18),(.5,.45),(.66,.65),(.4,.68),(.2,.55)]])):
        c=im[int(y0*k):int(y1*k),int(x0*k):int(x1*k)].copy(); a=grab(c,P,sure=S,scale=560); c=np.clip((c.astype(float)-60)*1.15+70,0,255).astype(np.uint8); save(n,c,a)
def circuit():
    im=rd('circuit'); h,w=im.shape[:2]; xs=[.085,.225,.365,.5,.632,.768,.905]; ys=[.1,.255,.42,.58,.74,.9]; hw,hh=.063,.074
    for r in range(6):
        for q in range(7):
            c=im[int((ys[r]-hh)*h):int((ys[r]+hh)*h),int((xs[q]-hw)*w):int((xs[q]+hw)*w)]; c=cv2.resize(c,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC); lab=cv2.cvtColor(c,cv2.COLOR_RGB2LAB).astype(float); bg=np.median(lab.reshape(-1,3)[lab.reshape(-1,3)[:,0]>np.percentile(lab[...,0],50)],0); d=np.linalg.norm((lab-bg)*[.8,1.3,1.1],axis=2); m=(d>26).astype(np.uint8)*255; m=cv2.medianBlur(m,7); n,l,st,ce=cv2.connectedComponentsWithStats(m); H,W=m.shape; keep=[i for i in range(1,n) if st[i,4]>90 and not((st[i,0]<3 or st[i,1]<3 or st[i,0]+st[i,2]>W-3 or st[i,1]+st[i,3]>H-3) and st[i,4]<2500)]; m=np.isin(l,keep).astype(np.uint8)*255; m=cv2.GaussianBlur(m,(0,0),1.3); 
            c=np.clip((c.astype(float)-c.mean(2,keepdims=True))*1.45+c.mean(2,keepdims=True)*1.0,0,255).astype(np.uint8)
            ys_,xs_=np.where(m>20); Image.fromarray(np.dstack([c,m])[ys_.min():ys_.max()+1,xs_.min():xs_.max()+1]).save(f'cut/f{r}{q}.png')
def feast():
    im=rd('fruit'); a=grab(im,[(.1,.35),(.3,.2),(.42,.08),(.62,.2),(.75,.15),(.88,.3),(.93,.42),(.93,.95),(.6,.94),(.45,.93),(.28,.9),(.05,.8),(.05,.6),(.2,.5)],sure=[[(.22,.52),(.5,.45),(.55,.7),(.6,.86),(.48,.84),(.3,.78),(.15,.76),(.15,.7)],[(.28,.38),(.4,.33),(.5,.42),(.4,.5),(.3,.48)],[(.66,.56),(.75,.55),(.74,.75),(.68,.75)],[(.75,.7),(.88,.65),(.88,.78),(.76,.85)]],bg=[[(0,0),(.2,0),(.1,.3),(0,.4)],[(.8,0),(1,0),(1,.3),(.9,.25)],[(0,.93),(.2,.95),(.4,1),(0,1)],[(.2,.81),(.285,.815),(.29,.89),(.2,.9)],[(.405,.885),(.455,.86),(.47,.92),(.405,.93)],[(.655,.83),(.76,.87),(.77,.96),(.65,.95)],[(0,.77),(.09,.79),(.2,.81),(.2,.95),(0,.95)],[(.62,.8),(.77,.83),(.77,.87),(.62,.87)]]); im=en(im,1.2,1.15,14); save('feast',im,a)
def crates():
    im=rd('market')
    for n in ('grape','lemon','apple','pear'):
        i=Image.open(f'cut/crate_{n}.png'); W,H=i.size; b=np.array(i); b[:int(.022*H)]=0; b[int(.965*H):]=0; Image.fromarray(b).save(f'cut/c_{n}.png')
def fujia():
    im=cv2.imread('cut/fuji.jpg'); h,w=im.shape[:2]; print(w,h); cv2.imwrite('cut/peak.jpg',im[int(.12*h):int(.66*h),int(.44*w):int(.985*w)])

def bird2():
    im=np.array(Image.open('cut/birdR.png')).astype(int); r,g,b,a=[im[...,i] for i in range(4)]; blue=((b>r-4)|((r+g+b)<200)).astype(np.uint8)*255; blue=cv2.morphologyEx(blue,cv2.MORPH_OPEN,np.ones((9,9))); h,w=a.shape; yy,xx=np.mgrid[:h,:w]; blue=(blue>0)&(yy<xx*.86+20)&(xx>w*.3); m=np.where(blue|(a<128),0,255).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13))); n,l,st,_=cv2.connectedComponentsWithStats(m); m=(l==1+np.argmax(st[1:,4])).astype(np.uint8)*255
    eye=np.zeros_like(m); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((15,15))); m=(cv2.GaussianBlur(m,(0,0),4)>128).astype(np.uint8)*255; c=cv2.resize(im[...,:3].astype(np.uint8),None,fx=2.5,fy=2.5,interpolation=cv2.INTER_CUBIC); m=cv2.resize(m,(c.shape[1],c.shape[0]),interpolation=cv2.INTER_CUBIC); save('bird',c,cv2.GaussianBlur(m,(0,0),2))
def tabby():
    im=rd('catbal'); a=grab(im,[(.15,.15),(.33,.17),(.36,.24),(.6,.22),(.82,.38),(.95,.52),(.93,.92),(.8,.94),(.72,.93),(.64,.9),(.66,.65),(.42,.6),(.2,.52),(.15,.35)],sure=[[(.2,.25),(.3,.26),(.4,.3),(.6,.28),(.8,.48),(.78,.55),(.6,.5),(.3,.48)],[(.73,.6),(.8,.55),(.76,.8),(.7,.87)],[(.89,.6),(.915,.6),(.9,.82),(.88,.85)]],bg=[[(.0,.6),(.6,.66),(.6,1),(0,1)]]); save('tabby',im,a)
def rest():
    from PIL import ImageFont,ImageDraw
    im=cv2.imread('cut/fuji.jpg'); h,w=im.shape[:2]; c=im[int(.1*h):int(.56*h),int(.02*w):int(.36*w)]; c=np.hstack([c,c[:,::-1]]); c=np.vstack([c,c[::-1]]); cv2.imwrite('cut/cloud.jpg',c,[1,90])
    f=Image.open('cut/fuji.jpg'); W,H=f.size; px,py=int(.704*W),int(.165*H); s=int(.36*H); c=f.crop((px-int(s*.62),py-int(s*.02),px+int(s*.62),py+int(s*1.02))); m=Image.new('L',c.size,0); d=ImageDraw.Draw(m); X,Y=c.size; d.polygon([(X*.40,0),(X*.60,0),(X,Y),(0,Y)],fill=255); c.putalpha(m); c.save('cut/peakA.png')
    q=Image.open('cut/quilt.jpg').convert('RGB'); fo=ImageFont.truetype('f/rubik9.ttf',760); bx=fo.getbbox('ZAIKA'); w,h=bx[2]-bx[0]+120,bx[3]-bx[1]+120; m=Image.new('L',(w,h),0); ImageDraw.Draw(m).text((60-bx[0],60-bx[1]),'ZAIKA',font=fo,fill=255); M=np.array(m); big=cv2.dilate(M,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(55,55))); mid=cv2.dilate(M,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(27,27)))
    k=w/2000; Q=np.array(q.resize((w,int(2030*k))))[300:300+h]; out=np.zeros((h,w,4),np.uint8); out[...,:3]=(0x17,0x11,0x14); t=(mid>128)[...,None]; out[...,:3]=np.where(t,(0xFF,0xF4,0xDC),out[...,:3]); t=cv2.GaussianBlur(M,(0,0),1)[...,None]/255; out[...,:3]=(out[...,:3]*(1-t)+Q*t).astype(np.uint8); out[...,3]=cv2.GaussianBlur(big,(0,0),1); Image.fromarray(out).save('cut/patchword.png')

def smooth(P,W,H,n=14):
    P=[(x*W/100,y*H/100) for x,y in P]; o=[]; N=len(P)
    for i in range(N):
        a,b,c,d=[np.array(P[(i+j-1)%N]) for j in range(4)]
        for s in range(n): t=s/n; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o,np.float32)
def bird3():
    k=1/.35; c=cv2.imread('o/thief.jpg')[int(462*k):int(640*k),int(405*k):int(622*k),::-1]; c=cv2.resize(c,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC); H,W=c.shape[:2]
    P=[(10.8,12.6),(14.5,13.2),(17.5,14.2),(21,13.8),(25,16),(28,20.5),(29,26),(28.2,31),(29.5,36.5),(35,39.5),(41,42.5),(46.5,47),(51,52),(55,58),(60,63.5),(64,67.5),(69,73.5),(75,82),(81,91.5),(82,95),(80,96.8),(77.5,95),(72,86),(66.5,77.5),(63,74.5),(57,72.3),(50,72.6),(43,73.8),(35,72.6),(28,70.5),(23,66.5),(17,60),(12.5,52),(8.5,44.5),(6,37),(7,31),(10,25.5),(11.2,22),(9,19),(12.8,18.2),(13.8,16.5)]
    m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[smooth(P,W,H).astype(np.int32)],255); c=np.clip((c.astype(float)-60)*1.12+66,0,255).astype(np.uint8); save('bird',c,cv2.GaussianBlur(m,(0,0),1.6))
def tabby2():
    im=np.array(Image.open('cut/tabby.png')); full=rd('catbal'); a=im[...,3]; 
    f=cv2.copyMakeBorder(a,1,1,1,1,cv2.BORDER_CONSTANT); cv2.floodFill(f,None,(0,0),255); a=np.where(f[1:-1,1:-1]<128,255,a); im[...,3]=a
    # place in full frame by matching, then remove the gap between leg and tail
    r=cv2.matchTemplate(full,im[...,:3],cv2.TM_SQDIFF); _,_,(X,Y),_=cv2.minMaxLoc(r); W,H=1640-int(.58*1686),1290-int(.35*1358); ox,oy=int(.58*1686)-X,int(.35*1358)-Y
    for P in ([(62,48),(64.5,55),(68,65),(72.5,74),(72.5,82),(66,87.5),(58,86.5),(54.5,81),(54.5,72),(53.5,66),(50.5,62),(50.5,54),(55,50)],[(27,87),(31,83),(37,76.5),(38,68),(36,58),(33,50),(31.5,44),(32,36),(28,32),(20,29.5),(5,31),(5,90),(20,92)],[(40,89),(46,80.5),(47,86),(49,92),(52,96),(40,99),(32,99)],[(83,34),(79.5,42),(78,50),(80,58),(83,66),(85.5,74),(85.5,84),(83,91),(80,96),(98,98),(99,33),(90,31)]):
        cv2.fillPoly(im,[(smooth(P,W,H)+[ox,oy]).astype(np.int32)],(0,0,0,0))
    im[...,3]=cv2.GaussianBlur(im[...,3],(0,0),1); Image.fromarray(im).save('cut/tabby.png')
def frond():
    s=cv2.imread('cut/panda_scene.png')[...,::-1]; h,w=s.shape[:2]; f=s.astype(int); g=((f[...,1]-f[...,0]>12)&(f[...,1]-f[...,2]>12)).astype(np.uint8)*255; g=cv2.medianBlur(g,9); g[int(.5*h):]=0; n,l,st,ce=cv2.connectedComponentsWithStats(g); c=[i for i in range(1,n) if ce[i][0]>.55*w and st[i,4]>5000]; i=max(c,key=lambda q:st[q,4]); m=(l==i).astype(np.uint8)*255; save('frond',s,cv2.GaussianBlur(m,(0,0),1.5))
    p=np.array(Image.open('cut/palm.png')); n,l,st,_=cv2.connectedComponentsWithStats((p[...,3]>100).astype(np.uint8)); p[...,3]=np.where(l==1+np.argmax(st[1:,4]),p[...,3],0); Image.fromarray(p).save('cut/palm.png')
def crates2():
    for n in ('grape','lemon','apple','pear'):
        b=np.array(Image.open(f'cut/crate_{n}.png')); H,W=b.shape[:2]; b[:int(.045*H)]=0; b[int(.935*H):]=0; k=int(.74*H); q=b[k+int(.1*H)]; ys=slice(k+8,int(.93*H)); a=b[ys]; yel=np.array([252,228,28]); dark=(a[...,3]>50); a[dark]=[*yel,255]; b[ys]=a; Image.fromarray(b).save(f'cut/c_{n}.png')

for f in sys.argv[1:]: globals()[f]()