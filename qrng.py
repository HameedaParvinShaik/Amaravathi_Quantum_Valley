from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator, noise
from qiskit.visualization import plot_histogram
import matplotlib.pyplot as plt

# -------------------------------
# Function: Single Random Number
# -------------------------------
def generate_single_random_number(n_bits=6):
    qc = QuantumCircuit(n_bits, n_bits)
    qc.h(range(n_bits))   # Superposition
    qc.measure(range(n_bits), range(n_bits))  # Measure

    simulator = AerSimulator()
    t_qc = transpile(qc, simulator)
    job = simulator.run(t_qc, shots=1)
    result = job.result()
    counts = result.get_counts()

    bitstring = list(counts.keys())[0]
    decimal_value = int(bitstring, 2)

    print(f"Random bitstring: {bitstring}")
    print(f"Decimal value: {decimal_value}")
    return bitstring, decimal_value

# -------------------------------
# Function: Histogram (Ideal)
# -------------------------------
def generate_histogram(n_bits=6, shots=1024):
    qc = QuantumCircuit(n_bits, n_bits)
    qc.h(range(n_bits))
    qc.measure(range(n_bits), range(n_bits))

    simulator = AerSimulator()
    t_qc = transpile(qc, simulator)
    job = simulator.run(t_qc, shots=shots)
    result = job.result()
    counts = result.get_counts()

    print(f"\nIdeal distribution with {shots} shots:")
    print(counts)

    plot_histogram(counts, title="Ideal QRNG Distribution")
    plt.show()

# -------------------------------
# Function: Histogram (Noisy)
# -------------------------------
def generate_noisy_histogram(n_bits=6, shots=1024, error_prob=0.05):
    qc = QuantumCircuit(n_bits, n_bits)
    qc.h(range(n_bits))
    qc.measure(range(n_bits), range(n_bits))

    # Define simple noise model (bit-flip + readout error)
    error_model = noise.NoiseModel()

    # Add measurement error
    bit_flip = noise.pauli_error([("X", error_prob), ("I", 1 - error_prob)])
    meas_error = noise.errors.readout_error.ReadoutError([[1 - error_prob, error_prob],
                                                          [error_prob, 1 - error_prob]])

    # Apply noise to all qubits
    for qubit in range(n_bits):
        error_model.add_all_qubit_quantum_error(bit_flip, ['h'])
        error_model.add_all_qubit_readout_error(meas_error, [qubit])

    simulator = AerSimulator(noise_model=error_model)
    t_qc = transpile(qc, simulator)
    job = simulator.run(t_qc, shots=shots)
    result = job.result()
    counts = result.get_counts()

    print(f"\nNoisy distribution with {shots} shots (error_prob={error_prob}):")
    print(counts)

    plot_histogram(counts, title=f"Noisy QRNG Distribution (p={error_prob})")
    plt.show()

# -------------------------------
# MAIN EXECUTION
# -------------------------------
print("---- Single Random Number ----")
generate_single_random_number(n_bits=6)

print("\n---- Probability Distribution (Ideal) ----")
generate_histogram(n_bits=6, shots=1024)

print("\n---- Probability Distribution (Noisy) ----")
generate_noisy_histogram(n_bits=6, shots=1024, error_prob=0.05)
