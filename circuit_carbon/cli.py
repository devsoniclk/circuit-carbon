from __future__ import annotations
import argparse, json, re, sys
from . import __version__
from .model import QPU, Cluster, Site, compare


def counts(src: str):
    n = sum(int(x) for x in re.findall(r"qreg\s+\w+\[(\d+)\]", src)) + sum(int(x) for x in re.findall(r"qubit\[(\d+)\]", src))
    g = len([s for s in src.split(";") if s.strip() and not re.match(r"\s*(OPENQASM|include|qreg|creg|qubit|bit|measure|barrier|//)", s.strip())])
    return n, g


def human(x, unit) -> str:
    return f"{x:.3g} {unit}"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="circuit-carbon", description="Energy and CO2e of a quantum job versus classical simulation.")
    ap.add_argument("profile", help="JSON with qpu, cluster and site figures (see examples/)")
    ap.add_argument("circuit", nargs="?", help="OpenQASM file; or use --qubits/--gates")
    ap.add_argument("--qubits", type=int); ap.add_argument("--gates", type=int)
    ap.add_argument("--shots", type=int, default=1000)
    ap.add_argument("--format", choices=["text", "json"], default="text")
    ap.add_argument("--version", action="version", version=__version__)
    a = ap.parse_args(argv)
    p = json.load(open(a.profile))
    n, g = counts(open(a.circuit).read()) if a.circuit else (a.qubits, a.gates)
    if not n or g is None:
        ap.error("give a circuit or --qubits and --gates")
    r = compare(QPU(**p["qpu"]), Cluster(**p["cluster"]), n, g, a.shots,
                Site(**p.get("qpu_site", p.get("site", {}))), Site(**p.get("cluster_site", p.get("site", {}))))
    if a.format == "json":
        print(json.dumps(r, indent=2, default=str)); return 0
    q, c = r["quantum"], r["classical"]
    if p.get("note"):
        print(f"profile: {p['note']}\n")
    print(f"job: {n} qubits, {g} gates, {a.shots} shots\n")
    print(f"QUANTUM    {human(q['seconds'], 's'):>12}  {human(q['kwh'], 'kWh'):>14}  {human(q['g_co2e'], 'g CO2e'):>16}")
    print(f"CLASSICAL  {human(c['seconds'], 's'):>12}  {human(c['kwh'], 'kWh'):>14}  {human(c['g_co2e'], 'g CO2e'):>16}  ({c['nodes']} nodes, {c['memory_gb']:.3g} GB state)")
    print(f"\nLower energy: {r['lower_energy']} ({r['classical_over_quantum_energy']:.3g}x classical/quantum)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
