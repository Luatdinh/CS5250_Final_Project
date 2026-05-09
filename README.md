# CS5250 Final Project - Quantum Random Number Generator

This project is a Quantum Random Number Generator (QRNG) written in Python using Qiskit.

The program can run in two modes:

1. `simulator` mode - runs locally with Qiskit Aer.
2. `ibm` mode - sends the circuit to IBM Quantum hardware using Qiskit Runtime.

## Main file

```text
src/quantum_random_source.py
```

## Install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run locally first

```bash
python3 src/quantum_random_source.py --mode simulator --bits 8 --shots 64 --show-circuit
```

## Save IBM Quantum account

Get your API key and instance CRN from:

```text
https://quantum.cloud.ibm.com
```

Then run:

```bash
python3 src/quantum_random_source.py   --save-ibm-account "YOUR_IBM_API_KEY"   --instance "YOUR_IBM_INSTANCE_CRN"   --overwrite-account
```

## Run on IBM Quantum hardware

```bash
python3 src/quantum_random_source.py --mode ibm --bits 8 --shots 64 --show-circuit
```

Optional specific backend:

```bash
python3 src/quantum_random_source.py --mode ibm --bits 8 --shots 64 --backend ibm_brisbane --show-circuit
```

## Important

Do not upload your real IBM API key to GitHub. The key should only be typed into the terminal when saving your account.
