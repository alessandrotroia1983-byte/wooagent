"""Confronto discesa reale vs linea ideale: tempo perso per tratto."""
import numpy as np
from scipy.signal import savgol_filter
from .line_optimizer import path_time


def gate_report(gates, actual_xy, ideal, disc, window=6.0):
    ax, ay = actual_xy
    order = np.argsort(ay)
    ax, ay = ax[order], ay[order]
    # il tracciamento e' rumoroso: smoothing prima di stimare curvatura e tempi
    k = min(len(ax) // 2 * 2 - 1, 21)
    if k >= 5:
        ax = savgol_filter(ax, k, 2)
    rows = []
    for i, g in enumerate(gates):
        xa = float(np.interp(g.y, ay, ax))
        xi = float(np.interp(g.y, ideal["y"], ideal["x"]))
        # tempo perso: confronto sul tratto [g.y - w, g.y + w] ricampionando sulla stessa y
        yy = np.linspace(max(g.y - window, ay.min()), min(g.y + window, ay.max()), 60)
        ta, _ = path_time(np.interp(yy, ay, ax), yy, disc)
        ti, _ = path_time(np.interp(yy, ideal["y"], ideal["x"]), yy, disc)
        d = xa - xi
        da, di = abs(xa - g.x), abs(xi - g.x)
        if abs(da - di) < 0.25:
            note = "ok"
        else:
            note = "linea troppo larga" if da > di else "linea troppo chiusa"
        rows.append(dict(gate=i + 1, dev_m=round(d, 2), lost_s=round(ta - ti, 3), note=note))
    return rows
