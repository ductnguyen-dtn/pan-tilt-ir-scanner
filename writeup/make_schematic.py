import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Arc

fig, ax = plt.subplots(figsize=(11, 7.5))
ax.set_xlim(0, 11); ax.set_ylim(0, 7.5); ax.axis('off')
K = dict(color='k', lw=1.6, solid_capstyle='butt')

def line(xs, ys, **kw):
    ax.plot(xs, ys, **{**K, **kw})
def dot(x, y): ax.plot(x, y, 'ko', ms=5)
def ground(x, y):            # ground symbol hanging below (x, y)
    line([x, x], [y, y-0.25])
    for i, w in enumerate([0.32, 0.20, 0.08]):
        line([x-w, x+w], [y-0.25-0.09*i, y-0.25-0.09*i])
def vcc(x, y, label="+5 V"):
    line([x, x], [y, y+0.25])
    line([x-0.2, x+0.2], [y+0.25, y+0.25])
    ax.text(x, y+0.35, label, ha='center', fontsize=10)

# Arduino
ax.add_patch(Rectangle((0.4, 1.4), 2.4, 4.6, fill=False, lw=2))
ax.text(1.6, 5.7, "Arduino Uno", ha='center', va='top', fontsize=12, weight='normal')
pins = {"D9": 5.0, "D10": 4.2, "A0": 3.4, "5V": 2.6, "GND": 1.9}
for name, y in pins.items():
    ax.text(2.7, y+0.1, name, ha='right', fontsize=10)
    if name not in ("5V", "GND"): pass
    else: pass

# rails
RAIL5, RAILG = 6.55, 0.45
line([2.8, 3.9], [pins["5V"], pins["5V"]]); line([3.9, 3.9], [pins["5V"], RAIL5]); line([3.9, 9.9], [RAIL5, RAIL5])
vcc(9.9, RAIL5)
line([2.8, 4.2], [pins["GND"], pins["GND"]]); line([4.2, 4.2], [pins["GND"], RAILG]); line([4.2, 9.9], [RAILG, RAILG])
ground(9.9, RAILG)
ax.text(4.0, RAIL5+0.12, "+5 V rail", fontsize=9)
ax.text(4.3, RAILG+0.12, "GND rail", fontsize=9)

def device(x, ytop, title, sub, pin_names, sig_from_y, sigx):
    h = 1.3
    ax.add_patch(Rectangle((x, ytop-h), 2.3, h, fill=False, lw=2))
    ax.text(x+1.5, ytop-0.32, title, ha='center', fontsize=10)
    ax.text(x+1.5, ytop-0.62, sub, ha='center', fontsize=8)
    ys = [ytop-0.30, ytop-0.65, ytop-1.0]      # signal, +5V, GND
    for nm, y in zip(pin_names, ys):
        line([x-0.4, x], [y, y]); ax.text(x+0.07, y, nm, fontsize=8, va='center')
    # signal wire from Arduino pin (stub ends at 3.3), jog at sigx
    line([2.8, sigx], [sig_from_y, sig_from_y]); line([sigx, sigx], [sig_from_y, ys[0]]); line([sigx, x-0.4], [ys[0], ys[0]])
    return ys

def tie(ys, vx, gx):
    line([vx, vx], [RAIL5, ys[1]]); line([vx, VX_END[0]], [ys[1], ys[1]]); dot(vx, RAIL5)
    line([gx, gx], [RAILG, ys[2]]); line([gx, VX_END[0]], [ys[2], ys[2]]); dot(gx, RAILG)

X = 7.2; VX_END = [X-0.4]
ys1 = device(X, 5.75, "Pan servo", "Vigor VS-2", ["sig", "+5V", "GND"], pins["D9"], 4.5)
tie(ys1, 5.3, 5.0)
ys2 = device(X, 4.0, "Tilt servo", "Vigor VS-2A", ["sig", "+5V", "GND"], pins["D10"], 4.85)
tie(ys2, 5.6, 5.3)
ys3 = device(X, 2.3, "IR sensor", "Sharp GP2Y0A02YK0F", ["Vo", "Vcc", "GND"], pins["A0"], 5.15)
tie(ys3, 5.9, 5.6)
# tidy: GND drops cross signal wires without dots (crossings are not connections)

# capacitor C1 across sensor supply (electrolytic symbol), placed right of the sensor
cx = 10.1
line([cx, cx], [RAIL5, 3.55+0.0], color='k'); line([cx, cx], [RAILG, 3.0])
line([cx-0.28, cx+0.28], [3.55, 3.55])                       # straight (+) plate
ax.add_patch(Arc((cx, 3.15), 0.56, 0.36, theta1=200, theta2=340, lw=1.6))   # curved (-) plate
ax.text(cx-0.4, 3.62, "+", fontsize=11)
ax.text(cx+0.42, 3.3, "C1\n10 µF", fontsize=9, va='center')
dot(cx, RAIL5); dot(cx, RAILG)
line([9.9, cx], [RAIL5, RAIL5]); line([9.9, cx], [RAILG, RAILG])

ax.text(5.5, 7.25, "MP2 scanner: circuit schematic", ha='center', fontsize=14)
ax.text(5.5, -0.25, "Wires that cross without a dot are not connected. C1 was added late in the project. Servos and sensor are powered from the Arduino 5 V pin.", ha='center', fontsize=8.5)
plt.savefig('writeup/wiring_diagram.png', dpi=160, bbox_inches='tight')
