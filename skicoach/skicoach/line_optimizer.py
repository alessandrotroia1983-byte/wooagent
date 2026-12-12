"""Linea ideale: minimizza il tempo di percorrenza tra i pali.

Modello: la velocita' in ogni punto e' limitata dalla curvatura (v^2 = a_lat * r),
cresce con la pendenza (energia) e non supera v_max. E' un modello semplice:
serve a ordinare le linee, non a predire il cronometro al centesimo.
"""
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import minimize
from .course import DISCIPLINES, Gate

G = 9.81


def _path(gates, offsets, n=40):
    ys = np.array([g.y for g in gates])
    xs = np.array([g.x for g in gates]) + offsets
    cs = CubicSpline(ys, xs, bc_type="natural")
    yy = np.linspace(ys[0], ys[-1], n * (len(gates) - 1))
    return yy, cs(yy)


def path_time(x, y, disc: str, v0=8.0):
    """Tempo (s) e profilo velocita' lungo la traiettoria (x(y))."""
    p = DISCIPLINES[disc]
    dx, dy = np.gradient(x), np.gradient(y)
    ds = np.hypot(dx, dy)
    ddx, ddy = np.gradient(dx), np.gradient(dy)
    kappa = np.abs(dx * ddy - dy * ddx) / np.maximum(ds ** 3, 1e-9)
    v_curve = np.sqrt(p["a_lat"] / np.maximum(kappa, 1e-4))
    v = np.empty_like(x)
    v[0] = v0
    acc = G * np.sin(np.radians(p["slope_deg"])) * 0.5  # accelerazione netta lungo pista
    for i in range(1, len(x)):
        v[i] = min(np.sqrt(v[i - 1] ** 2 + 2 * acc * ds[i]), v_curve[i], p["v_max"])
    # passata all'indietro: non si puo' frenare piu' del lecito
    for i in range(len(x) - 2, -1, -1):
        v[i] = min(v[i], np.sqrt(v[i + 1] ** 2 + 2 * 6.0 * ds[i]))
    t = float(np.sum(ds / np.maximum(v, 1.0)))
    return t, v


def optimal_line(gates: list[Gate], disc: str):
    p = DISCIPLINES[disc]
    clear = p["clear"]
    n = len(gates)

    def cost(off):
        yy, xx = _path(gates, off)
        t, _ = path_time(xx, yy, disc)
        return t

    # Vincolo: al palo si passa dal lato corretto con margine `clear` (offset relativo al palo)
    # g.side=+1 -> si passa a sinistra del palo (x_linea <= x_palo - clear)
    bounds = [((-4.0, -clear) if g.side == 1 else (clear, 4.0)) for g in gates]
    x0 = np.array([-g.side * (clear + 0.3) for g in gates])
    res = minimize(cost, x0, bounds=bounds, method="L-BFGS-B", options=dict(maxiter=150))
    yy, xx = _path(gates, res.x)
    t, v = path_time(xx, yy, disc)
    return dict(x=xx, y=yy, v=v, time=t, offsets=res.x)
