"""Hi-res pixel painter. Every shape writes colour + height; the room is then lit for real and cut to a small palette."""
import numpy as np, cv2, math
class Scene:
    def __init__(s, w, h, S=4, seed=1):
        s.S, s.w, s.h = S, w, h; s.W, s.H = w * S, h * S; s.r = s.np = np.random.default_rng(seed)
        s.alb = np.zeros((s.H, s.W, 3), np.float32); s.z = np.zeros((s.H, s.W), np.float32)
        s.g = np.zeros((s.H, s.W), np.float32); s.e = np.zeros((s.H, s.W, 3), np.float32); s.lights = []; s.cones = []; s.a = np.zeros((s.H, s.W), bool)
        s.n1 = s.noise(.75 * S); s.n2 = s.noise(4.5 * S); s.n3 = s.noise(17 * S); s.nx = s.noise(.5 * S, (60, 1))
    def noise(s, cell, st=(1, 1)):
        a = s.r.random((max(3, int(s.H / cell / st[1]) + 2), max(3, int(s.W / cell / st[0]) + 2))).astype(np.float32)
        return cv2.resize(a, (s.W, s.H), interpolation=cv2.INTER_CUBIC)
    def put(s, m, col, z=0, t=4, bev=1.2, prof="bevel", gloss=.25, tex="paint", emit=0, wear=.5, rel=False):
        ys, xs = np.where(m.any(1))[0], np.where(m.any(0))[0]
        if not len(ys): return
        b = np.s_[max(ys[0] - 1, 0):ys[-1] + 2, max(xs[0] - 1, 0):xs[-1] + 2]; q = m[b]; S = s.S
        d = cv2.distanceTransform(np.pad(q, 1), cv2.DIST_L2, 5)[1:-1, 1:-1] / S
        if prof == "round": R = max(d.max(), .01); h = t * np.sqrt(np.clip(1 - (1 - np.clip(d / R, 0, 1)) ** 2, 0, 1))
        else: h = t * np.clip(d / bev, 0, 1)
        k = q > 0; s.a[b] |= k
        base = s.z[b] if rel else (float(np.percentile(s.z[b][k], 60)) if z == 'on' else z)
        n1, n2, n3, nx = s.n1[b], s.n2[b], s.n3[b], s.nx[b]
        c = np.ones((*q.shape, 3), np.float32) * np.array(col, np.float32) / 255
        if tex == "metal": c *= (.82 + .3 * nx + .16 * (n2 - .5))[..., None]
        elif tex == "paint":
            c *= (.88 + .16 * n2 + .1 * n1)[..., None]
            chip = (n1 * .5 + n2 * .7 - d * .22 > 1.0 - wear * .35) & (d < 3); c[chip] = np.array((.36, .33, .31)); h = h - chip * .35
        elif tex == "wood": c *= (.72 + .5 * nx * (0.6 + .4 * n2))[..., None]
        elif tex == "cloth": c *= (.8 + .28 * n1 + .14 * n2)[..., None]; h = h + n2 * .9 + n1 * .25
        elif tex == "rust": c = c * (.75 + .35 * n2)[..., None]; k2 = (n2 * .7 + n3 * .6) > .72; c[k2] = c[k2] * .55 + np.array((.26, .12, .05)) * .45; h = h + k2 * n1 * .5
        s.z[b] = np.where(k, base + h, s.z[b]); s.alb[b] = np.where(k[..., None], c, s.alb[b]); s.g[b] = np.where(k, gloss, s.g[b])
        s.e[b] = np.where(k[..., None], c * emit, s.e[b])
    def M(s): return np.zeros((s.H, s.W), np.uint8)
    def P(s, *p): return np.array([[int(round(x * s.S)), int(round(y * s.S))] for x, y in p], np.int32)
    def box(s, x, y, w, h, col, r=0, **k):
        m = s.M(); S = s.S; a, b, c, d = [int(round(v * S)) for v in (x, y, x + w, y + h)]; r = int(r * S)
        if r: cv2.rectangle(m, (a + r, b), (c - r - 1, d - 1), 1, -1); cv2.rectangle(m, (a, b + r), (c - 1, d - r - 1), 1, -1); [cv2.circle(m, (u, v), r, 1, -1) for u in (a + r, c - r - 1) for v in (b + r, d - r - 1)]
        else: cv2.rectangle(m, (a, b), (c - 1, d - 1), 1, -1)
        s.put(m, col, **k)
    def poly(s, pts, col, **k): m = s.M(); cv2.fillPoly(m, [s.P(*pts)], 1); s.put(m, col, **k)
    def disc(s, x, y, r, col, **k): m = s.M(); cv2.circle(m, tuple(s.P((x, y))[0]), int(r * s.S), 1, -1); s.put(m, col, **k)
    def ring(s, x, y, r, w, col, a0=0, a1=360, ry=None, **k): m = s.M(); cv2.ellipse(m, tuple(s.P((x, y))[0]), (int(r * s.S), int((ry or r) * s.S)), 0, a0, a1, 1, max(1, int(w * s.S))); s.put(m, col, **k)
    def tube(s, pts, w, col, **k): m = s.M(); cv2.polylines(m, [s.P(*pts)], False, 1, max(1, int(w * s.S))); s.put(m, col, **{"prof": "round", "t": w / 2, "gloss": .5, "tex": "metal", **k})
    def cable(s, x0, y0, x1, y1, sag, w=1.4, col=(26, 26, 30), **k): s.tube([(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)) for t in np.linspace(0, 1, 30)], w, col, **k)
    def bolts(s, pts, r=.9, col=(120, 126, 134)): [s.disc(x, y, r, col, rel=True, t=.8, prof="round", gloss=.7, tex="metal") for x, y in pts]
    def groove(s, a, b, w=.5, depth=1.2, dark=.55): m = s.M(); cv2.line(m, tuple(s.P(a)[0]), tuple(s.P(b)[0]), 1, max(1, int(w * s.S))); k = m > 0; s.z[k] -= depth; s.alb[k] *= dark
    def stain(s, x, y, rx, ry, col=(.03, .025, .02), amt=.8):
        Y, X = np.mgrid[0:s.H, 0:s.W] / s.S; f = np.clip(1.15 - np.hypot((X - x) / rx, (Y - y) / ry), 0, 1) * (.35 + .9 * s.n2) * (.6 + .6 * s.n3); f = np.clip(f * amt * 1.4, 0, .96)[..., None]
        s.alb = s.alb * (1 - f) + np.array(col, np.float32) * f; s.g *= 1 - f[..., 0]
    def lamp(s, x, y, z, col, power, rad): s.lights.append((x, y, z, np.array(col, np.float32) / 255 * power, rad))
    def cone(s, x, y, half, ang, length, col, amt): s.cones.append((x, y, half, ang, length, np.array(col, np.float32) / 255 * amt))
    def text(s, t, x, y, size, col, wear=.5):
        m = s.M(); f = size / 22; cv2.putText(m, t, tuple(s.P((x, y))[0]), cv2.FONT_HERSHEY_DUPLEX, f * s.S, 1, max(1, int(size * .13 * s.S)))
        k = (m > 0) & (s.n1 * .5 + s.n2 * .6 < 1.02 - wear * .3); s.alb[k] = s.alb[k] * .12 + np.array(col) / 255 * .88
    def render(s, amb=(.05, .06, .08), colors=64, dither=.5, alpha=False):
        S = s.S; z = s.z; zs = cv2.GaussianBlur(z, (0, 0), .6)
        gx, gy = cv2.Sobel(zs, cv2.CV_32F, 1, 0, scale=.125) * S * .55, cv2.Sobel(zs, cv2.CV_32F, 0, 1, scale=.125) * S * .55
        nz = 1 / np.sqrt(gx * gx + gy * gy + 1); nx, ny = -gx * nz, -gy * nz
        occ = sum(np.clip(cv2.GaussianBlur(z, (0, 0), r * S) - z, 0, 9) * k for r, k in ((1.2, .16), (4, .10), (10, .05))); ao = 1 / (1 + occ)
        Y, X = np.mgrid[0:s.H, 0:s.W].astype(np.float32); X /= S; Y /= S
        out = s.alb * np.array(amb, np.float32) * ao[..., None] * (1 + .5 * -ny[..., None])
        q = 2; zq = cv2.resize(z, None, fx=1 / q, fy=1 / q, interpolation=cv2.INTER_AREA); Yq, Xq = np.mgrid[0:zq.shape[0], 0:zq.shape[1]].astype(np.float32)
        for lx, ly, lz, col, rad in s.lights:
            lx, ly, lz, rad = float(lx), float(ly), float(lz), float(rad)
            dx, dy, dz = lx - X, ly - Y, lz - z; D = np.sqrt(dx * dx + dy * dy + dz * dz) + 1e-3; at = np.clip(1 - D / rad, 0, 1) ** 2
            lam = np.clip((nx * dx + ny * dy + nz * dz) / D, 0, 1)
            sh = np.ones_like(zq); jit = s.np.random(zq.shape).astype(np.float32)                                    # shadows: walk towards the light over the height field
            tx, ty = lx * S / q - Xq, ly * S / q - Yq; L = np.sqrt(tx * tx + ty * ty) + 1e-3; run = np.minimum(L, 46 * S / q)
            for i in range(30):
                f = ((i + jit) / 30) ** 1.4 * run / L; zz = cv2.remap(zq, Xq + tx * f, Yq + ty * f, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
                sh = np.minimum(sh, np.clip(1 - (zz - (zq + (lz - zq) * f) - .35) * .55, 0, 1))
            sh = cv2.resize(cv2.GaussianBlur(sh, (0, 0), 1.5), (s.W, s.H), interpolation=cv2.INTER_LINEAR)
            hx, hy, hz = dx / D, dy / D, dz / D + 1; hn = np.sqrt(hx * hx + hy * hy + hz * hz); sp = np.clip((nx * hx + ny * hy + nz * hz) / hn, 0, 1) ** 28 * s.g * 1.5
            out += ((s.alb * lam[..., None]) + sp[..., None] * .8) * (at * sh * (.5 + .5 * ao))[..., None] * col
        out += s.e
        glow = cv2.resize(s.e, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
        for r, k in ((1.2, .5), (5, .45), (16, .35)): out += cv2.resize(cv2.GaussianBlur(glow, (0, 0), r * S / 4), (s.W, s.H)) * k
        for x, y, half, ang, ln, col in s.cones:
            u = Y - y; v = np.abs(X - x) - half - u * ang; f = np.clip(-v / (3 + np.maximum(u, 0) * .12), 0, 1) * np.clip(1 - u / ln, 0, 1) * (u > 0); out += (f * (.7 + .5 * s.n3))[..., None] * col
        out = out * (1 + out / 6) / (1 + out)                      # filmic roll-off
        out = np.clip(out * 1.25, 0, 1) ** (1 / 1.9)
        im = s.cut(out, colors, dither, s.a if alpha else None); return np.dstack([im, s.a.astype(np.uint8) * 255]) if alpha else im
    def cut(s, im, n, dither, only=None):
        a = (im * 255).astype(np.uint8); L = cv2.cvtColor(a, cv2.COLOR_RGB2LAB).astype(np.float32); sm = (L[only] if only is not None else L[::5, ::5].reshape(-1, 3)); sm = sm[::max(1, len(sm) // 40000)]; cv2.setRNGSeed(2)
        w = np.array([1, 1.5, 1.5], np.float32); _, _, c = cv2.kmeans(sm * w, n, None, (3, 25, .3), 1, cv2.KMEANS_PP_CENTERS)
        B = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) / 16 - .47
        L = L * w; L[..., 0] += np.tile(B, (s.H // 4 + 1, s.W // 4 + 1))[:s.H, :s.W] * 13 * dither
        idx = np.zeros(s.H * s.W, np.int32); F = L.reshape(-1, 3)
        for i in range(0, len(F), 200000): p = F[i:i + 200000]; idx[i:i + 200000] = (((p[:, None] - c[None]) ** 2).sum(2)).argmin(1)
        pal = cv2.cvtColor((c / w).clip(0, 255).astype(np.uint8)[None], cv2.COLOR_LAB2RGB)[0]; return pal[idx].reshape(s.H, s.W, 3)
