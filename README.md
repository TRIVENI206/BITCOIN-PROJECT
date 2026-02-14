# Bitcoin Script Interpreter (Simplified P2PKH Simulation)

A minimal, stack-based Bitcoin Script interpreter implemented in Python. It supports a subset of Bitcoin opcodes and simulates the Pay-to-Public-Key-Hash (P2PKH) transaction validation flow using real ECDSA (SECP256k1) signature verification. Built as a learning tool to understand how Bitcoin Script execution works at a fundamental level.

## Features

- Stack-based execution engine (LIFO)
- Opcode dispatcher with dynamic resolution
- Supported opcodes: `OP_DUP`, `OP_EQUAL`, `OP_EQUALVERIFY`, `OP_HASH160`, `OP_CHECKSIG`
- HASH160 implementation (SHA-256 → RIPEMD-160)
- Real ECDSA signature verification using SECP256k1
- Full P2PKH script simulation (scriptSig + scriptPubKey)

## Architecture Overview

```
┌────────────┐     ┌────────────┐     ┌────────────┐
│  main.py   │────▶│ interpreter│────▶│  opcodes   │
│  (entry)   │     │  .py       │     │  .py       │
└────────────┘     └─────┬──────┘     └────────────┘
                         │
                    ┌────▼─────┐
                    │ stack.py │
                    └──────────┘
```

- **`stack.py`** — Implements a standard LIFO stack with `push`, `pop`, `peek`, and `is_empty` operations.
- **`opcodes.py`** — Contains all opcode implementations. Each opcode is a function that operates directly on the stack.
- **`interpreter.py`** — The `ScriptInterpreter` class iterates over a script array. Strings prefixed with `OP_` are dispatched to the corresponding function in `opcodes.py`. All other values are pushed onto the stack as data.
- **`main.py`** — Entry point. Generates an ECDSA keypair, constructs scripts, and executes demonstration flows.

**Final evaluation rule:** After execution, the interpreter evaluates the top stack item using Python truth semantics (`bool(value)`). An empty stack returns `False`.

## P2PKH Flow

P2PKH validation concatenates two scripts and executes them sequentially:

**scriptSig** (provided by spender):
```
[<signature>, <pubkey>]
```

**scriptPubKey** (from the UTXO):
```
["OP_DUP", "OP_HASH160", <pubkey_hash>, "OP_EQUALVERIFY", "OP_CHECKSIG"]
```

**Execution steps:**

| Step | Operation | Stack (top → bottom) |
|------|-----------|---------------------|
| 1 | Push signature | `[sig]` |
| 2 | Push pubkey | `[pubkey, sig]` |
| 3 | `OP_DUP` | `[pubkey, pubkey, sig]` |
| 4 | `OP_HASH160` | `[hash, pubkey, sig]` |
| 5 | Push expected hash | `[expected, hash, pubkey, sig]` |
| 6 | `OP_EQUALVERIFY` | `[pubkey, sig]` (fails if mismatch) |
| 7 | `OP_CHECKSIG` | `[True/False]` |

- `OP_HASH160` ensures the pubkey matches the address (hash commitment).
- `OP_EQUALVERIFY` aborts execution if the hashes differ.
- `OP_CHECKSIG` verifies the signature against the pubkey.

Final script validity depends on the top stack item evaluating to `True`.

## Cryptography Details

### HASH160
Computes `RIPEMD-160(SHA-256(data))`. Used in Bitcoin to derive compact, collision-resistant identifiers from public keys. `OP_HASH160` attempts hex decoding first; if the input is not valid hex, it falls back to UTF-8 encoding.

### ECDSA (SECP256k1)
`OP_CHECKSIG` uses the `ecdsa` library to perform real elliptic curve signature verification on the `secp256k1` curve (the same curve used by Bitcoin). The message signed is a fixed placeholder (`b"transaction_data"`), not a real transaction hash.

## How to Run

### Setup

Python 3.10+ recommended.

```sh
python -m venv venv
```

Activate the virtual environment:

**Windows:**
```sh
venv\Scripts\activate
```

**Mac/Linux:**
```sh
source venv/bin/activate
```

Install dependencies:
```sh
pip install -r requirements.txt
```

### Run

```sh
python main.py
```

## Example Output

```
Success: Script executed without error.
Test Passed: Caught expected failure (OP_EQUALVERIFY failed)
Result: True
Result: True
Result: False
P2PKH Result: True
```

- Line 1: `OP_EQUALVERIFY` passes for matching values.
- Line 2: `OP_EQUALVERIFY` correctly rejects mismatched values.
- Line 3: Interpreter evaluates non-empty hash output as `True`.
- Line 4: `OP_CHECKSIG` returns `True` for a valid ECDSA signature.
- Line 5: `OP_CHECKSIG` returns `False` for an invalid signature.
- Line 6: Full P2PKH simulation succeeds.

## Limitations

- No DER-encoded signature parsing
- No SIGHASH type handling
- No multi-signature (`OP_CHECKMULTISIG`) support
- No Bitcoin transaction parsing or serialization
- Limited opcode coverage (6 opcodes)
- Fixed message for signing (no real transaction digest)
- Not consensus-compatible with Bitcoin Core

## Future Improvements

- Additional opcodes (`OP_IF`, `OP_NOTIF`, `OP_RETURN`, `OP_CHECKMULTISIG`)
- Execution trace mode for step-by-step stack visualization
- Script debugging output with per-opcode stack snapshots
- DER signature parsing and SIGHASH support
- Full transaction structure parsing
- Multi-signature flow simulation

## Project Structure

```
bitcoin_script_interpreter/
├── stack.py           # Stack data structure
├── opcodes.py         # Opcode implementations
├── interpreter.py     # Script execution engine
├── main.py            # Entry point and demos
├── README.md          # Documentation
└── requirements.txt   # Python dependencies
```

## License

This project is for educational purposes.
