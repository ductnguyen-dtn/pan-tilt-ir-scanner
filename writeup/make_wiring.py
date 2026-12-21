import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
fig,ax=plt.subplots(figsize=(11,6.5));ax.set_xlim(0,11);ax.set_ylim(0,7);ax.axis('off')
ax.add_patch(Rectangle((0.4,1.2),2.8,4.6,fill=False,lw=2));ax.text(1.8,5.55,"Arduino Uno",ha='center',va='top',fontsize=11)
pins={"D9":5.0,"D10":4.3,"A0":3.6,"5V":2.5,"GND":1.8}
for k,y in pins.items():
    ax.text(3.1,y+0.12,k,ha='right',fontsize=10);ax.plot([3.2,3.6],[y,y],'k',lw=1.5)
RX=4.3   # 5V riser x (right of the signal stubs so nothing overlaps the pin stubs)
ax.plot([3.6,RX],[2.5,2.5],'r',lw=2);ax.plot([RX,RX],[2.5,6.3],'r',lw=2);ax.plot([RX,9.9],[6.3,6.3],'r',lw=2)
ax.plot([3.6,4.0],[1.8,1.8],'k',lw=2);ax.plot([4.0,4.0],[0.6,1.8],'k',lw=2);ax.plot([4.0,9.9],[0.6,0.6],'k',lw=2)
ax.text(9.95,6.3,"5V rail",color='r',va='center',fontsize=9);ax.text(9.95,0.6,"GND rail",va='center',fontsize=9)
X=7.0
comp=[("Pan servo\n(Vigor VS-2)",4.55,5.0),("Tilt servo\n(Vigor VS-2A)",3.15,4.3),("Sharp GP2Y0A02\nIR sensor",1.75,3.6)]
for i,(name,yb,ysig) in enumerate(comp):
    ax.add_patch(Rectangle((X,yb),2.2,1.05,fill=False,lw=2));ax.text(X+1.35,yb+0.52,name,ha='center',va='center',fontsize=10)
    ys,y5,yg=yb+0.85,yb+0.52,yb+0.19
    for y,c,t in [(ys,'b',"sig"),(y5,'r',"5V"),(yg,'k',"GND")]:
        ax.plot([X-0.4,X],[y,y],c,lw=1.8);ax.text(X+0.05,y,t,fontsize=7,va='center')
    sx=3.8+0.15*i          # signal jogs
    ax.plot([3.6,sx+0.0],[ysig,ysig],'b',lw=1.8)
    jx=5.0+0.35*i
    ax.plot([sx,jx],[ysig,ysig],'b',lw=1.8);ax.plot([jx,jx],[ysig,ys],'b',lw=1.8);ax.plot([jx,X-0.4],[ys,ys],'b',lw=1.8)
    vx=5.8+0.35*i
    ax.plot([vx,vx],[6.3,y5],'r',lw=1.8);ax.plot([vx,X-0.4],[y5,y5],'r',lw=1.8);ax.plot(vx,6.3,'ro',ms=4)
    gx=X-0.4-0.15*(i+1)
    ax.plot([gx,gx],[0.6,yg],'k',lw=1.8);ax.plot([gx,X-0.4],[yg,yg],'k',lw=1.8);ax.plot(gx,0.6,'ko',ms=4)
ax.text(5.5,6.75,"Wiring diagram (block level)",ha='center',fontsize=14)
ax.text(5.5,0.15,"Blue = signal, red = 5V, black = GND. Crossing wires without a dot are not connected. All GNDs common.",ha='center',fontsize=9)
plt.savefig('writeup/wiring_diagram.png',dpi=150,bbox_inches='tight')
