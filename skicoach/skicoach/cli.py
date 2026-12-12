"""Uso: python -m skicoach.cli video.mp4 --discipline slalom --calib calib.json"""
import argparse, json
import numpy as np
from . import video, compare
from .course import Gate
from .line_optimizer import optimal_line, path_time


def analyze(video_path, discipline, calib):
    """calib: {"px": [[x,y],...], "ground": [[x,y],...]} almeno 4 punti noti sulla neve."""
    t, px, fps, first = video.track_skier(video_path)
    H = video.homography(calib["px"], calib["ground"])
    xy = video.to_ground(H, px)
    gpx = video.detect_gates(first)
    gg = video.to_ground(H, [[g[0], g[1]] for g in gpx])
    gates = [Gate(float(p[0]), float(p[1]), 1 if g[2] == "R" else -1) for p, g in zip(gg, gpx)]
    ideal = optimal_line(gates, discipline)
    # velocita' reale: derivata della posizione, filtrata
    d = np.hypot(np.diff(xy[:, 0]), np.diff(xy[:, 1])) * fps
    v = np.convolve(d, np.ones(5) / 5, mode="same")
    rep = compare.gate_report(gates, (xy[:, 0], xy[:, 1]), ideal, discipline)
    t_actual = float(t[-1] - t[0])
    return dict(gates=len(gates), tempo_reale_s=round(t_actual, 2), tempo_linea_ideale_stimato_s=round(ideal["time"], 2),
                v_media_kmh=round(float(v.mean()) * 3.6, 1), v_max_kmh=round(float(v.max()) * 3.6, 1), per_porta=rep)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--discipline", default="slalom")
    ap.add_argument("--calib", required=True)
    a = ap.parse_args()
    print(json.dumps(analyze(a.video, a.discipline, json.load(open(a.calib))), indent=2, ensure_ascii=False))
