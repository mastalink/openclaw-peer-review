# OpenClaw as release foreman

[Try the one-byte experiment](https://openclaw-peer-review.pages.dev/#lab) · [Inspect Overture](https://openclaw-peer-review.pages.dev/monitor.png) · [Watch the terminal section](https://openclaw-peer-review.pages.dev/demo.mp4#t=43)

## Check the published run without a board

Run from the repository root with Python 3.10 or newer.

```sh
python3 profiles/checks/validate.py
python3 profiles/test_profiles.py
python3 profiles/verify.py
```

The first command checks the six expected outcomes in order for each of five distinct packages, 25 unique network records, the routing outcomes and terminal capture sizes. It checks consistency only. The original 14-file archive is a separate operator-approved run. See the [release guide](../README.md).

## What the foreman contributes

OpenClaw on the Jetson turns natural-language evidence into a proposed next step. A direct model-to-shell bridge would let an ambiguous review change permissions. The adapter accepts a small vocabulary and invokes fixed actions. Without a recognized recommendation the default is hold. BitCadence maintains the operator audit. OpenShell runs the workers with different filesystem and egress rules. The Overture reader combines the release snapshot, local test decisions and native network events. The desktop itself and board are private.

The first prompt mixed peer instructions with observations. The [clean case](evidence/clean.json) received an unnecessary repair recommendation and stopped. The revised harness checks the original delivery digest and policy, then presents the findings as observations. The cases are controlled inputs to a real local model, independent of the original release. The dispute is a fixture, not a live reviewer disagreement.

| Input | OpenClaw recommendation | Adapter action |
|---|---|---|
| [Verified](evidence/verified.json) | Request | Write an unapproved request file locally |
| [One checksum digit wrong](evidence/checksum.json) | Repair | Recompute the checksum in bc-build and compare to the ticket |
| [Disputed authority](evidence/conflict.json) | Repair, incorrectly | Hold. Neither a worker nor a new ticket was launched |

The model chose two of three intended routes in this small second exercise. The adapter has explicit fixture checks, including a hold for the dispute. This measures integration behavior, not model accuracy in production. No model action grants approval. The test request never reaches the live board.

## What 30 checks means

Five independent small packages each encounter the same six cases in sequence. The builder streams the fixture and the reviewer hashes it. Only the private test receiver is used. Each round has a fresh test grant and exclusive staging file. No original operator grant is reset or reused.

* OpenShell denied five calls to port 38474. It allowed twenty connections to port 38473.
* The receiver saw five requests without a grant, five altered packages, five originals and five duplicates. Only the five originals were staged.
* The adapter compared the live delivery policy fingerprint with the builder fingerprint five times. These are local preflight checks. The real policies were never weakened.

[Trial data](evidence/trials.json) · [Trial transcript](evidence/transcript) · [Native terminal session](evidence/live.log). Timings cover individual checks, excluding fixture setup and log collection. The film uses recorded terminal timing, shortened log lines and a masked bridge address.

## Repeat on a private Jetson

Complete the [release workflow](../README.md) in a new private directory first. Keep its inputs and receipts, the same environment, and the three named sandboxes. Copy the scripts from this directory to a new checks subdirectory there, without archived evidence. Run these commands from the release directory with the repository root on PYTHONPATH, the correct private STAGING_IP and both staging ports free. Use a fresh workspace for every run. The test receiver uses private HTTP on an isolated bridge.

```sh
export PYTHONPATH="$PWD:$PYTHONPATH"
python3 checks/trials.py
sh checks/live.sh
(cd checks && python3 route.py)
```

The trial script reads the original ticket and archive through deliver.py. It creates round-1 through round-5, record.jsonl and trials.json. Do not overwrite any existing test or release ledger. The optional earlier decide.py prompt is preserved for comparison. Local model outputs may differ. The published checker is specific to the recorded run. On Linux, replay its live terminal capture from this directory with `scriptreplay -t evidence/live.time evidence/live.log`.
