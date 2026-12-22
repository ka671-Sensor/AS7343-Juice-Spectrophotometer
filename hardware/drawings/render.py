from pathlib import Path
import re,struct, numpy as np
from collections import defaultdict
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyArrowPatch, Arc
from matplotlib import patheffects
import math
ROOT=Path(__file__).parent
BASE=ROOT.parent/'cad'
OUT=ROOT; OUT.mkdir(exist_ok=True)
INK='#192e3a'; DIM='#1d6685'; MUTED='#4a6170'; LIGHT='#c5d4dc'; BG='white'
plt.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'svg.fonttype':'none'})

def read_stl(p):
    b=p.read_bytes(); n=struct.unpack_from('<I',b,80)[0]
    if len(b)==84+n*50:
        dt=np.dtype([('n','<f4',(3,)),('v','<f4',(3,3)),('a','<u2')]); tri=np.frombuffer(b,dtype=dt,offset=84,count=n)['v'].astype(float)
    else: tri=np.array(re.findall(rb'vertex\s+([-+\d.eE]+)\s+([-+\d.eE]+)\s+([-+\d.eE]+)',b),dtype=float).reshape(-1,3,3)
    return tri
class Mesh:
    def __init__(self, path, holder=False):
        self.path=path; t=read_stl(path)
        if holder: t=t[:,:,[0,2,1]]*np.array([1,-1,1])  # make former +Y the vertical axis
        self.origin=t.min(axis=(0,1)); self.t=t-self.origin; self.max=self.t.max(axis=(0,1));
        # Deduplicate vertices to determine mesh feature edges; coordinate precision ~ 0.001 mm.
        v,inv=np.unique(np.round(self.t.reshape(-1,3),4),axis=0,return_inverse=True); inds=inv.reshape(-1,3); self.v=v
        normals=np.cross(self.t[:,1]-self.t[:,0],self.t[:,2]-self.t[:,0]); nrm=np.linalg.norm(normals,axis=1);self.norm=np.divide(normals,nrm[:,None],out=np.zeros_like(normals),where=nrm[:,None]>1e-12)
        edges=defaultdict(list)
        for i,(a,b,c) in enumerate(inds):
            for e in [(a,b),(b,c),(c,a)]:
                if e[0]!=e[1]:edges[tuple(sorted(e))].append(i)
        self.edges=edges
        self.cache={}
    def view(self,right,up):
        key=tuple(right)+tuple(up)
        if key in self.cache:return self.cache[key]
        r=np.array(right,dtype=float);r/=np.linalg.norm(r); u=np.array(up,dtype=float);u=u-r*np.dot(u,r);u/=np.linalg.norm(u);n=np.cross(r,u)
        basis=np.column_stack([r,u,n]); t=self.t@basis; v=self.v@basis
        mn=t[:,:,:2].min(axis=(0,1));mx=t[:,:,:2].max(axis=(0,1));span=mx-mn;scale=850/max(span); pad=5
        wh=np.ceil(span*scale).astype(int)+2*pad+1; w,h=wh; zbuf=np.full((h,w),-np.inf); colors=np.full((h,w,3),255,dtype=np.uint8)
        pn=self.norm@basis
        light=np.array([-.4,.7,1.]);light/=np.linalg.norm(light)
        # Raster depth test; every triangle participates, surfaces nearer the camera win.
        for j,tr in enumerate(t):
            pp=(tr[:,:2]-mn)*scale+pad; (x0,y0),(x1,y1),(x2,y2)=pp; area=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
            if abs(area)<1e-9:continue
            xa=max(0,int(np.floor(pp[:,0].min())));xb=min(w-1,int(np.ceil(pp[:,0].max())));ya=max(0,int(np.floor(pp[:,1].min())));yb=min(h-1,int(np.ceil(pp[:,1].max())))
            xx=np.arange(xa,xb+1)[None,:];yy=np.arange(ya,yb+1)[:,None]
            s=((xx-x0)*(y2-y0)-(yy-y0)*(x2-x0))/area; u2=((x1-x0)*(yy-y0)-(y1-y0)*(xx-x0))/area
            z=tr[0,2]+s*(tr[1,2]-tr[0,2])+u2*(tr[2,2]-tr[0,2]); mask=(s>=-1e-7)&(u2>=-1e-7)&(s+u2<=1+1e-7)
            cur=zbuf[ya:yb+1,xa:xb+1];hit=mask&(z>cur);cur[hit]=z[hit]
            shade=.53+.40*max(0,float(pn[j]@light)); col=np.clip(np.array([116,142,155])*shade+np.array([44,52,56])*(1-shade),0,255).astype(np.uint8)
            colors[ya:yb+1,xa:xb+1][hit]=col
        segments=[]
        # Silhouettes and crease edges; suppress tessellation edges in plane and shallow cylinder segments.
        for (a,b),inc in self.edges.items():
            if len(inc)==2:
                n1,n2=self.norm[inc];dot=np.dot(n1,n2); p1,p2=pn[inc,2]
                sharp=dot<math.cos(math.radians(18)); silhouette=(p1>1e-7 and p2<=1e-7) or (p2>1e-7 and p1<=1e-7)
                if not (sharp or silhouette):continue
                if max(p1,p2)<-1e-7:continue
            a3,b3=v[a],v[b]; size=np.linalg.norm((b3-a3)[:2])*scale
            if size<.16:continue
            steps=max(2,int(np.ceil(size*1.5))+1); ts=np.linspace(0,1,steps); pts=a3+(b3-a3)*ts[:,None]
            pix=np.rint((pts[:,:2]-mn)*scale+pad).astype(int); xi=np.clip(pix[:,0],1,w-2);yi=np.clip(pix[:,1],1,h-2)
            # Check local neighbourhood against nearest surface, compensating for raster edge sampling.
            z=pts[:,2]; tol=max(.025,1.8/scale); valid=np.zeros(steps,dtype=bool)
            for dy in [-1,0,1]:
                for dx in [-1,0,1]:
                    vz=zbuf[yi+dy,xi+dx]; valid|=np.isfinite(vz)&(np.abs(vz-z)<tol)
            start=None
            for k,val in enumerate(np.r_[valid,False]):
                if val and start is None:start=k
                elif not val and start is not None:
                    end=k-1
                    if end>start:segments.append((pts[start,:2],pts[end,:2]))
                    start=None
        ext=(mn[0]-pad/scale,mn[0]+(w-1-pad)/scale,mn[1]-pad/scale,mn[1]+(h-1-pad)/scale)
        ans=dict(mn=mn,mx=mx,span=span,segments=np.array(segments),colors=colors,extent=ext,basis=basis)
        self.cache[key]=ans;return ans
TOP=((1,0,0),(0,1,0)); FRONT=((1,0,0),(0,0,1)); REAR=((-1,0,0),(0,0,1)); RIGHT=((0,1,0),(0,0,1)); BOTTOM=((1,0,0),(0,-1,0)); ISO=((1,-1,0),(.58,.58,1.16)) # camera from (+,+,+) when cross gives -,+; use explicit below
ISO=((1,-1,0),(1,1,2))
# Camera cross right/up = (-2,-2,2), looks down toward front-left. Shows front and left faces.
class View:
    def __init__(self,ax,mesh,orient,center,s,shaded=False):
        self.ax=ax;self.data=mesh.view(*orient);self.s=s;self.center=np.array(center);self.mid=(self.data['mn']+self.data['mx'])/2; self.mn=self.P(self.data['mn']); self.mx=self.P(self.data['mx'])
        if shaded:
            e=self.data['extent']; z0=self.P((e[0],e[2]));z1=self.P((e[1],e[3]));ax.imshow(self.data['colors'],origin='lower',extent=(z0[0],z1[0],z0[1],z1[1]),zorder=1,interpolation='nearest')
        seg=self.data['segments'];
        if seg.size:ax.add_collection(LineCollection(self.P(seg),colors='#304550' if shaded else INK,linewidths=.40 if shaded else .72,zorder=3,capstyle='round',joinstyle='round'))
    def P(self,x):return (np.array(x)-self.mid)*self.s+self.center
    def local(self,p):return self.P(np.asarray(p)+self.data['mn'])

def txt(ax,x,y,t,size=9,color=INK,ha='center',va='center',weight='normal',**kw):return ax.text(x,y,t,fontsize=size,color=color,ha=ha,va=va,fontweight=weight,**kw)
def seg(ax,a,b,**kw):ax.plot([a[0],b[0]],[a[1],b[1]],**({'color':DIM,'lw':.65,'zorder':5}|kw))
def dimh(ax, p1,p2,y,label):
    a,b=sorted([p1,p2],key=lambda p:p[0]); x1,x2=a[0],b[0]
    for x,p in [(x1,a),(x2,b)]:
        sign=1 if y>=p[1] else -1;seg(ax,(x,p[1]+sign*.8),(x,y+1.4*sign))
    ax.add_patch(FancyArrowPatch((x1,y),(x2,y),arrowstyle='<|-|>',mutation_scale=9,lw=.72,color=DIM,shrinkA=0,shrinkB=0,zorder=5))
    txt(ax,(x1+x2)/2,y+1.45,label,10,DIM,va='bottom',weight='medium',bbox=dict(facecolor='white',edgecolor='none',pad=.45),zorder=7)
def dimv(ax,p1,p2,x,label):
    a,b=sorted([p1,p2],key=lambda p:p[1]);y1,y2=a[1],b[1]
    for y,p in [(y1,a),(y2,b)]:
        sign=1 if x>=p[0] else -1;seg(ax,(p[0]+sign*.8,y),(x+1.4*sign,y))
    ax.add_patch(FancyArrowPatch((x,y1),(x,y2),arrowstyle='<|-|>',mutation_scale=9,lw=.72,color=DIM,shrinkA=0,shrinkB=0,zorder=5))
    txt(ax,x-1.2,(y1+y2)/2,label,10,DIM,rotation=90,va='bottom',weight='medium',bbox=dict(facecolor='white',edgecolor='none',pad=.45),zorder=7)
def wh(ax,v,w=None,h=None,offset=6):
    lo,hi=v.mn,v.mx
    if w:dimh(ax,lo,(hi[0],lo[1]),lo[1]-offset,w)
    if h:dimv(ax,lo,(lo[0],hi[1]),lo[0]-offset,h)
def leader(ax,point,end,text,align='left',bend=None,size=9):
    p=np.asarray(point); e=np.asarray(end); b=np.asarray(bend) if bend is not None else e
    ax.add_patch(FancyArrowPatch(b,p,arrowstyle='-|>',mutation_scale=8,color=DIM,lw=.75,shrinkA=0,shrinkB=0,zorder=6))
    if bend is not None:seg(ax,b,e)
    txt(ax,e[0]+(1 if align=='left' else -1),e[1]+.4,text,size,DIM,ha=align,va='center',bbox=dict(facecolor='white',edgecolor='none',pad=.5),zorder=7)
def ctr(ax,v,x,y,r=1):
    c=v.local((x,y));seg(ax,c+[-r,0],c+[r,0],color=MUTED,lw=.5);seg(ax,c+[0,-r],c+[0,r],color=MUTED,lw=.5)
def lbl(ax,view,title,y=None):txt(ax,view.center[0],y if y is not None else view.mn[1]-10,title,9,MUTED,weight='bold')
def base(title,number,summary,source,notes,scale):
    fig=plt.figure(figsize=(297/25.4,210/25.4),facecolor='white');ax=fig.add_axes([0,0,1,1]);ax.set(xlim=(0,297),ylim=(0,210),aspect='equal');ax.axis('off')
    txt(ax,9,200,'ST1  /  DEVICE ENGINEERING DRAWINGS',9,MUTED,ha='left',weight='bold');txt(ax,9,190,title,19,INK,ha='left',weight='bold');txt(ax,288,190,summary,11,DIM,ha='right',weight='bold')
    seg(ax,(9,183),(288,183),color=LIGHT,lw=1.1,zorder=2)
    # Footer strip: compact nominal dimensions and source identity.
    seg(ax,(9,23),(288,23),color=LIGHT,lw=1.1,zorder=2)
    txt(ax,9,18,notes,8.5,INK,ha='left',va='top',linespacing=1.45)
    txt(ax,288,17,f'All dimensions in mm  |  Orthographic scale at A4: {scale}',8.1,MUTED,ha='right')
    txt(ax,288,11,f'{source}   •   CAD nominal; not physical measurements',7.7,MUTED,ha='right')
    txt(ax,288,5,f'SHEET {number:02d} / 08',8.5,INK,ha='right',weight='bold')
    return fig,ax

def iso(ax,m,center,maxspan=70,orient=ISO):
    v=m.view(*orient);s=maxspan/max(v['span']);return View(ax,m,orient,center,s,True)
def finish(fig,slug,pdf):
    fig.savefig(OUT/f'{slug}.png',dpi=300,facecolor='white');fig.savefig(OUT/f'{slug}.pdf',facecolor='white');pdf.savefig(fig,facecolor='white');plt.close(fig)

# Inspect initial geometry via views; run full sheets with explicit annotations.
def load(sub,name,holder=False):return Mesh(BASE/sub/name,holder)
from matplotlib.patches import Rectangle
class DetailView(View):
    def __init__(self,ax,mesh,orient,center,s,crop):
        self.ax=ax;self.data=mesh.view(*orient);self.s=s;self.center=np.array(center)
        a,b=np.array(crop)+self.data['mn'];self.mid=(a+b)/2;self.mn=self.P(a);self.mx=self.P(b)
        clipped=[]
        for p0,p1 in self.data['segments']:
            delta=p1-p0; t0,t1=0.,1.
            for j in (0,1):
                if abs(delta[j])<1e-10:
                    if p0[j]<a[j] or p0[j]>b[j]: t1=-1; break
                    continue
                enter,leave=sorted(((a[j]-p0[j])/delta[j],(b[j]-p0[j])/delta[j]));t0=max(t0,enter);t1=min(t1,leave)
                if t0>t1:break
            if t0<=t1:clipped.append((p0+t0*delta,p0+t1*delta))
        coll=LineCollection(self.P(np.array(clipped)),colors=INK,linewidths=.8,zorder=3,capstyle='round');ax.add_collection(coll)
        ax.add_patch(Rectangle(tuple(self.mn),*(self.mx-self.mn),fill=False,linestyle=(0,(4,3)),lw=.5,edgecolor=LIGHT,zorder=2))

# -------- Eight final printed components --------
with PdfPages(OUT/'ST1_dimensioned_CAD_drawings.pdf') as pdf:
    # 01 outer body
    m=load('outer','body.stl'); fig,ax=base('Outer enclosure — body',1,'142 × 112 × 84.5 mm','body.stl','Wall: 2.5   |   Floor: 3   |   12 × Ø6.5 posts; Ø2.6 blind pilot holes\nRear USB opening: 20 × 21; lower edge 9 above base. No print tolerances specified.','1:2')
    a=View(ax,m,TOP,(74,139),.5);wh(ax,a,'142','112');lbl(ax,a,'TOP / PLAN',97)
    leader(ax,a.local((136.5,106.5)),(123,171),'Ø2.6 pilot',bend=(119,171))
    leader(ax,a.local((90,109.5)),(84,174),'2.5 wall',align='right',bend=(90,174))
    iv=iso(ax,m,(222,141),81,((-1,1,0),(-1,-1,2)));lbl(ax,iv,'ISOMETRIC (NTS)',95)
    a=View(ax,m,REAR,(74,62),.5);wh(ax,a,None,'84.5');lbl(ax,a,'REAR ELEVATION',31)
    # Rear view mirrored X; port bounds are 142 - [113.685,93.685].
    leader(ax,a.local((38.315,30)),(77,68),'20 × 21\nUSB opening',bend=(72,68))
    a=View(ax,m,RIGHT,(222,62),.5);wh(ax,a,'112',None);lbl(ax,a,'RIGHT ELEVATION',31)
    finish(fig,'01_outer_enclosure',pdf)
    # 02 optical chamber V8
    m=load('optical','Box_body_V8.stl');fig,ax=base('Optical chamber — V8',2,'50 × 80 × 78.5 mm','Box_body_V8.stl','Wall: 2 nominal   |   Cable aperture: 20 × 15; lower edge 3.5 above base.\nMounting slots: Ø3.4 width × 4.9 length; 10 centre pitch; Ø7.3 countersink (nominal).','3:4')
    a=View(ax,m,TOP,(74,139),.75);wh(ax,a,'50','80');lbl(ax,a,'TOP / PLAN',96)
    leader(ax,a.local((2,60)),(43,174),'2 wall',align='right',bend=(48,174))
    b=iso(ax,m,(222,141),78,((-1,1,0),(-1,-1,2)));lbl(ax,b,'ISOMETRIC (NTS)',96)
    a=View(ax,m,REAR,(74,62),.75);wh(ax,a,None,'78.5');lbl(ax,a,'REAR ELEVATION',26.5)
    leader(ax,a.local((35,18.5)),(105,61),'20 × 15\ncable exit',bend=(99,61))
    a=View(ax,m,BOTTOM,(222,62),.75);lbl(ax,a,'UNDERSIDE / MOUNTING SLOTS',26.5)
    # underside local y flips, 40 - normalized y -> slots at 48 and 58.
    # Normalized top slot centres y at 22 and 32; bottom coords y=58 and 48.
    ctr(ax,a,25,48);ctr(ax,a,25,58)
    dimv(ax,a.local((25,48)),a.local((25,58)),a.local((40,0))[0],'10')
    leader(ax,a.local((25,58)),(254,83),'2 × slotted\nmounts',bend=(249,83))
    finish(fig,'02_optical_chamber_V8',pdf)
    # 03 cuvette holder (rotate CAD mesh so Y is height)
    m=load('optical','Cuvette_Holder_V5.stl',True);fig,ax=base('Cuvette / sensor holder — V5',3,'30 × 25.4 × 56 mm','Cuvette_Holder_V5.stl','Sensor slit: 7.10 × 4.56   |   Ø5.3 LED entry   |   2 × Ø2.7 sensor holes; pitch 13.5.\nQwiic recess cut: 4.85 × 6.62. V5 adds 15 height; detail enlarged, do not scale.','1:1')
    a=View(ax,m,REAR,(74,140),1);wh(ax,a,'30','56');lbl(ax,a,'SENSOR FACE ELEVATION',100)
    b=iso(ax,m,(222,139),79,((-1,1,0),(-1,-1,2)));lbl(ax,b,'ISOMETRIC (NTS)',97)
    a=View(ax,m,TOP,(52,62),1);wh(ax,a,'30','25.4');lbl(ax,a,'TOP / PLAN',39)
    a=View(ax,m,FRONT,(119,63),1);lbl(ax,a,'LED FACE',29);leader(ax,a.local((15,43)),(141,85),'Ø5.3',bend=(139,85))
    a=DetailView(ax,m,REAR,(211,62),2,((0,32),(30,56)));lbl(ax,a,'SENSOR FACE DETAIL (ENLARGED)',29)
    # Original cut has x ±3.55, y -2.23 to 2.33; normalized and viewed from back.
    # Mounting holes at original x ±6.75; y 0.98 => local z 43.98.
    x1,x2=8.25,21.75;z=43.98
    ctr(ax,a,x1,z,1.4);ctr(ax,a,x2,z,1.4)
    dimh(ax,a.local((x1,z)),a.local((x2,z)),a.local((0,53))[1],'13.5')
    leader(ax,a.local((15,43.05)),(254,55),'7.10 × 4.56\noptical slit',bend=(248,55))
    leader(ax,a.local((22,36.95)),(253,40),'Qwiic recess',bend=(248,40))
    leader(ax,a.local((21.75,43.98)),(251,78),'Ø2.7',bend=(247,78))
    finish(fig,'03_cuvette_sensor_holder_V5',pdf)
    # 04 replacement OLED panel
    m=load('outer','Display_panel_replacement_OLED.stl');fig,ax=base('Replacement OLED mounting panel',4,'76.8 × 50 × 18.85 mm','Display_panel_replacement_OLED.stl','Face tilt: 25°   |   Window: 25.24 × 14.4 along the sloped face.\n4 × 2.6 × 3.6 mounting slots; centre pitch 22.6 × 25.6. Flange holes: 4 × Ø3.4.','1:1')
    a=View(ax,m,TOP,(74,139),1);wh(ax,a,'76.8','50');lbl(ax,a,'TOP / PLAN (PROJECTED)',101)
    leader(ax,a.local((71.3,46.5)),(120,168),'Ø3.4 (4×)',bend=(117,168))
    b=iso(ax,m,(222,139),85,((1,-1,0),(1,1,2)));lbl(ax,b,'ISOMETRIC (NTS)',98)
    a=View(ax,m,RIGHT,(74,62),1);wh(ax,a,'50',None);dimv(ax,a.local((50,0)),a.local((42,18.8544)),a.mx[0]+7,'18.85');lbl(ax,a,'SIDE ELEVATION',39)
    # Roof profile from y=8,z=3 to y=42,z=3+34tan(25°).
    p=a.local((8,3)); r=14;seg(ax,p,p+[r,0],color=MUTED,lw=.55,ls='--');ax.add_patch(Arc(p,2*r,2*r,angle=0,theta1=0,theta2=25,color=DIM,lw=.75,zorder=5));txt(ax,p[0]+16,p[1]+5,'25°',10,DIM,ha='left',bbox=dict(facecolor='white',edgecolor='none',pad=.3))
    ang=math.radians(25); orient=((1,0,0),(0,math.cos(ang),math.sin(ang)))
    a=View(ax,m,orient,(216,63),1);lbl(ax,a,'AUXILIARY VIEW NORMAL TO SLOPED FACE',29)
    v0=25*math.cos(ang)+(3+17*math.tan(ang))*math.sin(ang)
    x0=38.4; x1=x0-25.24/2; x2=x0+25.24/2; y1=v0-14.4/2;y2=v0+14.4/2
    dimh(ax,a.P((x1,y2)),a.P((x2,y2)),a.P((0,v0+19))[1],'25.24')
    dimv(ax,a.P((x1,y1)),a.P((x1,y2)),a.P((x0-24,0))[0],'14.4')
    leader(ax,a.P((x0+11.3,v0+12.8)),(263,86),'2.6 × 3.6\nslots',bend=(258,86))
    finish(fig,'04_replacement_OLED_panel',pdf)
    # 05 chamber lid
    m=load('outer','chamber_lid.stl');fig,ax=base('Outer optical-compartment lid',5,'64.8 × 112 × 3 mm','chamber_lid.stl','Access aperture: 32 × 32, centred at X = 32.5; Y = 39.475 from model origin.\n4 × Ø3.4 screw clearance holes; centre pitch 54 × 101.','3:4')
    a=View(ax,m,TOP,(74,137),.60);wh(ax,a,'64.8','112');lbl(ax,a,'TOP / PLAN',93)
    # access center from SCAD; dimension aperture width / height; these fit in plan opening.
    x1,x2=16.5,48.5;y1,y2=23.475,55.475
    dimh(ax,a.local((x1,y1)),a.local((x2,y1)),a.local((0,37))[1],'32 SQ')
    leader(ax,a.local((59.5,106.5)),(108,168),'Ø3.4 (4×)',bend=(103,168))
    b=iso(ax,m,(222,139),77);lbl(ax,b,'ISOMETRIC (NTS)',96)
    # Scale fixed 0.60 = 3:5; replace sheet scale below.
    a=View(ax,m,RIGHT,(74,60),.60);wh(ax,a,'112',None);leader(ax,a.local((100,3)),(114,72),'3 thick',bend=(108,72));lbl(ax,a,'SIDE ELEVATION',44)
    a=View(ax,m,FRONT,(222,60),.60);wh(ax,a,'64.8',None);lbl(ax,a,'FRONT ELEVATION',44)
    for t in ax.texts:
        if 'Orthographic scale at A4: 3:4' in t.get_text():t.set_text(t.get_text().replace('3:4','3:5'))
    finish(fig,'05_optical_compartment_lid',pdf)
    # 06 electronics lid
    m=load('outer','electronics_lid.stl');fig,ax=base('Electronics-compartment lid',6,'76.8 × 61.8 × 3 mm','electronics_lid.stl','4 × Ø3.4 screw clearance holes   |   Centre pitch: 65.5 × 51.\nThis cover mounts beside the replacement display panel.','1:1')
    a=View(ax,m,TOP,(74,139),1);wh(ax,a,'76.8','61.8');lbl(ax,a,'TOP / PLAN',96)
    leader(ax,a.local((71.3,56.3)),(121,168),'Ø3.4 (4×)',bend=(116,168))
    # Pitches, using points at actual hole centres; dimension line within face.
    dimh(ax,a.local((5.8,56.3)),a.local((71.3,56.3)),a.local((0,45))[1],'65.5')
    dimv(ax,a.local((5.8,5.3)),a.local((5.8,56.3)),a.local((16,0))[0],'51')
    b=iso(ax,m,(222,139),79);lbl(ax,b,'ISOMETRIC (NTS)',96)
    a=View(ax,m,RIGHT,(74,62),1);wh(ax,a,'61.8',None);leader(ax,a.local((52,3)),(116,74),'3 thick',bend=(110,74));lbl(ax,a,'SIDE ELEVATION',44)
    a=View(ax,m,FRONT,(222,62),1);wh(ax,a,'76.8',None);lbl(ax,a,'FRONT ELEVATION',44)
    finish(fig,'06_electronics_compartment_lid',pdf)
    # 07 cuvette insert
    m=load('outer','cuvette_insert.stl');fig,ax=base('Cuvette access insert',7,'38 × 38 × 5.2 mm','cuvette_insert.stl','Central aperture: 15 × 15   |   Raised locating boss: 30.7 × 30.7.\nFlange thickness: 2.5; nominal raised step: 2.7.','3:2')
    a=View(ax,m,TOP,(74,139),1.5);wh(ax,a,'38','38');lbl(ax,a,'TOP / PLAN',98)
    dimh(ax,a.local((11.5,11.5)),a.local((26.5,11.5)),a.local((0,19))[1],'15 SQ')
    leader(ax,a.local((34.35,34.35)),(111,170),'30.7 square\nlocating boss',bend=(107,170))
    b=iso(ax,m,(222,141),74);lbl(ax,b,'ISOMETRIC (NTS)',96)
    a=View(ax,m,FRONT,(74,62),1.5);wh(ax,a,'38',None);leader(ax,a.local((3.65,5.2)),(28,78),'5.2 total',align='right',bend=(32,78));leader(ax,a.local((1,2.5)),(27,51),'2.5 flange',align='right',bend=(31,51));lbl(ax,a,'FRONT ELEVATION',41)
    a=View(ax,m,RIGHT,(222,62),1.5);wh(ax,a,'38',None);lbl(ax,a,'RIGHT ELEVATION',41)
    finish(fig,'07_cuvette_access_insert',pdf)
    # 08 cuvette cap
    m=load('outer','cuvette_cap.stl');fig,ax=base('Removable cuvette cap',8,'43.3 × 43.3 × 28 mm','cuvette_cap.stl','Inner cavity: 39.3 × 39.3   |   Wall thickness: 2; closed-end thickness: 2.\nShown in print orientation (open end up); inverted over the insert in service.','3:2')
    a=View(ax,m,TOP,(74,139),1.35);wh(ax,a,'43.3','43.3');lbl(ax,a,'OPEN-END PLAN',98)
    dimh(ax,a.local((2,41.3)),a.local((41.3,41.3)),a.local((0,29))[1],'39.3 SQ')
    leader(ax,a.local((1,35)),(33,177),'2 wall',align='right',bend=(39,177))
    b=iso(ax,m,(222,141),74);lbl(ax,b,'ISOMETRIC (NTS)',96)
    a=View(ax,m,FRONT,(74,62),1.35);wh(ax,a,'43.3','28');lbl(ax,a,'FRONT ELEVATION',31)
    a=View(ax,m,RIGHT,(222,62),1.35);wh(ax,a,'43.3',None);lbl(ax,a,'RIGHT ELEVATION',31)
    # Show true model scale in report footer, use 1.35:1 not 3:2.
    for t in ax.texts:
        if 'Orthographic scale at A4: 3:2' in t.get_text():t.set_text(t.get_text().replace('3:2','1.35:1'))
    finish(fig,'08_cuvette_cap',pdf)
print('Finished',len(list(OUT.glob('*.png'))),'drawing sheets')
