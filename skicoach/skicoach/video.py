"""Dal video ai metri: pali, sciatore, omografia."""
import cv2
import numpy as np


def detect_gates(frame_bgr):
    """Pali rossi e blu per colore (HSV). Ritorna [(cx, cy, 'R'|'B')] in pixel, ordinati dall'alto."""
    hsv = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2HSV)
    red = cv2.inRange(hsv, (0, 120, 80), (10, 255, 255)) | cv2.inRange(hsv, (170, 120, 80), (180, 255, 255))
    blue = cv2.inRange(hsv, (100, 120, 60), (130, 255, 255))
    out = []
    for mask, tag in ((red, "R"), (blue, "B")):
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        n, _, stats, cent = cv2.connectedComponentsWithStats(mask)
        for i in range(1, n):
            if stats[i, cv2.CC_STAT_AREA] >= 12:
                out.append((float(cent[i][0]), float(cent[i][1]), tag))
    return sorted(out, key=lambda g: g[1])


def track_skier(video_path, skip_colors=True):
    """Posizione (pixel) dello sciatore per frame con sottrazione dello sfondo.
    Ritorna (t, xy[N,2], fps, primo_frame). Camera ferma su treppiede."""
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    bg = cv2.createBackgroundSubtractorMOG2(history=60, varThreshold=40, detectShadows=False)
    pts, ts, first, i = [], [], None, 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        if first is None:
            first = f.copy()
        m = bg.apply(f)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if cnts and i > 5:
            c = max(cnts, key=cv2.contourArea)
            if cv2.contourArea(c) > 40:
                x, y, w, h = cv2.boundingRect(c)
                pts.append((x + w / 2, y + h))  # punti di appoggio: base del box
                ts.append(i / fps)
        i += 1
    cap.release()
    return np.array(ts), np.array(pts, float), fps, first


def homography(px_pts, ground_pts):
    """Omografia pixel -> metri da >= 4 punti noti (es. pali con distanze misurate)."""
    H, _ = cv2.findHomography(np.array(px_pts, np.float32), np.array(ground_pts, np.float32))
    return H


def to_ground(H, px):
    p = cv2.perspectiveTransform(np.array(px, np.float32).reshape(-1, 1, 2), H)
    return p.reshape(-1, 2)
