"""Only a random record id and a SHA-256 of ciphertext go on chain."""
import hashlib, json, os
from pathlib import Path

def _contract():
    from web3 import Web3
    w3 = Web3(Web3.HTTPProvider(os.environ["RPC_URL"], request_kwargs={"timeout": 5}))
    abi = json.loads((Path(__file__).with_name("build.json")).read_text())["abi"]
    return w3, w3.eth.contract(address=os.environ["CONTRACT_ADDRESS"], abi=abi)

def _args(record_id, blob):
    return record_id.bytes.ljust(32, b"\0"), hashlib.sha256(bytes(blob)).digest()

def register(record_id, blob):
    """Returns the transaction hash, or '' if it could not be registered."""
    try:
        w3, c = _contract()
        tx = c.functions.register(*_args(record_id, blob)).transact({"from": w3.eth.accounts[0]})
        ok = w3.eth.wait_for_transaction_receipt(tx, timeout=10).status == 1
        return "0x" + bytes(tx).hex() if ok else ""
    except Exception:
        return ""

def status(record_id, blob):
    try:
        _, c = _contract()
        rid, digest = _args(record_id, blob)
        stored, time = c.functions.proofs(rid).call()
    except Exception:
        return "unavailable"
    if time == 0:
        return "not registered"
    return "verified" if stored == digest else "altered"
