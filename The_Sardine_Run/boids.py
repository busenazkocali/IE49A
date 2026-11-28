"""Two-dimensional Boids model and reproducible experiment runner."""
import csv
from dataclasses import dataclass, replace
from pathlib import Path
import numpy as np

OUT = Path(__file__).resolve().parent / "results"
SEEDS = range(41, 51)
STEPS = 500
TAIL = slice(375, None)

@dataclass(frozen=True)
class Config:
    n: int = 50
    radius: float = 22
    safety: float = 3
    separation: float = 32
    alignment: float = 1.5
    cohesion: float = 9
    box: float = 100
    dt: float = .1
    max_speed: float = 12
    max_accel: float = 25

BASE = Config()
CASES = {
    "E1 baseline": BASE,
    "E2 separation": replace(BASE, alignment=0, cohesion=0),
    "E3 alignment": replace(BASE, separation=0, cohesion=0),
    "E4 cohesion": replace(BASE, separation=0, alignment=0),
    **{f"E5 N={n}": replace(BASE, n=n) for n in (20, 50, 100, 200)},
    **{f"E6 R={r}": replace(BASE, radius=r) for r in (8, 14, 22, 32, 44)},
}

def initial(cfg, seed):
    position_rng, heading_rng = [np.random.default_rng(s) for s in
                                 np.random.SeedSequence(seed).spawn(2)]
    x = position_rng.uniform(0, cfg.box, (cfg.n, 2))
    theta = heading_rng.uniform(0, 2 * np.pi, cfg.n)
    v = 8 * np.column_stack((np.cos(theta), np.sin(theta)))
    return x, v

def geometry(x, box):
    delta = x[None, :, :] - x[:, None, :]
    delta -= box * np.rint(delta / box)
    dist = np.linalg.norm(delta, axis=2)
    np.fill_diagonal(dist, np.inf)
    return delta, dist

def limited(vectors, cap):
    norm = np.linalg.norm(vectors, axis=1, keepdims=True)
    return vectors * (cap / np.maximum(norm, cap))

BIRD_RADIUS = 15
BIRD_STRENGTH = 55
BIRD_SPEED = 18
BIRD_SINK = 0.35

def bird_position(time, box):
    """The seabird's projected position over a repeating diagonal flight path."""
    return (np.array([-10, 27]) + time * np.array([BIRD_SPEED, BIRD_SPEED * BIRD_SINK])) % box

def bird_avoidance(x, bird, box):
    away = x - bird
    away -= box * np.rint(away / box)
    distance = np.linalg.norm(away, axis=1)
    heading = away / np.maximum(distance[:, None], 1e-12)
    heading[distance <= 1e-12] = (0, 1)
    strength = np.maximum(0, 1 - distance / BIRD_RADIUS)
    return BIRD_STRENGTH * strength[:, None] * heading

def advance(x, v, cfg, delta, dist, bird=None):
    visible = (dist < cfg.radius).astype(float)
    counts = np.maximum(visible.sum(axis=1), 1)[:, None]
    alignment = (visible @ v - visible.sum(axis=1)[:, None] * v) / counts
    cohesion = (visible[:, :, None] * delta).sum(axis=1) / (counts * cfg.radius)
    close = dist < cfg.safety
    unit = delta / np.maximum(dist[:, :, None], 1e-12)
    # Give exactly overlapping agents opposite, deterministic directions.
    i, j = np.where((dist <= 1e-12) & close)
    unit[i, j, 0] = np.sign(j - i)
    scale = 1 - np.minimum(dist, cfg.safety) / cfg.safety
    separation = -(unit * scale[:, :, None]).sum(axis=1)
    steer = cfg.separation * separation + cfg.alignment * alignment + cfg.cohesion * cohesion
    if bird is not None:
        steer += bird_avoidance(x, bird, cfg.box)
    v = limited(v + cfg.dt * limited(steer, cfg.max_accel), cfg.max_speed)
    return (x + cfg.dt * v) % cfg.box, v

def measures(v, dist, cfg):
    speed = np.linalg.norm(v, axis=1, keepdims=True)
    headings = np.divide(v, speed, out=np.zeros_like(v), where=speed > 1e-12)
    polarisation = np.linalg.norm(headings.mean(axis=0))
    nearest = dist.min(axis=1).mean()
    unsafe = (dist < cfg.safety).any(axis=1).mean()
    return polarisation, nearest, unsafe

def simulate(cfg, seed, bird_window=None):
    x, v = initial(cfg, seed)
    positions, velocities, metrics = [], [], []
    for step in range(STEPS):
        delta, dist = geometry(x, cfg.box)
        metrics.append(measures(v, dist, cfg))
        if seed == SEEDS.start:
            positions.append(x)
            velocities.append(v)
        if step < STEPS - 1:
            time = step * cfg.dt
            active = bird_window is not None and bird_window[0] <= time < bird_window[1]
            bird = bird_position(time - bird_window[0], cfg.box) if active else None
            x, v = advance(x, v, cfg, delta, dist, bird)
    return np.array(metrics), np.array(positions), np.array(velocities)

def run():
    OUT.mkdir(exist_ok=True)
    computed = {}
    with (OUT / "per_seed.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["condition", "seed", "population", "radius", "polarisation",
                         "nearest_neighbour", "unsafe_share"])
        for label, cfg in CASES.items():
            if cfg not in computed:
                computed[cfg] = [simulate(cfg, seed) for seed in SEEDS]
            runs = computed[cfg]
            series = np.stack([run[0] for run in runs])
            tag = label.replace(" ", "_").replace("=", "")
            np.savez_compressed(OUT / f"{tag}.npz", series=series,
                                positions=runs[0][1], velocities=runs[0][2])
            for seed, values in zip(SEEDS, series[:, TAIL].mean(axis=1)):
                writer.writerow([label, seed, cfg.n, cfg.radius, *values])
            print(label, np.round(series[:, TAIL].mean(axis=1).mean(axis=0), 3), flush=True)

if __name__ == "__main__":
    run()
