from interpreter import ScriptInterpreter
from ecdsa import SigningKey, SECP256k1
import hashlib

def main():
    # Success case
    script = ["hello", "hello", "OP_EQUALVERIFY"]

    interpreter = ScriptInterpreter()
    try:
        interpreter.execute(script)
        print("Success: Script executed without error.")
    except Exception as e:
        print(f"Failed: {e}")

    # Failure case
    script_fail = ["hello", "world", "OP_EQUALVERIFY"]
    try:
        interpreter = ScriptInterpreter()
        interpreter.execute(script_fail)
        print("Success: Script executed without error (unexpected).")
    except Exception as e:
        print(f"Test Passed: Caught expected failure ({e})")

    # OP_HASH160 demo
    script_hash = ["hello", "OP_HASH160"]
    try:
        interpreter = ScriptInterpreter()
        result = interpreter.execute(script_hash)
        print(f"Result: {result}")
    except Exception as e:
        print(f"Failed: {e}")

    # Generate real keypair
    sk = SigningKey.generate(curve=SECP256k1)
    vk = sk.verifying_key
    message = b"transaction_data"
    signature = sk.sign(message)

    pubkey_hex = vk.to_string().hex()
    signature_hex = signature.hex()

    # OP_CHECKSIG demo (valid)
    try:
        interpreter = ScriptInterpreter()
        result = interpreter.execute([signature_hex, pubkey_hex, "OP_CHECKSIG"])
        print(f"Result: {result}")
    except Exception as e:
        print(f"Failed: {e}")

    # OP_CHECKSIG demo (invalid)
    try:
        interpreter = ScriptInterpreter()
        result = interpreter.execute(["bad_signature", pubkey_hex, "OP_CHECKSIG"])
        print(f"Result: {result}")
    except Exception as e:
        print(f"Failed: {e}")

    # P2PKH simulation with real keys
    sha = hashlib.sha256(bytes.fromhex(pubkey_hex)).digest()
    ripemd = hashlib.new("ripemd160")
    ripemd.update(sha)
    pubkey_hash = ripemd.hexdigest()

    script_sig = [signature_hex, pubkey_hex]
    script_pubkey = ["OP_DUP", "OP_HASH160", pubkey_hash, "OP_EQUALVERIFY", "OP_CHECKSIG"]

    combined = script_sig + script_pubkey
    try:
        interpreter = ScriptInterpreter()
        result = interpreter.execute(combined)
        print(f"P2PKH Result: {result}")
    except Exception as e:
        print(f"P2PKH Failed: {e}")

if __name__ == "__main__":
    main()
