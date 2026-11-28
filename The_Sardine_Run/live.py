"""Interactive sardine-school viewer. Launch with python live.py."""
from dataclasses import replace

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.collections import PolyCollection
from matplotlib.colors import ListedColormap
from matplotlib.widgets import Button, Slider
import numpy as np

from boids import BASE, BIRD_RADIUS, advance, bird_position, geometry, initial, measures


BG = "#071724"
PANEL = "#112737"
INK = "#e6f4f5"
MUTED = "#a2bac6"
ACCENT = "#62dfc3"
WARN = "#ffad8e"

# Layered side profile, facing right. Coordinates are in world units.
TAIL = np.array([[-1.4, 0], [-2.5, .72], [-2.29, .08], [-2.52, -.63], [-1.37, -.15]])
FIN = np.array([[-.92, .43], [-.42, .94], [.16, .45], [.71, -.15],
                [.04, -.68], [-.33, -.40], [-.96, -.35]])
BODY = np.array([[-1.78, .09], [-1.29, .31], [-.73, .50], [-.10, .55], [.59, .48],
                 [1.18, .32], [1.59, .12], [1.73, -.04], [1.46, -.20],
                 [1.01, -.34], [.38, -.44], [-.30, -.45], [-.93, -.32], [-1.45, -.19]])
BELLY = np.array([[-1.65, -.04], [-.91, .10], [-.24, .14], [.53, .09], [1.54, .08],
                  [1.69, -.04], [1.39, -.22], [.88, -.36], [.25, -.43],
                  [-.38, -.40], [-.98, -.28], [-1.52, -.14]])
STRIPE = np.array([[-1.36, -.025], [-.52, .10], [.16, .15], [.81, .13], [1.10, .09],
                   [.85, .035], [.26, .039], [-.39, .013], [-.98, -.046]])
EYE = np.array([1.23, .103]) + .122 * np.column_stack(
    (np.cos(np.linspace(0, 2*np.pi, 12, endpoint=False)),
     np.sin(np.linspace(0, 2*np.pi, 12, endpoint=False)))
)
PUPIL = (EYE - [1.23, .103]) * .56 + [1.25, .107]
BIRD = np.array([[-1.7, -.25], [-.18, .05], [-.52, .50], [-2.35, 1.10], [-3., 1.01],
                 [-1.85, 1.59], [-.13, 1.14], [.43, .25], [1.26, .08], [1.62, -.04],
                 [.40, -.23], [-.06, -1.12], [-1.83, -1.58], [-3., -1.02],
                 [-2.34, -1.10], [-.44, -.50], [-.18, -.05]]) * 1.25


class SchoolViewer:
    def __init__(self):
        self.figure = plt.figure(figsize=(12.4, 8), facecolor=BG)
        self.figure.canvas.manager.set_window_title("The Sardine Run")
        self.axes = self.figure.add_axes([.042, .105, .665, .775], facecolor=BG)
        self.axes.set(xlim=(0, BASE.box), ylim=(0, BASE.box), aspect="equal")
        self.axes.set_axis_off()
        self.controls = {}
        self.playing = True
        self.fish_layers = []
        self.time = 0
        self.bird_time = 0
        self.bird_active = False
        self.build_water()
        self.build_controls()
        self.reset()
        self.animation = FuncAnimation(self.figure, self.frame, interval=32,
                                       cache_frame_data=False)

    def build_water(self):
        gx, gy = np.meshgrid(np.linspace(0, 1, 240), np.linspace(0, 1, 240))
        beams = np.sin((gx + .23 * gy) * 33) ** 10
        light = np.clip(.40 * gy + .23 * beams * gy**4 +
                        .19 * np.exp(-((gx-.30)**2 + (gy-.90)**2)*7), 0, 1)
        sea = ListedColormap(np.linspace([.02, .08, .14], [.08, .32, .41], 256))
        self.axes.imshow(light, extent=(0, BASE.box, 0, BASE.box), origin="lower",
                         cmap=sea, vmin=0, vmax=1, zorder=0)
        rng = np.random.default_rng(98)
        self.axes.scatter(*rng.uniform(1, 99, (2, 68)), s=rng.uniform(.1, 2, 68),
                          c="#a5e6da", alpha=.23, zorder=1)
        self.rings = [plt.Circle((0, 0), BIRD_RADIUS, fill=False, linestyle="--",
                                 linewidth=.9, color=WARN, alpha=.62, visible=False,
                                 zorder=6) for _ in range(9)]
        self.birds = [plt.Polygon(BIRD, closed=True, facecolor="#ffdc9c",
                                  edgecolor="#fff4d5", linewidth=.45, visible=False,
                                  zorder=7) for _ in range(9)]
        for ring, bird in zip(self.rings, self.birds):
            self.axes.add_patch(ring)
            self.axes.add_patch(bird)
        self.axes.text(.024,.025, "Silver  ·  schooling     Coral  ·  inside safety radius",
                       transform=self.axes.transAxes, color=INK, fontsize=8, zorder=9,
                       bbox=dict(facecolor=BG, edgecolor="none", alpha=.84, pad=5))

    def build_controls(self):
        fig = self.figure
        self.panel = fig.add_axes([.718, .105, .253, .775], facecolor=PANEL)
        self.panel.set(xticks=[], yticks=[])
        for spine in self.panel.spines.values():
            spine.set_visible(False)
        fig.text(.101,.933,"THE SARDINE RUN",color=INK,fontsize=25, weight="bold")
        fig.text(.102,.898,"Boids schooling simulation",color=MUTED,fontsize=10)
        fig.text(.738,.835,"School controls",color=INK,fontsize=15,weight="bold")
        settings = [
            ("separation","Separation", "Steer away from nearby fish", 0, 64),
            ("alignment","Alignment", "Match neighbouring headings", 0, 4),
            ("cohesion","Cohesion", "Move toward neighbouring fish", 0, 18),
            ("radius","Perception radius", "How far each fish can sense", 4, 48),
            ("n","School size", "Changing population restarts the run", 20, 200),
        ]
        for index, (key, label, hint, low, high) in enumerate(settings):
            y = .783 - index * .089
            fig.text(.740,y,label,color=INK,fontsize=10,weight="semibold")
            fig.text(.740,y-.022,hint,color=MUTED,fontsize=8)
            slider_ax = fig.add_axes([.741,y-.053,.181,.022],facecolor=PANEL)
            widget = Slider(slider_ax, "", low, high, valinit=getattr(BASE,key),
                            valstep=1 if key=="n" else .1, color=ACCENT,
                            track_color="#2d4b5c", initcolor="#96c3c8",
                            handle_style={"facecolor":INK,"edgecolor":ACCENT,"size":7},
                            valfmt="%d" if key=="n" else "%.1f")
            widget.valtext.set(color=INK, fontsize=8)
            self.controls[key] = widget
        self.predator = self.button(.740,.304,"Predator bird: off",self.toggle_bird,width=.202)
        self.pause = self.button(.740,.248,"Pause",self.toggle)
        self.restart = self.button(.846,.248,"Reset",self.reset)
        columns = [(.740, "Polarisation"), (.825, "Nearest"), (.901, "Unsafe")]
        self.metrics = []
        for x, label in columns:
            fig.text(x,.202,label,color=MUTED,fontsize=8.6)
            self.metrics.append(fig.text(x,.174,"",color=INK,fontsize=11,weight="bold"))
        self.clock = fig.text(.740,.134,"",color=MUTED,fontsize=9)

    def button(self, x, y, text, callback, width=.096):
        button = Button(self.figure.add_axes([x,y,width,.036]),text,
                        color="#254759",hovercolor="#326c73")
        button.label.set(color=INK,fontsize=9,weight="bold")
        for spine in button.ax.spines.values():
            spine.set_visible(False)
        button.on_clicked(callback)
        return button

    def config(self):
        values = {key: int(slider.val) if key=="n" else slider.val
                  for key, slider in self.controls.items()}
        return replace(BASE, **values)

    def reset(self, _=None):
        self.x, self.v = initial(self.config(), 41)
        self.time = 0
        self.bird_time = 0
        self.angle = np.arctan2(self.v[:, 1], self.v[:, 0])
        if not self.fish_layers:
            for index in range(7):
                layer = PolyCollection([], edgecolors="none", zorder=2+index*.2)
                self.axes.add_collection(layer)
                self.fish_layers.append(layer)
        _, dist = geometry(self.x, BASE.box)
        self.draw_fish(dist, self.config())
        self.draw_bird(self.config())
        self.figure.canvas.draw_idle()

    def toggle_bird(self, _=None):
        self.bird_active = not self.bird_active
        self.predator.label.set_text("Predator bird: on" if self.bird_active else "Predator bird: off")
        self.bird_time = 0
        self.draw_bird(self.config())
        self.figure.canvas.draw_idle()

    def toggle(self, _=None):
        self.playing = not self.playing
        self.pause.label.set_text("Pause" if self.playing else "Play")

    def draw_fish(self, distances, cfg):
        moving = np.linalg.norm(self.v, axis=1) > 1e-12
        self.angle[moving] = np.arctan2(self.v[moving, 1], self.v[moving, 0])
        cosine, sine = np.cos(self.angle), np.sin(self.angle)
        unsafe = (distances < cfg.safety).any(axis=1)
        palette = [
            (TAIL,"#3a8d9c","#a86868"), (FIN,"#6ea9af","#d5807a"),
            (BODY,"#247489","#b96561"), (BELLY,"#cedfdc","#ffc1a7"),
            (STRIPE,"#96f6e5","#ffe0c9"), (EYE,"#f6f3cc","#f6f3cc"),
            (PUPIL,"#092030","#271b2b"),
        ]
        for layer, (shape, normal, warning) in zip(self.fish_layers, palette):
            sprites = np.broadcast_to(shape, (cfg.n, *shape.shape)).copy()
            if shape is TAIL:
                sprites[:,:,1] += .28 * np.sin(11*self.time+np.arange(cfg.n))[:,None] * (
                    -sprites[:,:,0]-1.3
                )
            sx, sy = sprites[:,:,0], sprites[:,:,1]
            rotated = np.stack((cosine[:,None]*sx-sine[:,None]*sy,
                                sine[:,None]*sx+cosine[:,None]*sy),axis=-1)
            layer.set_verts(self.x[:,None,:] + rotated)
            layer.set_facecolor(np.where(unsafe, warning, normal))
        p,d,u = measures(self.v,distances,cfg)
        for item, value in zip(self.metrics, (f"{p:.2f}", f"{d:.1f}", f"{u:.0%}")):
            item.set_text(value)
        self.clock.set_text(f"Time {self.time:.1f}   ·   Seed 41")

    def draw_bird(self, cfg):
        active = self.bird_active
        if active:
            point = bird_position(self.bird_time, cfg.box)
            for i, (ring, bird) in enumerate(zip(self.rings,self.birds)):
                location = point + cfg.box * np.array([i//3-1,i%3-1])
                ring.center = location
                bird.set_xy(BIRD + location)
        for artist in (*self.rings,*self.birds):
            artist.set_visible(active)

    def frame(self, _):
        cfg = self.config()
        if len(self.x) != cfg.n:
            self.reset()
        delta,dist = geometry(self.x,cfg.box)
        if self.playing:
            active = self.bird_active
            bird = bird_position(self.bird_time,cfg.box) if active else None
            self.x,self.v = advance(self.x,self.v,cfg,delta,dist,bird)
            self.time += cfg.dt
            if active:
                self.bird_time += cfg.dt
            _,dist = geometry(self.x,cfg.box)
        self.draw_fish(dist,cfg)
        self.draw_bird(cfg)


if __name__ == "__main__":
    viewer = SchoolViewer()
    plt.show()
