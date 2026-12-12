"""Video sintetico per i test: camera ferma in prospettiva, pali rossi/blu, sciatore."""
import cv2
import numpy as np

W, H_PX = 640, 1000


def project(x, y, scale=12.0):
    """Metri sulla neve -> pixel con prospettiva semplice (omografia nota)."""
    Hm = np.array([[scale, 0, 320], [0, 1.0 * 4.0 * scale / 4.0, 40], [0, 0.0006, 1]], np.float64)
    p = Hm @ np.array([x, y, 1.0])
    return p[:2] / p[2], Hm


def render(path, gates, skier_xy, fps=30):
    out = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"mp4v"), fps, (W, H_PX))
    for k in range(10):  # frame vuoti per lo sfondo
        out.write(_bg(gates))
    for x, y in skier_xy:
        f = _bg(gates)
        px, _ = project(x, y)
        cv2.circle(f, (int(px[0]), int(px[1]) - 10), 7, (30, 30, 30), -1)
        cv2.rectangle(f, (int(px[0]) - 6, int(px[1]) - 16), (int(px[0]) + 6, int(px[1])), (20, 20, 20), -1)
        out.write(f)
    out.release()


def _bg(gates):
    f = np.full((H_PX, W, 3), 240, np.uint8)
    for g in gates:
        px, _ = project(g.x, g.y)
        col = (0, 0, 220) if g.side == 1 else (220, 60, 0)  # BGR
        cv2.circle(f, (int(px[0]), int(px[1])), 8, col, -1)
    return f
