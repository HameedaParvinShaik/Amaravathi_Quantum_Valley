# qrng_core.py


from qiskit import QuantumCircuit, transpile
from qiskit_aer import Aer
import base64
import matplotlib.pyplot as plt


# ---------------------------
# 1. Generate Quantum Random bits
# ---------------------------
def qrng_bits(n_bits=256, batch_size=16):
   
    backend = Aer.get_backend("qasm_simulator")
    bits = ""

    while len(bits) < n_bits:
        chunk = min(batch_size, n_bits - len(bits))
        qc = QuantumCircuit(chunk, chunk)
        qc.h(range(chunk))              # superposition
        qc.measure(range(chunk), range(chunk))
        result = backend.run(transpile(qc, backend), shots=1).result()
        outcome = list(result.get_counts().keys())[0]
        bits += outcome.zfill(chunk)    # ensure full length
    return bits


# ---------------------------
# 2. Generate Quantum Key (for Fernet)
# ---------------------------
def generate_quantum_key():
   
    bitstring = qrng_bits(256, batch_size=16)  
    key_bytes = int(bitstring, 2).to_bytes(32, byteorder="big")

    fernet_key = base64.urlsafe_b64encode(key_bytes)
    return fernet_key


# ---------------------------
# 3. Sanity Check (Monobit Test)
# ---------------------------
def monobit_check(bitstr):
    n = len(bitstr)
    ones = bitstr.count("1")
    zeros = n - ones
    balance = abs(ones - zeros) / n
    return {
        "length": n,
        "ones": ones,
        "zeros": zeros,
        "balance_abs_diff_ratio": round(balance, 3),
    }


# ---------------------------
# 4.  the Circuit
# ---------------------------
def show_circuit(n_bits=8):
    qc = QuantumCircuit(n_bits, n_bits)
    qc.h(range(n_bits))
    qc.measure(range(n_bits), range(n_bits))
    qc.draw(output="mpl")
    plt.savefig("qrng_circuit.png")
    print("Circuit saved as qrng_circuit.png successfully!")
    return qc


# ---------------------------
# DEMO
# ---------------------------
if __name__ == "__main__":
    rand_bits = qrng_bits(32, batch_size=8)
    print("🔹 Quantum Random Bits (32):", rand_bits)

    fkey = generate_quantum_key()
    print("🔹 Fernet Key (for encryption):", fkey)

    report = monobit_check(rand_bits)
    print("🔹 Sanity Check:", report)

    show_circuit(8)
