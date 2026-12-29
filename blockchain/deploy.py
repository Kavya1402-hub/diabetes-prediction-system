"""python -m blockchain.deploy  (uses the precompiled contract in build.json)"""
import json, os
from pathlib import Path
from dotenv import load_dotenv
from web3 import Web3

load_dotenv()
c = json.loads(Path(__file__).with_name("build.json").read_text())
w3 = Web3(Web3.HTTPProvider(os.environ["RPC_URL"]))
tx = w3.eth.contract(abi=c["abi"], bytecode=c["bin"]).constructor().transact({"from": w3.eth.accounts[0]})
print("CONTRACT_ADDRESS=" + w3.eth.wait_for_transaction_receipt(tx).contractAddress)
