# circuit-carbon

**What does a quantum job cost the planet, and would a supercomputer cost more?**

Quantum computers draw tens of kilowatts whether a job needs them or not, while simulating a circuit classically costs energy that doubles with every qubit. `circuit-carbon` puts both on one scale for a specific job: energy, CO2e and the crossover point.

```bash
pip install git+https://github.com/devsoniclk/circuit-carbon
circuit-carbon my-profile.json circuit.qasm --shots 4000
circuit-carbon my-profile.json --qubits 45 --gates 2000 --format json
```

Both sides use the same accounting, power x time x PUE x grid intensity, the form used in published carbon estimates for quantum circuit simulation. The classical side assumes a statevector simulation (16 x 2^n bytes, spread over enough nodes to fit). Tensor network or stabilizer methods can be far cheaper for some circuits, so check with [qsim-check](https://github.com/devsoniclk/qsim-check) first.

**You supply the numbers.** `examples/profile.example.json` holds labelled placeholders, not figures for any real machine. Use your provider's measured system power and shot time and your site's PUE and grid intensity. MIT licensed, no dependencies.
