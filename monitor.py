#!/usr/bin/env python3
"""Pocket relay monitor, S2-SA-04 Part 3.

Asks two independent sources for the same block and compares the hashes.
One source is the relay (a hash your gateway returned). The other is the
public Beta RPC, asked directly, with no gateway and no supplier in the
middle. If the hashes match, the relay told the truth. If they differ,
something is wrong.

Usage:
  python3 monitor.py
      Checks the recorded Dec 9 relay, block 1, against the live Beta RPC.
  python3 monitor.py --relayed-hash <hash> --height <n>
      Checks a relay you ran yourself. Pass the hash your relay returned
      and the block height you asked for.
  python3 monitor.py --relayed-hash 0000... --height 1
      A wrong hash, to prove the monitor catches a mismatch.

No key, no account, no payment. The direct check reads public data.
The recorded relay ran Dec 9, 2026, on Beta TestNet with free faucet POKT,
session 1b138222, pnf-pocket-beta, through the SAGE gateway in
https://github.com/Jayanng/pocket-sage-gateway-deployment
"""
import argparse
import json
import sys
import urllib.request

RPC_URL = "https://sauron-rpc.beta.infra.pocket.network"
RECORDED_HASH = "43D60C4DC5BFEC0084F4044C506AFCD840E113851C77AE0514606231CFE3F074"
RECORDED_HEIGHT = 1


def direct_hash(height):
    url = f"{RPC_URL}/block?height={height}"
    req = urllib.request.Request(url, headers={"User-Agent": "pocket-relay-monitor"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.load(resp)
    return data["result"]["block_id"]["hash"]


def main():
    parser = argparse.ArgumentParser(description="Check a Pocket relay against direct RPC.")
    parser.add_argument("--height", type=int, default=RECORDED_HEIGHT,
                        help="Block height to check (default: 1).")
    parser.add_argument("--relayed-hash", default=RECORDED_HASH,
                        help="Hash the relay returned. Default is the recorded Dec 9 relay.")
    parser.add_argument("--rpc-url", default=RPC_URL,
                        help="Public RPC to ask directly.")
    args = parser.parse_args()

    print(f"Relayed hash: {args.relayed_hash}")
    try:
        direct = direct_hash(args.height)
    except Exception as exc:
        print(f"Direct RPC failed: {exc}")
        print("FAIL: could not ask the second source.")
        return 1
    print(f"Direct hash:  {direct}")
    print(f"Block height: {args.height}")
    if direct == args.relayed_hash:
        print("PASS: the relay told the truth.")
        return 0
    print("FAIL: the hashes differ. Do not trust this relay.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
