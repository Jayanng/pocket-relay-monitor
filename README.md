# Pocket Relay Monitor

A relay says a block has a hash. Ask the public chain directly, compare the
two, and you know whether the relay told the truth. No key, no account, no
payment.

Live: https://pocket-relay-monitor.vercel.app

## The method

One question, two sources, one comparison.

1. Your relay returns a block hash. That is source one.
2. The monitor asks the public Beta RPC for the same block, directly, with
   no gateway and no supplier in the middle. That is source two.
3. If the hashes match, the relay told the truth. If they differ, do not
   trust it.

Three rules keep it honest. The relay and the direct query must ask for the
same block. The direct source must be independent, asking the same supplier
twice is an echo, not a cross-check. And the check proves the data is true,
not that the supplier was paid. Payment happens on chain after the relay,
through a claim and a proof.

## The recorded relay

On Dec 9, 2026, a SAGE gateway on Beta TestNet relayed CometBFT block 1
and got hash
`43D60C4DC5BFEC0084F4044C506AFCD840E113851C77AE0514606231CFE3F074`. The public
Beta RPC returned the same hash. Identical.

Session 1b138222, service pnf-pocket-beta, 32 endpoints. Gateway
`pokt14cwla5uxrutd9qfhj8736r4wjct7uctpfuvq8n`, staked 5,000 test POKT.
App `pokt1yz4wa2uqv77nfvxhh7ql0v7dcf8j56g3f4u25z`, staked 1,000 test POKT.
The gateway deployment and its guide are at
https://github.com/Jayanng/pocket-sage-gateway-deployment

Beta TestNet only, free faucet POKT. No mainnet, no paid service.

## Files

- `index.html`: the live page. A form to run a check, the recorded relay,
  and the method. Static, no build step.
- `assets/pokt-icon.png`: the Pocket logo, the pd disc, used in the page
  header.
- `api/check.py`: the serverless function. Takes `height` and
  `relayed_hash`, asks the public Beta RPC, compares, returns JSON.
- `monitor.py`: the same check as a command line tool. Standard library
  only.

## Run it locally

```bash
python3 monitor.py
```

That checks the recorded Dec 9 relay against the live Beta RPC. It prints
both hashes and PASS, exit 0.

```bash
python3 monitor.py --relayed-hash <hash> --height <n>
```

That checks a relay you ran yourself. Pass the hash your relay returned
and the block height you asked for.

```bash
python3 monitor.py --relayed-hash 0000000000000000000000000000000000000000000000000000000000000000 --height 1
```

A wrong hash, to prove the monitor catches a mismatch. It prints FAIL,
exit 1.

## Use the API

```
GET /api/check?height=1&relayed_hash=43D60C4DC5BFEC0084F4044C506AFCD840E113851C77AE0514606231CFE3F074
```

Response:

```json
{
  "result": "PASS",
  "height": 1,
  "relayed_hash": "43D60C4DC5BFEC0084F4044C506AFCD840E113851C77AE0514606231CFE3F074",
  "direct_hash": "43D60C4DC5BFEC0084F4044C506AFCD840E113851C77AE0514606231CFE3F074",
  "rpc": "https://sauron-rpc.beta.infra.pocket.network"
}
```

Omit `relayed_hash` and it checks the recorded Dec 9 relay. `result` is
PASS, FAIL, or ERROR.

## Deploy it on Vercel

From GitHub, the easy way:

1. Fork this repo.
2. In Vercel, add a new project, import the fork.
3. No build command, no environment variables. Deploy.

From the command line, with the Vercel CLI:

```bash
vercel
```

That is it. The page is static, the check is one Python function.

## Build one yourself

The whole monitor is about 60 lines of Python. The core is three steps:
ask the relay for a hash, ask the public RPC for the same block, compare.
The direct check is one GET to
`https://sauron-rpc.beta.infra.pocket.network/block?height=<n>`, and the
hash is `result.block_id.hash` in the JSON. Everything else is a form
around it.

## Sources

- https://github.com/Jayanng/pocket-sage-gateway-deployment
- https://docs.pocket.network/protocol/architecture/
- https://explorer.pocket.network/params

Built by Jayanng, a Pocket Network ambassador. Part 3 of the series
"Verify, don't trust, build a Pocket relay verifier."
