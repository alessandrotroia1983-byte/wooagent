"""Modello del tracciato in coordinate sulla neve (metri).

x = traverso (destra positivo), y = lungo la pista verso il basso.
"""
from dataclasses import dataclass
import numpy as np

# Parametri indicativi per disciplina (valori tipici, da tarare con gli allenatori).
DISCIPLINES = {
    "slalom":  dict(spacing=(9, 13),  offset=(0.8, 1.2), a_lat=18.0, v_max=17.0, slope_deg=24, clear=0.45),
    "gigante": dict(spacing=(20, 27), offset=(5, 9),     a_lat=20.0, v_max=26.0, slope_deg=22, clear=0.6),
    "supg":    dict(spacing=(25, 35), offset=(8, 14),    a_lat=18.0, v_max=33.0, slope_deg=20, clear=0.8),
    "libera":  dict(spacing=(30, 60), offset=(10, 22),   a_lat=16.0, v_max=38.0, slope_deg=18, clear=1.0),
}


@dataclass
class Gate:
    x: float
    y: float
    side: int  # +1 il palo obbliga a passare a sinistra del palo (palo a destra della linea), -1 viceversa


def make_course(discipline: str, n_gates: int = 14, seed: int = 0) -> list[Gate]:
    p = DISCIPLINES[discipline]
    rng = np.random.default_rng(seed)
    gates, y, side = [], 0.0, 1
    for _ in range(n_gates):
        gates.append(Gate(side * rng.uniform(*p["offset"]) / 2 * 1.0 + 0.0, y, side))
        y += rng.uniform(*p["spacing"])
        side = -side
    return gates
