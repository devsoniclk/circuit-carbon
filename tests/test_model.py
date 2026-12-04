import io, os, unittest
from contextlib import redirect_stdout
from circuit_carbon.cli import counts, main
from circuit_carbon.model import QPU, Cluster, Site, classical, compare, quantum

S = Site(pue=1.5, grid_g_per_kwh=500)
Q = QPU(system_kw=36, seconds_per_shot=0.001, overhead_s=0)
C = Cluster(node_kw=1.0, node_mem_gb=100, node_tflops=10)


class T(unittest.TestCase):
    def test_quantum(self):
        r = quantum(Q, 100000, S)              # 100 s at 36 kW -> 1 kWh, x1.5 PUE
        self.assertAlmostEqual(r["kwh"], 1.5); self.assertAlmostEqual(r["g_co2e"], 750)

    def test_classical_scales_exponentially(self):
        a, b = classical(C, 30, 100, 1, S), classical(C, 40, 100, 1, S)
        self.assertEqual(a["nodes"], 1); self.assertEqual(b["nodes"], 176)
        self.assertGreater(b["kwh"], 500 * a["kwh"])

    def test_crossover(self):
        self.assertEqual(compare(Q, C, 20, 200, 1000, S, S)["lower_energy"], "classical")
        self.assertEqual(compare(Q, C, 50, 200, 1000, S, S)["lower_energy"], "quantum")

    def test_counts_and_cli(self):
        self.assertEqual(counts("OPENQASM 2.0; qreg q[3]; h q[0]; cx q[0],q[1]; measure q[0] -> c[0];"), (3, 2))
        ex = os.path.join(os.path.dirname(__file__), "..", "examples", "profile.example.json")
        with redirect_stdout(io.StringIO()):
            self.assertEqual(main([ex, "--qubits", "40", "--gates", "500"]), 0)


if __name__ == "__main__":
    unittest.main()
