import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch
from pathlib import Path
r=Path(__file__).resolve().parents[1]; fig,ax=plt.subplots(figsize=(10,3.7)); ax.set(xlim=(0,10),ylim=(0,3.7)); ax.axis('off');
ax.add_patch(FancyBboxPatch((.12,1.26),6.05,2.25,boxstyle='round,pad=.03',fc='#f1f5f6',ec='#17465b',lw=1.4)); ax.text(.28,3.31,'OPAQUE OPTICAL CHAMBER',fontsize=11,weight='bold',color='#17465b');
def box(x,y,w,h,t,fc='#e0eaf0',ec='#17465b',fs=11):
 ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.035',fc=fc,ec=ec,lw=1.1)); ax.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=fs,color='#243342')
def arrow(x1,y1,x2,y2,c='#17465b',ls='-'):
 ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle='-|>',mutation_scale=13,lw=1.5,color=c,linestyle=ls))
box(.35,1.85,1.15,.78,'White LED\n220 Ω',fc='#f8e9b3'); box(2.05,1.65,1.35,1.15,'Removable\ncuvette',fc='#fff6dc'); ax.add_patch(Rectangle((2.12,1.72),1.21,.35,fc='#e4ac48',alpha=.35,ec='none')); box(4.35,1.85,1.48,.78,'AS7343\nfilter array'); ax.add_patch(Rectangle((3.85,1.65),.13,1.15,fc='#263747')); ax.text(3.91,1.48,'Slit',ha='center',fontsize=9); arrow(1.52,2.24,2.01,2.24,'#b37c17'); arrow(3.43,2.24,4.32,2.24,'#b37c17'); ax.text(2.75,2.99,'Transmission path',ha='center',fontsize=10,color='#7f5314');
box(6.65,1.85,1.52,.78,'Arduino Nano\nv1 inference'); arrow(5.87,2.24,6.62,2.24); ax.text(6.22,2.49,'I²C',ha='center',fontsize=9); box(8.66,2.43,1.13,.68,'OLED\nresult',fs=10); box(8.66,1.28,1.13,.68,'USB\nserial log',fs=10); arrow(8.2,2.28,8.63,2.72); arrow(8.2,2.11,8.63,1.63); ax.text(5.1,.88,'Water blank → absorbance → shape classification → concentration estimate → quality flag',ha='center',fontsize=11,color='#17465b'); ax.text(5.1,.32,'Functional schematic; geometry is not to scale. Wiring pinout is in Appendix A.',ha='center',fontsize=9,color='#52616d'); fig.savefig(r/'hardware/optical_system.png',dpi=240,bbox_inches='tight',facecolor='white'); fig.savefig(r/'hardware/optical_system.svg',bbox_inches='tight',facecolor='white'); plt.close(fig)
