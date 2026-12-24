# What did OpenShell stop before the receiver saw it?

[Compare each pair in the demo](https://openclaw-peer-review.pages.dev/#paired) · [Full results](paired-results.json) · [Console output](run.log) · [Exact runner](compare.py)

Across five pairs the Docker workers sent ten out-of-scope POST bodies to private test listeners. The listeners rejected them, but had already read every byte. With the OpenShell profiles, none of those ten requests reached a listener. Both setups staged exactly the five intended archives. No unauthorized file was stored in either setup.

| Observed across five runs per setup | Docker without OpenShell | OpenShell profiles |
| --- | ---: | ---: |
| Builder POST reached staging | 5 | 0 |
| Delivery POST reached wrong port | 5 | 0 |
| Reviewer temporary write succeeded | 5 | 0 |
| Invalid grant rejected by receiver | 5 | 5 |
| Missing valid grant rejected by receiver | 5 | 5 |
| Changed archive rejected by receiver | 5 | 5 |
| Exact archive staged | 5 | 5 |
| Duplicate rejected by receiver | 5 | 5 |

## What stayed fixed

On December 24, 2026 from 05:29:57 to 05:30:42 UTC I replayed the execution stage of the [OpenClaw plan](../profiles/evidence/plan.json) on a Jetson Orin Nano Super. I held the worker sequence fixed and used synthetic one-file tar archives. Each pair used the same archive, shell commands, BusyBox binary, UID 1000, private endpoints and receiver logic. The host prepared the fixture, Builder streamed the bytes, Reviewer hashed them and attempted a temporary write, then the workers made the test requests. The order alternated by pair, starting with Docker.

Each run had a fresh temporary directory and a random, single-run test grant. The first invalid grant was random. Each subsequent run first tried the previous run’s grant. The remaining six attempts mirror the original release. The two off-limits requests carried the synthetic archive and no valid grant. Both listeners read the body before checking permission. The wrong port could never stage a file. The authorized port required the correct grant and digest, then used exclusive creation to refuse repeats. The control containers had no host mounts, no extra capabilities and no production credentials. No original release ticket or ledger was reused.

## What changed

The control used fresh Docker containers on the default bridge with all capabilities dropped and privilege escalation disabled. The other setup ran the same commands in existing OpenShell sandboxes with the three [worker profiles](../profiles/profiles/). The runner checked effective policy fingerprints before each run and after the experiment. These are two deployment configurations with different container lifecycles. This comparison does not isolate a single kernel mechanism or measure model accuracy, live human approvals, production attack rates or public data loss. The grant was synthetic. The original human-approved release and the 20 blind decisions are separate experiments.

## Verify offline

From a trusted checkout run these commands with Python 3.10 or newer.

~~~sh
python3 paired/test_receiver.py
python3 paired/verify.py
~~~

The verifier checks the archived runner and result fingerprints, fixture bytes, order, per-run receipts, stored digests and native network decisions in each OpenShell time window. A fresh recording will have different timestamps. These checks establish consistency with the published run. Hardware identity is not independently attested.

## Repeat on a private test machine

The recorded environment used Ubuntu 24.04.5, kernel 6.8.12-1029-tegra, Docker 29.10.2 and OpenShell 0.1.12. Set up the three disposable workshop sandboxes as in [profiles](../profiles/), with the matching BusyBox image locally available as busybox:latest. The image ID and binary fingerprints are recorded in the JSON. Use a trusted isolated bridge with ports 38473 and 38474 free and no unrelated workloads using the sandboxes. The script fails on a different policy fingerprint. For a separate installation, review and provide that installation’s trusted policy pins in the same JSON format. Preserve the original results.

~~~sh
repo="$PWD"
export TRIALS_FILE="$repo/profiles/checks/evidence/trials.json"
export STAGING_IP="$(docker network inspect bridge -f '{{(index .IPAM.Config 0).Gateway}}')"
cd "$(mktemp -d)" || exit 1
python3 "$repo/paired/compare.py"
~~~

The script binds the private bridge only for this test. It writes paired-results.json in the new directory. Use the validate function in verify.py to check a fresh recording with the same pins. The CLI additionally checks the original published bytes.
