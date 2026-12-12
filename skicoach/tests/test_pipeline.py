import numpy as np
from skicoach import synth, video, course
from skicoach.line_optimizer import optimal_line, path_time, _path
from skicoach.cli import analyze


def test_optimal_beats_naive():
    for d in course.DISCIPLINES:
        gates = course.make_course(d, 10)
        ideal = optimal_line(gates, d)
        # linea ingenua: passa al margine largo di ogni palo
        off = np.array([-g.side * 3.0 for g in gates])
        yy, xx = _path(gates, off)
        t_naive, _ = path_time(xx, yy, d)
        assert ideal["time"] <= t_naive + 1e-6, (d, ideal["time"], t_naive)


def test_end_to_end(tmp_path):
    gates = course.make_course("slalom", 8, seed=1)
    ideal = optimal_line(gates, "slalom")
    # sciatore sintetico: linea ideale + 0.8 m piu' larga di meta' percorso
    xs = ideal["x"] + np.where(ideal["y"] > gates[4].y, 0.8, 0.0) * np.array([g for g in [1]])
    pts = list(zip(xs[::3], ideal["y"][::3]))
    p = str(tmp_path / "s.mp4")
    synth.render(p, gates, pts)
    _, Hm = synth.project(0, 0)
    grid = [(-5, 0), (5, 0), (-5, 100), (5, 100)]
    calib = dict(px=[synth.project(*g)[0].tolist() for g in grid], ground=[list(map(float, g)) for g in grid])
    rep = analyze(p, "slalom", calib)
    assert rep["gates"] == len(gates)
    assert len(rep["per_porta"]) == len(gates)
    print(rep)
