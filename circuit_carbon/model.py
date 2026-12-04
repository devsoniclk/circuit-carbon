"""Per-job energy and carbon, quantum hardware versus classical simulation.

Both sides use the same accounting, CO2e = power x time x PUE x grid intensity,
the form used in published carbon estimates for quantum circuit simulation.
Quantum side: whole-system power (cryostat, control electronics, lasers) times
the job's wall time, including its share of calibration overhead.
Classical side: a statevector simulation needs 16 x 2^n bytes and about
gates x 2^n x flops_per_amp floating point operations, spread over enough nodes
to hold the state. Every hardware figure is an input: there are no hidden
defaults about any real machine."""
from __future__ import annotations
import math
from dataclasses import dataclass


@dataclass
class QPU:
    system_kw: float               # wall power of the whole quantum system
    seconds_per_shot: float
    overhead_s: float = 0.0        # compile, load, readout and calibration share per job


@dataclass
class Cluster:
    node_kw: float
    node_mem_gb: float
    node_tflops: float             # sustained, not peak
    flops_per_amp: float = 8.0     # complex multiply-add per amplitude per gate (rough)


@dataclass
class Site:
    pue: float = 1.0
    grid_g_per_kwh: float = 0.0


def quantum(q: QPU, shots: int, s: Site) -> dict:
    t = q.seconds_per_shot * shots + q.overhead_s
    kwh = q.system_kw * t / 3600 * s.pue
    return {"seconds": t, "kwh": kwh, "g_co2e": kwh * s.grid_g_per_kwh}


def classical(c: Cluster, qubits: int, gates: int, shots: int, s: Site) -> dict:
    mem_gb = 16 * 2 ** qubits / 1e9
    nodes = max(1, math.ceil(mem_gb / c.node_mem_gb))
    flops = gates * 2 ** qubits * c.flops_per_amp   # one statevector pass; shots are sampled afterwards
    t = flops / (nodes * c.node_tflops * 1e12)
    kwh = nodes * c.node_kw * t / 3600 * s.pue
    return {"memory_gb": mem_gb, "nodes": nodes, "seconds": t, "kwh": kwh, "g_co2e": kwh * s.grid_g_per_kwh}


def compare(q: QPU, c: Cluster, qubits: int, gates: int, shots: int, sq: Site, sc: Site) -> dict:
    a, b = quantum(q, shots, sq), classical(c, qubits, gates, shots, sc)
    ratio = (b["kwh"] / a["kwh"]) if a["kwh"] else math.inf
    return {"quantum": a, "classical": b, "classical_over_quantum_energy": ratio,
            "lower_energy": "quantum" if ratio > 1 else "classical"}
