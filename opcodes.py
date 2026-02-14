import hashlib
from ecdsa import VerifyingKey, SECP256k1, BadSignatureError

def OP_DUP(stack):
    value = stack.peek()
    stack.push(value)

def OP_EQUAL(stack):
    val1 = stack.pop()
    val2 = stack.pop()
    stack.push(int(val1 == val2))

def OP_EQUALVERIFY(stack):
    val1 = stack.pop()
    val2 = stack.pop()
    
    if val1 != val2:
        raise ValueError("OP_EQUALVERIFY failed")

def OP_HASH160(stack):
    value = stack.pop()

    if isinstance(value, str):
        try:
            value = bytes.fromhex(value)
        except ValueError:
            value = value.encode("utf-8")

    sha = hashlib.sha256(value).digest()

    ripemd = hashlib.new("ripemd160")
    ripemd.update(sha)

    stack.push(ripemd.hexdigest())

def OP_CHECKSIG(stack):
    pubkey_hex = stack.pop()
    signature_hex = stack.pop()

    try:
        vk = VerifyingKey.from_string(
            bytes.fromhex(pubkey_hex),
            curve=SECP256k1
        )

        message = b"transaction_data"

        vk.verify(bytes.fromhex(signature_hex), message)
        stack.push(True)

    except (BadSignatureError, Exception):
        stack.push(False)
