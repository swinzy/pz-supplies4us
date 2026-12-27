# Paints wear, dirt and soot, pixel by pixel, from the place of each pixel on the undamaged part.
import numpy as np


def _hash(ix, iy, iz):
    h = (ix * 374761393 + iy * 668265263 + iz * 2147483647) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    return ((h ^ (h >> 16)) & 0xffff) / 65535.0


def noise(p, scale):
    q = p * np.asarray(scale, "f8"); i = np.floor(q).astype("i8"); f = q - i; f = f * f * (3 - 2 * f)
    out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (f[..., 0] if a else 1 - f[..., 0]) * (f[..., 1] if b else 1 - f[..., 1]) * (f[..., 2] if c else 1 - f[..., 2])
                out = out + w * _hash(i[..., 0] + a, i[..., 1] + b, i[..., 2] + c)
    return out


def rough(p, scale): return noise(p, np.multiply(scale, 1)) * .55 + noise(p + 7.3, np.multiply(scale, 2.3)) * .3 + noise(p + 3.1, np.multiply(scale, 5.1)) * .15


def step(x, a, b): return np.clip((x - a) / (b - a), 0, 1)


def paint(p, base, ao, tears, name, plane):
    rng = np.random.default_rng(5)
    kinds = [plane.OLIVE, plane.BELLY, plane.GLASS, plane.METAL, plane.RUBBER, plane.YELLOW, plane.INSIDE, (0.24, 0.25, 0.25), (0.36, 0.37, 0.36)]
    looks = np.array([(86, 88, 66), (112, 110, 96), (30, 38, 42), (118, 114, 104), (36, 34, 32), (150, 116, 38), (62, 66, 46), (104, 107, 104), (134, 134, 126)]) / 255
    kind = np.argmin([np.abs(base - np.array(k)).sum(-1) for k in kinds], 0)
    c = looks[kind]
    is_paint = (kind <= 1) | (kind == 3) | (kind == 5) | (kind >= 7)
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    hull = "wing" not in name
    small = name.startswith("recon")
    size = .75 if small else 1.25
    angle = np.arctan2(y, z)

    def mix(c, color, amount): return c * (1 - amount[..., None]) + np.array(color) / 255 * amount[..., None]

    # Faded paint in blotches, a few replaced panels.
    c = c * (.84 + .32 * rough(p, 1.1))[..., None]
    u, v = (x / size, angle / 1.05) if hull else (x / .7, y / size)
    panel = _hash(np.floor(u).astype("i8"), np.floor(v).astype("i8"), np.zeros_like(kind) + 3)
    c = np.where((is_paint)[..., None], c * (.90 + .20 * panel)[..., None], c)
    # Seams between the panels with a row of rivets, a light edge next to them.
    du = np.abs(u - np.round(u)) * (size if hull else .7)
    dv = np.abs(v - np.round(v)) * (1.05 * np.maximum(np.hypot(y, z), .3) if hull else size)
    seam = np.minimum(du, dv)
    c = np.where((is_paint & (seam < .016))[..., None], c * .52, c)
    c = np.where((is_paint & (seam > .016) & (seam < .034))[..., None], c * 1.13, c)
    along = np.where(du < dv, v * (1.0 if hull else size), u * .7) / .13
    rivet = is_paint & (du < dv if hull else dv < du) & (np.abs(seam - .06) < .013) & (np.abs(along - np.round(along)) < .17)
    c = np.where(rivet[..., None], c * .68, c)
    # Paint chipped down to the metal, mostly along the seams.
    # Scratches along the way it slid over the ground.
    chips = rough(p, (1.3, 11, 11)) + .07 * (seam < .05) + .10 * (rough(p + 6, .9) - .5)
    c = np.where((is_paint & (chips > .745))[..., None], np.array((140, 136, 124)) / 255 * (.8 + .3 * noise(p, 20))[..., None], c)
    # Rust and oil run down the sides.
    run = noise(p, (7, 1.2, .7)) * noise(p + 5, (2.1, 1, .5))
    c = mix(c, (74, 48, 30), step(run, .36, .62) * .6 * is_paint)
    c = mix(c, (34, 30, 26), step(noise(p + 9, (9, 1.1, .6)) * noise(p + 2, (1.7, 1, .5)), .40, .66) * .65 * is_paint)
    # Earth from below, with splashes higher up.
    if hull:
        low = step(-z, -.15, 1.35)
        mud = step(low * (1 if not small else 2) + (rough(p + 4, 3.2) - .5) * 1.7, .45, .72)
        c = mix(c, (78, 58, 38), mud * .85)
    else:
        c = mix(c, (78, 58, 38), step(rough(p + 4, 1.6), .60, .74) * .6)
    c = c * (.90 + .16 * step(noise(p, 14), .2, .8))[..., None]
    # Frames between the panes, dirty glass.
    if name == "front":
        pane = angle / .435 - .5
        c = np.where(((kind == 2) & (x > 2) & (np.abs(pane - np.round(pane)) < .10))[..., None], np.array((66, 66, 50)) / 255, c)
    # Soot around the tears, with a hard and ragged edge.
    if tears:
        reach = .5 if small else 0 if hull else .55
        d = np.min([np.sqrt((x - t[0]) ** 2 + (y - t[1]) ** 2 + (z - t[2]) ** 2) - t[3] for t in tears], 0)
        n = rough(p + 11, 1.6) - .5
        c = mix(c, (70, 50, 34), step(1.9 - reach - d + n * 2.6, 0, .9) * .55)
        c = mix(c, (24, 21, 19), step(1.25 - reach - d + n * 2.2, 0, .55) * .93)
        c = np.where(((d < 1.0) & (rough(p + 2, 9) > .73))[..., None], np.array((92, 84, 74)) / 255, c)
    c = c * (.55 + .45 * np.clip(ao, 0, 1))[..., None]
    # Grain, and few shades of each colour, as in painted low resolution textures.
    c = c * (1 + rng.normal(0, .055, kind.shape))[..., None]
    return np.clip(np.round(c * 40) / 40, 0, 1)
