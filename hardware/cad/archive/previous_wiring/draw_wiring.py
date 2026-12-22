from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle
fig,ax=plt.subplots(figsize=(10,5.8));ax.set(xlim=(0,10),ylim=(0,5.8));ax.axis('off')
ax.text(5,5.45,'Electrical wiring — shared 3.3 V I²C bus',ha='center',weight='bold',fontsize=15)
# Each column is a shared net. Rows specify the pins joined to that net.
xs=[3.65,5.25,6.85,8.45]; colors=['#b91c1c','#111827','#2563eb','#a16207']; names=['3.3 V','GND','SDA','SCL']
for x,c,n in zip(xs,colors,names):
 ax.plot([x,x],[1.82,4.72],color=c,lw=2.1,zorder=1);ax.text(x,4.92,n,ha='center',color=c,weight='bold',fontsize=12)
rows=[(4.18,'Arduino Nano',['3V3','GND','A4','A5']),(3.15,'AS7343',['VIN','GND','SDA','SCL']),(2.12,'OLED',['VIN','GND','DATA','CLK'])]
for y,title,pins in rows:
 ax.add_patch(FancyBboxPatch((.35,y-.31),2.35,.62,boxstyle='round,pad=.05',fc='#e2e8f0',ec='#334155'));ax.text(1.525,y,title,ha='center',va='center',weight='bold',fontsize=12)
 for x,c,p in zip(xs,colors,pins):
  ax.add_patch(Circle((x,y),.065,fc=c,ec=c,zorder=3));ax.text(x+.13,y+.18,p,ha='left',va='center',fontsize=10,backgroundcolor='white',zorder=4)
ax.text(.4,1.39,'External illumination branch (always on)',fontsize=11,weight='bold');ax.plot([.7,1.65],[.95,.95],color=colors[0],lw=2);ax.text(.7,1.08,'3V3',fontsize=9);ax.add_patch(FancyBboxPatch((1.65,.79),1.25,.32,boxstyle='square,pad=0',fc='white',ec='#334155'));ax.text(2.275,.95,'220 Ω',ha='center',va='center',fontsize=10);ax.plot([2.9,3.6],[.95,.95],color='#111827',lw=1.7);ax.add_patch(FancyBboxPatch((3.6,.69),2.3,.52,boxstyle='round,pad=.04',fc='#fef3c7',ec='#92400e'));ax.text(4.75,.95,'White LED (A → K)',ha='center',va='center',fontsize=10);ax.plot([5.9,6.7],[.95,.95],color='#111827',lw=1.7);ax.text(6.7,.95,'GND',va='center',fontsize=10)
ax.text(.4,.25,'Each dot joins a device pin to its vertical net. A = anode; K = cathode. Check board labels before powering.',fontsize=9,color='#475569');fig.tight_layout();out=Path(__file__).parent;fig.savefig(out/'wiring.png',dpi=300,bbox_inches='tight');fig.savefig(out/'wiring.svg',bbox_inches='tight')
