#!/usr/bin/env python3
"""
Random off-road terrain world generator for Gazebo (gz sim Harmonic).

Builds a heightmap terrain from rolling fractal noise plus discrete features
whose steepness is sampled from a slope range, so the map mixes ground that is
easy to drive, hard to drive, and impossible:

    hills    rounded (elliptical gaussian) bumps
    mesas    flat-topped plateaus with steep / cliff edges
    pits     rounded holes ("digs")
    craters  flat-bottom bowls with a raised rim
    ditches  meandering trenches (trapezoid cross-section)
    ridges   meandering raised berms
    rocks    static ellipsoid obstacles
    trees    static trunk + canopy obstacles

A clear flat spawn zone is kept around the origin, and its ground height is z=0.

Outputs (in <output>/<name>/):
    <name>.sdf          world file (open with: gz sim <name>.sdf)
    heightmap.png       16-bit heightmap (terrain collision)
    terrain.obj         terrain visual mesh, same vertices as the heightmap
    terrain_color.png   slope-shaded ground colour (grass / dirt / rock / mud)
    heights.npy         elevation grid [m], row 0 = +y (north), col 0 = -x
    slope.npy           slope grid [deg]
    costmap.png         0 = flat .. 254 = max traversable slope, 255 = lethal
    occupancy.pgm/yaml  nav2-style map (lethal slope / obstacles = occupied)
    preview.png         shaded relief + traversability overlay
    metadata.json       all parameters and every generated feature

Typical use:
    ros2 run stateLattice generate_terrain --size 200 200 --hill-density 3 \
        --slope-range 5 50 --seed 7 --name offroad_7
"""

import argparse
import json
import math
import os

import numpy as np
from PIL import Image

# --------------------------------------------------------------------------
# Noise and shape helpers
# --------------------------------------------------------------------------


def _smoothstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def value_noise(shape, cells, rng, tileable=False):
    """Smooth value noise in [-1, 1] with `cells` lattice cells per axis."""
    h, w = shape
    cells = max(1, int(cells))
    n = cells if tileable else cells + 1
    lattice = rng.uniform(-1.0, 1.0, (n, n))
    ys = np.linspace(0, cells, h, endpoint=not tileable)
    xs = np.linspace(0, cells, w, endpoint=not tileable)
    y0 = np.floor(ys).astype(int)
    x0 = np.floor(xs).astype(int)
    ty = _smoothstep(ys - y0)[:, None]
    tx = _smoothstep(xs - x0)[None, :]
    if tileable:
        y0, x0 = y0 % n, x0 % n
        y1, x1 = (y0 + 1) % n, (x0 + 1) % n
    else:
        y0, x0 = np.minimum(y0, n - 1), np.minimum(x0, n - 1)
        y1, x1 = np.minimum(y0 + 1, n - 1), np.minimum(x0 + 1, n - 1)
    a = lattice[np.ix_(y0, x0)]
    b = lattice[np.ix_(y0, x1)]
    c = lattice[np.ix_(y1, x0)]
    d = lattice[np.ix_(y1, x1)]
    return (a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty


def fbm(shape, base_cells, octaves, rng, tileable=False, persistence=0.5):
    """Fractal (multi-octave) noise normalized to roughly [-1, 1]."""
    out = np.zeros(shape)
    amp, total = 1.0, 0.0
    for o in range(octaves):
        out += amp * value_noise(shape, base_cells * 2 ** o, rng, tileable)
        total += amp
        amp *= persistence
    return out / total


def plateau_profile(d, flat_half, ramp):
    """1 inside `flat_half`, smooth ramp to 0 over `ramp`. Max |d/dd| = 1.5/ramp."""
    return _smoothstep((flat_half + ramp - d) / ramp)


def polyline_distance(X, Y, pts):
    """Distance from every grid point to a polyline given as an (n, 2) array."""
    dist = np.full(X.shape, np.inf)
    for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]):
        vx, vy = bx - ax, by - ay
        L2 = vx * vx + vy * vy + 1e-12
        t = np.clip(((X - ax) * vx + (Y - ay) * vy) / L2, 0.0, 1.0)
        dist = np.minimum(dist, np.hypot(X - (ax + t * vx), Y - (ay + t * vy)))
    return dist


def random_walk(rng, start, length, step, turn_std):
    """Meandering polyline of total `length` starting at `start`."""
    n = max(2, int(length / step) + 1)
    heading = rng.uniform(0, 2 * math.pi)
    pts = [np.array(start, dtype=float)]
    for _ in range(n - 1):
        heading += rng.normal(0, turn_std)
        pts.append(pts[-1] + step * np.array([math.cos(heading), math.sin(heading)]))
    return np.array(pts)


def difficulty_label(slope_deg, caution, max_slope):
    if slope_deg < caution:
        return 'easy'
    if slope_deg < max_slope:
        return 'hard'
    return 'impassable'


# --------------------------------------------------------------------------
# Terrain generation
# --------------------------------------------------------------------------


class TerrainGenerator:

    def __init__(self, args):
        self.a = args
        self.rng = np.random.default_rng(args.seed)
        sx, sy = args.size
        # gz heightmaps must be square with (2^k + 1) pixels per side
        need = max(sx, sy) / args.resolution
        k = max(5, int(math.ceil(math.log2(max(need, 2)))))
        self.n = 2 ** k + 1
        self.sx, self.sy = sx, sy
        self.dx = sx / (self.n - 1)
        self.dy = sy / (self.n - 1)
        xs = np.linspace(-sx / 2, sx / 2, self.n)
        ys = np.linspace(sy / 2, -sy / 2, self.n)       # row 0 = +y (north)
        self.X, self.Y = np.meshgrid(xs, ys)
        self.area_ha = sx * sy / 10000.0
        self.features = []
        self.obstacles = []
        # shapes cannot be steeper than the grid can represent
        self.min_ramp = 2.0 * max(self.dx, self.dy)

    # ---- sampling helpers -------------------------------------------------
    def _count(self, density):
        return int(self.rng.poisson(density * self.area_ha))

    def _random_xy(self, margin, keep_out):
        """Random point inside the map, outside the spawn keep-out radius."""
        for _ in range(200):
            x = self.rng.uniform(-self.sx / 2 + margin, self.sx / 2 - margin)
            y = self.rng.uniform(-self.sy / 2 + margin, self.sy / 2 - margin)
            if math.hypot(x, y) > keep_out:
                return x, y
        return x, y

    def _slope(self, rng_deg):
        return float(self.rng.uniform(*rng_deg))

    def _elliptic_r(self, cx, cy, ax, ay, theta):
        c, s = math.cos(theta), math.sin(theta)
        u = (self.X - cx) * c + (self.Y - cy) * s
        v = -(self.X - cx) * s + (self.Y - cy) * c
        return u, v, np.hypot(u / ax, v / ay)

    # ---- features -------------------------------------------------------
    def add_base(self, z):
        a = self.a
        cells = max(1, int(max(self.sx, self.sy) / a.roughness_scale))
        z += a.roughness * fbm(z.shape, cells, 5, self.rng)
        # broad large-scale undulation
        z += a.undulation * fbm(z.shape, max(1, int(max(self.sx, self.sy) / 120)), 2, self.rng)

    def add_hills(self, z):
        a = self.a
        for _ in range(self._count(a.hill_density)):
            h = self.rng.uniform(*a.hill_height)
            slope = self._slope(a.slope_range)
            # gaussian max slope = h / sigma * e^-0.5
            sigma = max(h * math.exp(-0.5) / math.tan(math.radians(slope)), self.min_ramp)
            aspect = self.rng.uniform(1.0, a.max_aspect)
            theta = self.rng.uniform(0, math.pi)
            cx, cy = self._random_xy(0, a.spawn_radius + 2 * sigma)
            _, _, r = self._elliptic_r(cx, cy, sigma * aspect, sigma, theta)
            z += h * np.exp(-0.5 * r ** 2)
            self._feature('hill', cx, cy, slope, height=h, sigma=sigma,
                          aspect=aspect, yaw=theta)

    def add_mesas(self, z):
        a = self.a
        for _ in range(self._count(a.mesa_density)):
            h = self.rng.uniform(*a.mesa_height)
            slope = self._slope(a.mesa_slope)
            ramp = max(1.5 * h / math.tan(math.radians(slope)), self.min_ramp)
            radius = self.rng.uniform(*a.mesa_radius)
            aspect = self.rng.uniform(1.0, a.max_aspect)
            theta = self.rng.uniform(0, math.pi)
            cx, cy = self._random_xy(0, a.spawn_radius + radius * aspect + ramp)
            _, _, r = self._elliptic_r(cx, cy, aspect, 1.0, theta)
            # flat top a little rough
            top = 1.0 + 0.05 * fbm(z.shape, 8, 2, self.rng)
            z += h * top * plateau_profile(r, radius, ramp)
            self._feature('mesa', cx, cy, slope, height=h, radius=radius,
                          ramp=ramp, aspect=aspect, yaw=theta)

    def add_pits(self, z):
        a = self.a
        for _ in range(self._count(a.pit_density)):
            d = self.rng.uniform(*a.pit_depth)
            slope = self._slope(a.slope_range)
            sigma = max(d * math.exp(-0.5) / math.tan(math.radians(slope)), self.min_ramp)
            cx, cy = self._random_xy(0, a.spawn_radius + 2 * sigma)
            _, _, r = self._elliptic_r(cx, cy, sigma, sigma, 0.0)
            z -= d * np.exp(-0.5 * r ** 2)
            self._feature('pit', cx, cy, slope, depth=d, sigma=sigma)

    def add_craters(self, z):
        a = self.a
        for _ in range(self._count(a.crater_density)):
            d = self.rng.uniform(*a.crater_depth)
            slope = self._slope(a.slope_range)
            ramp = max(1.5 * d / math.tan(math.radians(slope)), self.min_ramp)
            radius = self.rng.uniform(*a.crater_radius)
            cx, cy = self._random_xy(0, a.spawn_radius + radius + 2 * ramp)
            r = np.hypot(self.X - cx, self.Y - cy)
            rim_h = 0.3 * d
            z -= d * plateau_profile(r, radius, ramp)
            z += rim_h * np.exp(-0.5 * ((r - radius - ramp) / max(ramp * 0.6, self.min_ramp)) ** 2)
            self._feature('crater', cx, cy, slope, depth=d, radius=radius,
                          ramp=ramp, rim=rim_h)

    def _linear_feature(self, z, kind, count, heights, widths, sign):
        a = self.a
        for _ in range(count):
            hgt = self.rng.uniform(*heights)
            slope = self._slope(a.slope_range)
            ramp = max(1.5 * hgt / math.tan(math.radians(slope)), self.min_ramp)
            half = self.rng.uniform(*widths) / 2
            length = self.rng.uniform(0.3, 0.8) * max(self.sx, self.sy)
            start = self._random_xy(0.1 * min(self.sx, self.sy), a.spawn_radius)
            pts = random_walk(self.rng, start, length, step=5.0, turn_std=0.25)
            dist = polyline_distance(self.X, self.Y, pts)
            prof = plateau_profile(dist, half, ramp)
            # keep the spawn zone free of the linear feature
            prof *= _smoothstep((np.hypot(self.X, self.Y) - a.spawn_radius) / (ramp + 5.0))
            z += sign * hgt * prof
            self._feature(kind, float(start[0]), float(start[1]), slope,
                          height=hgt, width=2 * half, ramp=ramp,
                          path=np.round(pts, 2).tolist())

    def add_ditches(self, z):
        a = self.a
        self._linear_feature(z, 'ditch', a.ditch_count, a.ditch_depth, a.ditch_width, -1)

    def add_ridges(self, z):
        a = self.a
        self._linear_feature(z, 'ridge', a.ridge_count, a.ridge_height, a.ridge_width, +1)

    def flatten_spawn(self, z):
        """Blend a flat pad at the origin and shift so spawn ground is z = 0."""
        a = self.a
        r = np.hypot(self.X, self.Y)
        w = _smoothstep((r - a.spawn_radius) / max(a.spawn_radius, 5.0))
        z0 = float(z[np.unravel_index(np.argmin(r), r.shape)])
        z[:] = z * w + z0 * (1 - w) - z0

    def _feature(self, kind, x, y, slope, **kw):
        f = {'type': kind, 'x': round(float(x), 2), 'y': round(float(y), 2),
             'design_max_slope_deg': round(slope, 1),
             'difficulty': difficulty_label(slope, self.a.caution_slope, self.a.max_slope)}
        f.update({k: (round(float(v), 3) if isinstance(v, (float, np.floating)) else v)
                  for k, v in kw.items()})
        self.features.append(f)

    # ---- obstacles (rocks, trees) ---------------------------------------
    def height_at(self, z, x, y):
        col = (x + self.sx / 2) / self.dx
        row = (self.sy / 2 - y) / self.dy
        c0 = int(np.clip(np.floor(col), 0, self.n - 2))
        r0 = int(np.clip(np.floor(row), 0, self.n - 2))
        tc, tr = col - c0, row - r0
        top = z[r0, c0] * (1 - tc) + z[r0, c0 + 1] * tc
        bot = z[r0 + 1, c0] * (1 - tc) + z[r0 + 1, c0 + 1] * tc
        return float(top * (1 - tr) + bot * tr)

    def ground_min(self, z, x, y, r):
        """Lowest ground under a disc of radius r, so objects never float on slopes."""
        ring = [(x, y)] + [(x + r * math.cos(t), y + r * math.sin(t))
                           for t in np.linspace(0, 2 * math.pi, 8, endpoint=False)]
        return min(self.height_at(z, px, py) for px, py in ring)

    def place_obstacles(self, z):
        a = self.a
        for i in range(self._count(a.rock_density)):
            x, y = self._random_xy(2.0, a.spawn_radius + 2.0)
            s = self.rng.uniform(*a.rock_size)
            radii = s / 2 * self.rng.uniform(0.6, 1.0, 3)
            radii[2] *= self.rng.uniform(0.5, 0.9)                 # flatter
            bury = 0.35 * radii[2]
            self.obstacles.append({
                'type': 'rock', 'name': f'rock_{i}', 'x': x, 'y': y,
                'z': self.ground_min(z, x, y, 0.8 * max(radii[:2])) - bury,  # bottom
                'radii': radii.tolist(), 'yaw': self.rng.uniform(0, 2 * math.pi),
                'shade': self.rng.uniform(0.35, 0.5),
                'footprint_r': float(max(radii[0], radii[1])),
                'height': float(2 * radii[2] - bury)})
        for i in range(self._count(a.tree_density)):
            x, y = self._random_xy(2.0, a.spawn_radius + 3.0)
            h = self.rng.uniform(*a.tree_height)
            trunk_r = self.rng.uniform(0.12, 0.3)
            self.obstacles.append({
                'type': 'tree', 'name': f'tree_{i}', 'x': x, 'y': y,
                'z': self.ground_min(z, x, y, trunk_r) - 0.1, 'height': h,
                'trunk_r': trunk_r, 'canopy_r': h * self.rng.uniform(0.2, 0.3),
                'footprint_r': trunk_r})

    # ---- full pipeline ---------------------------------------------------
    def generate(self):
        z = np.zeros((self.n, self.n))
        self.add_base(z)
        self.add_hills(z)
        self.add_mesas(z)
        self.add_ridges(z)
        self.add_pits(z)
        self.add_craters(z)
        self.add_ditches(z)
        self.flatten_spawn(z)
        self.place_obstacles(z)
        self.z = z
        gy, gx = np.gradient(z, self.dy, self.dx)
        self.slope = np.degrees(np.arctan(np.hypot(gx, gy)))
        return z


# --------------------------------------------------------------------------
# Output writers
# --------------------------------------------------------------------------


def _resample(grid, px):
    """Bilinear resample of a square grid to px x px."""
    n = grid.shape[0]
    t = np.linspace(0, n - 1, px)
    i0 = np.clip(np.floor(t).astype(int), 0, n - 2)
    f = t - i0
    rows = grid[i0] * (1 - f)[:, None] + grid[i0 + 1] * f[:, None]
    return rows[:, i0] * (1 - f)[None, :] + rows[:, i0 + 1] * f[None, :]


def write_terrain_texture(out_dir, gen, px):
    """Colour map over the whole terrain: grass on flats, dirt on slopes, rock on steep."""
    a = gen.a
    rng = np.random.default_rng(a.seed + 1)
    slope = _resample(gen.slope, px)
    z = _resample(gen.z, px)
    # local hollows (pits / ditches) relative to a blurred surface -> mud
    hollow = _resample(gen.z - _box_blur(gen.z, max(2, int(6.0 / gen.dx))), px)
    patch = fbm((px, px), max(4, px // 128), 3, rng)          # large colour patches
    grain = fbm((px, px), max(16, px // 8), 3, rng)           # fine detail
    jitter = 4.0 * patch

    grass = np.array([78, 98, 46]) + 18 * patch[..., None] * np.array([1.0, 1.2, 0.5])
    dry = np.array([128, 122, 72])
    dirt = np.array([116, 92, 64])
    rock = np.array([118, 114, 108])
    mud = np.array([74, 60, 44])

    w_dry = _smoothstep((patch - 0.15) / 0.5)[..., None] * 0.6
    col = grass * (1 - w_dry) + dry * w_dry
    w_dirt = _smoothstep((slope + jitter - a.caution_slope + 5) / 10)[..., None]
    col = col * (1 - w_dirt) + dirt * w_dirt
    w_rock = _smoothstep((slope + jitter - a.max_slope + 3) / 8)[..., None]
    col = col * (1 - w_rock) + rock * w_rock
    w_mud = _smoothstep((-hollow - 0.3) / 0.6)[..., None] * 0.8
    col = col * (1 - w_mud) + mud * w_mud
    # subtle darkening with altitude variation and fine grain
    span = max(float(z.max() - z.min()), 1e-3)
    col *= (0.92 + 0.08 * (z - z.min()) / span)[..., None]
    col *= (1.0 + 0.10 * grain)[..., None]
    Image.fromarray(np.clip(col, 0, 255).astype(np.uint8), 'RGB').save(
        os.path.join(out_dir, 'terrain_color.png'))


def _box_blur(z, k):
    """Separable box blur with edge clamping (k = half width in cells)."""
    out = z
    for axis in (0, 1):
        pad = [(0, 0), (0, 0)]
        pad[axis] = (k, k)
        zp = np.pad(out, pad, mode='edge')
        c = np.cumsum(zp, axis=axis)
        c = np.insert(c, 0, 0, axis=axis)
        hi = np.take(c, np.arange(2 * k + 1, c.shape[axis]), axis=axis)
        lo = np.take(c, np.arange(0, c.shape[axis] - 2 * k - 1), axis=axis)
        out = (hi - lo) / (2 * k + 1)
    return out


def write_terrain_mesh(path, gen, zmin):
    """
    Terrain visual as an OBJ with the exact heightmap vertices.

    Vertex z is relative to zmin, matching the collision heightmap (which spans
    0..span) under the same model pose. UV covers the whole map once.
    """
    n = gen.n
    gy, gx = np.gradient(gen.z, gen.dy, gen.dx)
    nrm = np.stack([-gx, -gy, np.ones_like(gx)], axis=-1)
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
    u = (gen.X + gen.sx / 2) / gen.sx
    v = (gen.Y + gen.sy / 2) / gen.sy
    idx = np.arange(n * n).reshape(n, n) + 1                  # OBJ is 1-based
    a, b = idx[:-1, :-1].ravel(), idx[1:, :-1].ravel()        # top-left, bottom-left
    c, d = idx[1:, 1:].ravel(), idx[:-1, 1:].ravel()          # bottom-right, top-right
    tris = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])  # CCW from +z
    with open(path, 'w') as f:
        f.write('# terrain mesh generated by stateLattice terrain_generator.py\n')
        f.write('mtllib terrain.mtl\nusemtl terrain\n')
        np.savetxt(f, np.c_[gen.X.ravel(), gen.Y.ravel(), (gen.z - zmin).ravel()],
                   fmt='v %.3f %.3f %.4f')
        np.savetxt(f, np.c_[u.ravel(), v.ravel()], fmt='vt %.6f %.6f')
        np.savetxt(f, nrm.reshape(-1, 3), fmt='vn %.4f %.4f %.4f')
        np.savetxt(f, np.repeat(tris, 3, axis=1), fmt='f %d/%d/%d %d/%d/%d %d/%d/%d')
    with open(os.path.join(os.path.dirname(path), 'terrain.mtl'), 'w') as f:
        f.write('newmtl terrain\nKa 1 1 1\nKd 1 1 1\nKs 0 0 0\nNs 1\n'
                'map_Kd terrain_color.png\n')


def _matte(r, g, b):
    """SDF material that renders matte with ogre2 PBS (no gloss)."""
    return f"""<material>
            <ambient>{r:.2f} {g:.2f} {b:.2f} 1</ambient>
            <diffuse>{r:.2f} {g:.2f} {b:.2f} 1</diffuse>
            <specular>0 0 0 1</specular>
            <pbr><metal><roughness>1.0</roughness><metalness>0.0</metalness></metal></pbr>
          </material>"""


def write_heightmap(path, z):
    zmin, zmax = float(z.min()), float(z.max())
    span = max(zmax - zmin, 1e-3)
    img16 = np.round((z - zmin) / span * 65535).astype(np.uint16)
    Image.fromarray(img16).save(path)
    return zmin, span


def write_maps(out_dir, gen):
    a = gen.a
    slope = gen.slope
    # cost: linear in slope up to max_slope, lethal beyond
    cost = np.clip(slope / a.max_slope * 254, 0, 254)
    lethal = slope >= a.max_slope
    for ob in gen.obstacles:
        if ob['type'] == 'rock' and ob['height'] < a.clearance:
            continue                                          # drive-over rock
        r = ob['footprint_r'] + a.inflation
        lethal |= np.hypot(gen.X - ob['x'], gen.Y - ob['y']) <= r
    cost[lethal] = 255
    Image.fromarray(cost.astype(np.uint8)).save(os.path.join(out_dir, 'costmap.png'))

    occ = np.full(cost.shape, 254, np.uint8)                  # free
    occ[cost >= 254 * a.caution_slope / a.max_slope] = 205    # caution -> unknown
    occ[lethal] = 0                                           # occupied
    Image.fromarray(occ).save(os.path.join(out_dir, 'occupancy.pgm'))
    with open(os.path.join(out_dir, 'occupancy.yaml'), 'w') as f:
        f.write('image: occupancy.pgm\n'
                'mode: trinary\n'
                f'resolution: {gen.dx:.6f}\n'
                f'origin: [{-gen.sx / 2:.3f}, {-gen.sy / 2:.3f}, 0.0]\n'
                'negate: 0\noccupied_thresh: 0.65\nfree_thresh: 0.25\n')
    np.save(os.path.join(out_dir, 'heights.npy'), gen.z.astype(np.float32))
    np.save(os.path.join(out_dir, 'slope.npy'), slope.astype(np.float32))

    # preview: hillshade tinted by traversability
    gy, gx = np.gradient(gen.z, gen.dy, gen.dx)
    az, alt = math.radians(315), math.radians(45)
    shade = (math.sin(alt) + math.cos(alt) * (gx * -math.sin(az) + gy * math.cos(az))
             ) / np.sqrt(1 + gx ** 2 + gy ** 2)
    shade = np.clip(shade, 0, 1)[..., None]
    col = np.empty(cost.shape + (3,))
    col[...] = (90, 170, 80)                                   # easy
    col[slope >= a.caution_slope] = (225, 190, 60)             # hard
    col[slope >= a.max_slope] = (200, 60, 50)                  # impassable slope
    col[lethal & (slope < a.max_slope)] = (40, 40, 40)         # obstacle
    img = col * (0.35 + 0.65 * shade)
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(
        os.path.join(out_dir, 'preview.png'))
    hard = (slope >= a.caution_slope) & (slope < a.max_slope)
    return {
        'easy_pct': round(100 * float(np.mean(slope < a.caution_slope)), 1),
        'hard_pct': round(100 * float(np.mean(hard)), 1),
        'impassable_pct': round(100 * float(np.mean(lethal)), 1),
    }


def _rock_sdf(ob):
    rx, ry, rz = ob['radii']
    shade = ob['shade']
    return f"""
    <model name="{ob['name']}">
      <static>true</static>
      <pose>{ob['x']:.3f} {ob['y']:.3f} {ob['z'] + rz:.3f} 0 0 {ob['yaw']:.3f}</pose>
      <link name="link">
        <collision name="collision">
          <geometry><ellipsoid><radii>{rx:.3f} {ry:.3f} {rz:.3f}</radii></ellipsoid></geometry>
        </collision>
        <visual name="visual">
          <geometry><ellipsoid><radii>{rx:.3f} {ry:.3f} {rz:.3f}</radii></ellipsoid></geometry>
          {_matte(shade, shade, shade - 0.03)}
        </visual>
      </link>
    </model>"""


def _tree_sdf(ob):
    h, tr, cr = ob['height'], ob['trunk_r'], ob['canopy_r']
    trunk_h = h - cr
    return f"""
    <model name="{ob['name']}">
      <static>true</static>
      <pose>{ob['x']:.3f} {ob['y']:.3f} {ob['z']:.3f} 0 0 0</pose>
      <link name="link">
        <collision name="trunk_collision">
          <pose>0 0 {trunk_h / 2:.3f} 0 0 0</pose>
          <geometry>
            <cylinder><radius>{tr:.3f}</radius><length>{trunk_h:.3f}</length></cylinder>
          </geometry>
        </collision>
        <visual name="trunk">
          <pose>0 0 {trunk_h / 2:.3f} 0 0 0</pose>
          <geometry>
            <cylinder><radius>{tr:.3f}</radius><length>{trunk_h:.3f}</length></cylinder>
          </geometry>
          {_matte(0.35, 0.24, 0.14)}
        </visual>
        <visual name="canopy">
          <pose>0 0 {trunk_h:.3f} 0 0 0</pose>
          <geometry><sphere><radius>{cr:.3f}</radius></sphere></geometry>
          {_matte(0.15, 0.35, 0.12)}
        </visual>
      </link>
    </model>"""


def write_world(out_dir, gen, zmin, span, center=(0.0, 0.0), note=None, grid=True):
    """`center` = world xy of the terrain grid's centre; `note` replaces the header text;
    `grid=False` hides the GUI's reference grid."""
    a = gen.a
    name = a.name
    z_hi = zmin + span
    obstacles = ''.join(_rock_sdf(o) if o['type'] == 'rock' else _tree_sdf(o)
                        for o in gen.obstacles)
    if note is None:
        note = (f'Generated by stateLattice terrain_generator.py (seed {a.seed}).\n'
                f'     Spawn zone: flat, radius {a.spawn_radius} m at the origin, ground z = 0.')
    sdf = f"""<?xml version="1.0"?>
<!-- {note}
     Terrain height range: {zmin:.2f} .. {z_hi:.2f} m -->
<sdf version="1.9">
  <world name="{name}">
    <physics name="1ms" type="ignored">
      <max_step_size>0.001</max_step_size>
      <real_time_factor>1.0</real_time_factor>
    </physics>
    <plugin filename="gz-sim-physics-system" name="gz::sim::systems::Physics"/>
    <plugin filename="gz-sim-user-commands-system" name="gz::sim::systems::UserCommands"/>
    <plugin filename="gz-sim-scene-broadcaster-system"
            name="gz::sim::systems::SceneBroadcaster"/>
    <plugin filename="gz-sim-sensors-system" name="gz::sim::systems::Sensors">
      <render_engine>ogre2</render_engine>
    </plugin>
    <plugin filename="gz-sim-imu-system" name="gz::sim::systems::Imu"/>

    <gravity>0 0 -9.81</gravity>
    <scene>
      <ambient>0.6 0.6 0.6 1</ambient>
      <background>0.7 0.8 0.95 1</background>
      <shadows>true</shadows>{'' if grid else chr(10) + '      <grid>false</grid>'}
    </scene>

    <light type="directional" name="sun">
      <cast_shadows>true</cast_shadows>
      <pose>0 0 100 0 0 0</pose>
      <diffuse>0.9 0.9 0.85 1</diffuse>
      <specular>0.2 0.2 0.2 1</specular>
      <direction>-0.5 0.3 -0.8</direction>
    </light>

    <!-- Collision: heightmap spanning 0..span. Visual: OBJ mesh with the same
         vertices (gz's heightmap visual renders glossy and is not placed
         consistently with physics). The model pose shifts both so the spawn
         ground is z = 0 (gz physics ignores <heightmap><pos>). -->
    <model name="terrain">
      <static>true</static>
      <pose>{center[0]:g} {center[1]:g} {zmin:.4f} 0 0 0</pose>
      <link name="link">
        <collision name="collision">
          <geometry>
            <heightmap>
              <uri>heightmap.png</uri>
              <size>{gen.sx:.3f} {gen.sy:.3f} {span:.4f}</size>
              <pos>0 0 0</pos>
            </heightmap>
          </geometry>
          <surface>
            <friction><ode><mu>{a.friction}</mu><mu2>{a.friction}</mu2></ode></friction>
          </surface>
        </collision>
        <visual name="visual">
          <geometry><mesh><uri>terrain.obj</uri></mesh></geometry>
          <material>
            <ambient>1 1 1 1</ambient>
            <diffuse>1 1 1 1</diffuse>
            <specular>0 0 0 1</specular>
            <pbr><metal>
              <albedo_map>terrain_color.png</albedo_map>
              <roughness>1.0</roughness>
              <metalness>0.0</metalness>
            </metal></pbr>
          </material>
        </visual>
      </link>
    </model>
{obstacles}
  </world>
</sdf>
"""
    path = os.path.join(out_dir, f'{name}.sdf')
    with open(path, 'w') as f:
        f.write(sdf)
    return path


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------


def _pair(group, flag, default, desc=None):
    group.add_argument(flag, type=float, nargs=2, default=default,
                       metavar=('MIN', 'MAX'), help=desc)


def build_parser():
    p = argparse.ArgumentParser(
        description='Generate a random off-road Gazebo world (heightmap + obstacles).',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    g = p.add_argument_group('map')
    g.add_argument('--name', default='offroad', help='world name / output sub-folder')
    g.add_argument('--output', default='worlds', help='output directory')
    g.add_argument('--seed', type=int, default=None, help='random seed (None = random)')
    g.add_argument('--size', type=float, nargs=2, default=[200.0, 200.0],
                   metavar=('X', 'Y'), help='map size [m]')
    g.add_argument('--resolution', type=float, default=0.4,
                   help='target heightmap cell size [m] (rounded to a 2^k+1 grid)')
    g.add_argument('--spawn-radius', type=float, default=8.0,
                   help='flat clear zone at origin [m]')
    g.add_argument('--friction', type=float, default=0.9, help='ground friction coefficient')
    g.add_argument('--texture-size', type=int, default=2048,
                   help='ground colour texture size [px] (covers the whole map)')

    g = p.add_argument_group('difficulty / traversability')
    _pair(g, '--slope-range', [5.0, 50.0],
          desc='max slope sampled per hill / pit / ditch / ridge / crater [deg]')
    g.add_argument('--caution-slope', type=float, default=15.0,
                   help='slope where driving gets hard [deg]')
    g.add_argument('--max-slope', type=float, default=30.0,
                   help='max traversable slope [deg] (MRZR ~30); steeper = impassable')
    g.add_argument('--clearance', type=float, default=0.28, help='vehicle ground clearance [m]')
    g.add_argument('--inflation', type=float, default=0.0,
                   help='extra obstacle radius in maps [m]')

    g = p.add_argument_group('base terrain')
    g.add_argument('--roughness', type=float, default=0.4, help='small-scale bump amplitude [m]')
    g.add_argument('--roughness-scale', type=float, default=12.0, help='bump wavelength [m]')
    g.add_argument('--undulation', type=float, default=2.0,
                   help='large-scale rolling amplitude [m]')

    g = p.add_argument_group('features (densities are per hectare = 100 m x 100 m)')
    g.add_argument('--hill-density', type=float, default=4.0)
    _pair(g, '--hill-height', [1.0, 10.0])
    g.add_argument('--max-aspect', type=float, default=2.5,
                   help='max elongation of hills / mesas')
    g.add_argument('--mesa-density', type=float, default=0.5)
    _pair(g, '--mesa-height', [3.0, 8.0])
    _pair(g, '--mesa-radius', [6.0, 15.0])
    _pair(g, '--mesa-slope', [35.0, 70.0], desc='mesa edge slope [deg] (cliffs)')
    g.add_argument('--pit-density', type=float, default=2.0, help='rounded holes / digs')
    _pair(g, '--pit-depth', [0.5, 4.0])
    g.add_argument('--crater-density', type=float, default=0.5)
    _pair(g, '--crater-depth', [1.0, 4.0])
    _pair(g, '--crater-radius', [3.0, 10.0])
    g.add_argument('--ditch-count', type=int, default=3, help='meandering trenches')
    _pair(g, '--ditch-depth', [0.5, 2.5])
    _pair(g, '--ditch-width', [1.0, 4.0], desc='flat-bottom width [m]')
    g.add_argument('--ridge-count', type=int, default=2, help='meandering berms')
    _pair(g, '--ridge-height', [0.5, 3.0])
    _pair(g, '--ridge-width', [0.5, 3.0], desc='flat-top width [m]')
    g.add_argument('--rock-density', type=float, default=15.0)
    _pair(g, '--rock-size', [0.3, 2.0], desc='rock diameter [m]')
    g.add_argument('--tree-density', type=float, default=6.0)
    _pair(g, '--tree-height', [4.0, 10.0])
    return p


def generate(args):
    if args.seed is None:
        args.seed = int(np.random.SeedSequence().entropy % (2 ** 31))
    out_dir = os.path.abspath(os.path.join(args.output, args.name))
    os.makedirs(out_dir, exist_ok=True)

    gen = TerrainGenerator(args)
    z = gen.generate()
    zmin, span = write_heightmap(os.path.join(out_dir, 'heightmap.png'), z)
    write_terrain_mesh(os.path.join(out_dir, 'terrain.obj'), gen, zmin)
    write_terrain_texture(out_dir, gen, args.texture_size)
    stats = write_maps(out_dir, gen)
    world = write_world(out_dir, gen, zmin, span)

    counts = {}
    for f in gen.features + gen.obstacles:
        counts[f['type']] = counts.get(f['type'], 0) + 1
    meta = {
        'params': vars(args),
        'grid': {'pixels': gen.n, 'cell_x': gen.dx, 'cell_y': gen.dy,
                 'row0': '+y (north)', 'col0': '-x (west)',
                 'height_min': zmin, 'height_max': zmin + span},
        'coverage_pct': stats,
        'counts': counts,
        'features': gen.features,
        'obstacles': [{k: (round(v, 3) if isinstance(v, float) else v) for k, v in o.items()}
                      for o in gen.obstacles],
    }
    with open(os.path.join(out_dir, 'metadata.json'), 'w') as f:
        json.dump(meta, f, indent=1)

    print(f'World      : {world}')
    print(f'Grid       : {gen.n}x{gen.n} px, cell {gen.dx:.3f} x {gen.dy:.3f} m, seed {args.seed}')
    print(f'Heights    : {zmin:.2f} .. {zmin + span:.2f} m (spawn at origin, z = 0)')
    print(f'Features   : {counts}')
    print(f'Coverage   : easy {stats["easy_pct"]}%  hard {stats["hard_pct"]}%  '
          f'impassable {stats["impassable_pct"]}%')
    print(f'Run        : gz sim {world}')
    return world


def main(argv=None):
    generate(build_parser().parse_args(argv))


if __name__ == '__main__':
    main()
