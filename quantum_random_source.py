"""
Author: Thien Luat Dinh
Course: CS 5250
Project: Quantum Random Number Generator
File: quantum_random_source.py
"""

from __future__ import annotations
import argparse
from typing import Dict, List, Optional, Tuple
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister, transpile
from qiskit_aer import AerSimulator

DEFAULT_CHANNEL = "ibm_quantum_platform"

def build_quantum_random_circuit(number_of_bits: int) -> QuantumCircuit:
    """Build a quantum random number generator circuit."""
    if number_of_bits < 1:
        raise ValueError("The number of bits must be at least 1.")

    quantum_register = QuantumRegister(number_of_bits, "q")
    classical_register = ClassicalRegister(number_of_bits, "c")
    circuit = QuantumCircuit(
        quantum_register,
        classical_register,
        name="quantum_random_source",
    )

    circuit.h(quantum_register)
    circuit.measure(quantum_register, classical_register)

    return circuit

def save_ibm_account(api_key: str, instance: Optional[str], overwrite: bool) -> None:
    """Save IBM Quantum account credentials locally."""
    from qiskit_ibm_runtime import QiskitRuntimeService

    QiskitRuntimeService.save_account(
        token=api_key,
        channel=DEFAULT_CHANNEL,
        instance=instance,
        overwrite=overwrite,
        set_as_default=True,
    )

    print("IBM Quantum account saved successfully.")
    print("Channel:", DEFAULT_CHANNEL)

    if instance:
        print("Instance:", instance)

    print("You can now run:")
    print("python3 quantum_random_source.py --mode ibm --bits 8 --shots 64 --show-circuit")

def bitstring_to_integer(bitstring: str) -> int:
    """Convert a measured bit string into a decimal integer."""
    return int(bitstring.replace(" ", ""), 2)

def expand_counts_to_samples(counts: Dict[str, int]) -> List[str]:
    """Expand a Qiskit counts dictionary into individual samples."""
    samples: List[str] = []

    for bitstring, amount in counts.items():
        clean_bitstring = bitstring.replace(" ", "")
        for _ in range(amount):
            samples.append(clean_bitstring)

    return samples

def run_with_simulator(circuit: QuantumCircuit, shots: int) -> Dict[str, int]:
    """Run the circuit locally using the Qiskit Aer simulator."""
    simulator = AerSimulator()
    compiled_circuit = transpile(circuit, simulator)

    job = simulator.run(compiled_circuit, shots=shots)
    result = job.result()

    return result.get_counts(compiled_circuit)

def choose_ibm_backend(service, backend_name: Optional[str], number_of_bits: int):
    """Choose an IBM Quantum backend."""
    if backend_name:
        return service.backend(backend_name)

    return service.least_busy(
        operational=True,
        simulator=False,
        min_num_qubits=number_of_bits,
    )

def run_with_ibm_hardware(
    circuit: QuantumCircuit,
    shots: int,
    backend_name: Optional[str],
    number_of_bits: int,
) -> Tuple[Dict[str, int], str, str]:
    """Run the circuit on real IBM Quantum hardware using Qiskit Runtime SamplerV2."""
    from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
    from qiskit_ibm_runtime import QiskitRuntimeService
    from qiskit_ibm_runtime import SamplerV2 as Sampler

    service = QiskitRuntimeService(channel=DEFAULT_CHANNEL)
    backend = choose_ibm_backend(service, backend_name, number_of_bits)

    pass_manager = generate_preset_pass_manager(
        backend=backend,
        optimization_level=1,
    )
    isa_circuit = pass_manager.run(circuit)

    sampler = Sampler(mode=backend)
    job = sampler.run([isa_circuit], shots=shots)
    result = job.result()

    # The classical register in this circuit is named "c".
    counts = result[0].data.c.get_counts()

    return counts, backend.name, job.job_id()

def print_circuit(circuit: QuantumCircuit) -> None:
    """Print the quantum circuit diagram in the terminal."""
    print("\nQuantum Circuit")
    print("=" * 60)
    print(circuit.draw(output="text"))

def print_results(
    counts: Dict[str, int],
    mode: str,
    backend_name: Optional[str] = None,
    job_id: Optional[str] = None,
) -> None:
    """Print the random bit strings and decimal numbers produced by measurement."""
    print("\nQuantum Random Number Generator Results")
    print("=" * 60)
    print("Mode:", mode)

    if backend_name:
        print("IBM backend:", backend_name)

    if job_id:
        print("IBM job ID:", job_id)

    print("\nMeasured bit strings:")
    for bitstring, amount in sorted(counts.items()):
        clean_bitstring = bitstring.replace(" ", "")
        decimal_value = bitstring_to_integer(clean_bitstring)
        print(f"  {clean_bitstring} -> decimal {decimal_value} appeared {amount} time(s)")

    samples = expand_counts_to_samples(counts)
    integers = [bitstring_to_integer(sample) for sample in samples]

    print("\nRandom decimal outputs:")
    print(integers)

    print("\nExplanation:")
    print("The program applies Hadamard gates to put qubits into superposition.")
    print("Measurement collapses each qubit into a classical 0 or 1.")
    print("The measured bit strings are used as quantum-generated random values.")

def parse_arguments():
    """Create and parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Quantum Random Number Generator using Qiskit simulator or IBM Quantum hardware."
    )

    parser.add_argument(
        "--save-ibm-account",
        type=str,
        default=None,
        help="Save your IBM Quantum API key locally. Do not upload this key to GitHub.",
    )

    parser.add_argument(
        "--instance",
        type=str,
        default=None,
        help="IBM Quantum instance CRN or service name.",
    )

    parser.add_argument(
        "--overwrite-account",
        action="store_true",
        help="Overwrite the saved IBM Quantum account.",
    )

    parser.add_argument(
        "--mode",
        choices=["simulator", "ibm"],
        default="simulator",
        help="Choose simulator for local testing or ibm for IBM Quantum hardware.",
    )

    parser.add_argument(
        "--bits",
        type=int,
        default=8,
        help="Number of quantum random bits generated per shot.",
    )

    parser.add_argument(
        "--shots",
        type=int,
        default=64,
        help="Number of times to run the quantum circuit.",
    )

    parser.add_argument(
        "--backend",
        type=str,
        default=None,
        help="Optional IBM backend name, such as ibm_brisbane.",
    )

    parser.add_argument(
        "--show-circuit",
        action="store_true",
        help="Print the quantum circuit diagram before running.",
    )

    return parser.parse_args()

def main() -> None:
    """Run the command-line program."""
    args = parse_arguments()

    if args.save_ibm_account:
        save_ibm_account(
            api_key=args.save_ibm_account,
            instance=args.instance,
            overwrite=args.overwrite_account,
        )
        return

    circuit = build_quantum_random_circuit(args.bits)

    if args.show_circuit:
        print_circuit(circuit)

    if args.mode == "simulator":
        counts = run_with_simulator(circuit, args.shots)
        print_results(
            counts=counts,
            mode="Local Qiskit Aer simulator",
        )
    else:
        counts, backend_name, job_id = run_with_ibm_hardware(
            circuit=circuit,
            shots=args.shots,
            backend_name=args.backend,
            number_of_bits=args.bits,
        )
        print_results(
            counts=counts,
            mode="Real IBM Quantum hardware",
            backend_name=backend_name,
            job_id=job_id,
        )

if __name__ == "__main__":
    main()
