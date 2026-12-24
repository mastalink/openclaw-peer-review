# Peer review, then execute

[Watch the narrated Jetson replay and verify the evidence](https://openclaw-peer-review.pages.dev/) · [Earlier checklist run](https://openclaw-peer-review.pages.dev/run.json)

[Read the Workshop Wonders submission](https://dev.to/joe_amastalink_cfebeb1/my-holiday-agent-doesnt-trust-itself-peer-review-then-execute-54d6) · [94-second film](https://openclaw-peer-review.pages.dev/demo.mp4) · [Captions](https://openclaw-peer-review.pages.dev/captions.vtt)

## Same release steps, with and without OpenShell

**Ten out-of-scope requests reached private test listeners in Docker. Zero reached them with OpenShell.** Both configurations staged all five approved fixtures. The receiver rejected unauthorized files in both. [Inspect the five pairs](https://openclaw-peer-review.pages.dev/#paired) or [verify the receipts, controls and native logs](paired/).

## Who can move a release?

```mermaid
flowchart TD
    A[Two BitCadence peer jobs] -->|Findings| B[OpenClaw on Jetson]
    B -->|Recommendation| C{Adapter checks prerequisites}
    C -->|Dispute| H[Hold for review]
    C -->|Fixed repair| D[OpenShell Builder]
    D --> E[Read-only OpenShell Reviewer]
    E -->|Digest| F[BitCadence approval request]
    C -->|Ready| F
    F -->|Human approves exact bytes| G[OpenShell Delivery]
    G -->|One permitted endpoint| R[Private receiver checks grant and bytes]
    F -.-> O[Overture read-only monitor]
    R -.-> O
```

The diagram shows the available paths. The routing trials never granted approval. The original archive had its own human approval.

## Follow a patch through Overture

[Compare the desktop captures](https://openclaw-peer-review.pages.dev/#peers) · [Read the worker findings](coordination/) · [Inspect all 20 predictions](evaluation/)

Two BitCadence reviewers stopped a weak evidence checker. The new verifier pins 28 records from [the prior public revision](https://github.com/mastalink/openclaw-peer-review/tree/7d5c8f6398da39530dc00d7ff49830d320bf1471). It catches rewritten audit hashes, consistently replaced package digests and changes to the lock file itself. For a downloaded bundle use an independently trusted checker against a static copy with `python3 -I /trusted/evidence_lock.py /path/to/bundle`. Run the tests below only in a trusted checkout. The check compares published bytes and cannot certify the original hardware.

In a separate withheld-answer exercise, OpenClaw matched **14 of 20** author-labeled reviews. A request asks a human to decide. It never grants approval. Those decisions are separate from the 30 enforcement checks.

```sh
python3 -I evidence_lock.py .
python3 test_evidence.py
python3 evaluation/score.py
python3 coordination/verify.py
```

## What happens when the foreman gets it wrong?

OpenClaw recommended a repair in a disputed test case. The BitCadence adapter held the work. [See the real model outputs, three routing cases and 30 enforcement checks](profiles/checks/README.md). Run `python3 profiles/checks/validate.py` locally or [change one byte in your browser](https://openclaw-peer-review.pages.dev/#lab).

## Three workers, one delivery route

OpenClaw planned a release on a Jetson Orin Nano Super. The BitCadence adapter ran three distinct NVIDIA OpenShell profiles. Builder packaged 14 files offline. Reviewer independently hashed the archive and failed to write to its temporary directory. Delivery could reach a single staging endpoint. The receiver refused a closed gate (403), a changed byte (422) and a replay (409). The approved file reached private staging once (201).

[See Overture after delivery](https://openclaw-peer-review.pages.dev/overture.png) · [Read the profiles and reproduction guide](profiles/) · [Download the archive](https://openclaw-peer-review.pages.dev/workshop.tar) · [Inspect the operator audit](profiles/evidence/audit.json)

From the root, use Python 3.10 or newer. The last command also checks the downloaded archive and all of its members. No board credentials are needed for these checks.

```sh
python3 profiles/test_profiles.py
python3 profiles/verify.py
python3 profiles/verify.py workshop.tar
```

The archive contains the earlier checklist film and its supporting material. The current film shows that archive being delivered. The published records allow independent consistency checks. They cannot authenticate the private board or hardware.

## Earlier checklist experiment

[Watch the earlier film](https://openclaw-peer-review.pages.dev/checklist-demo.mp4) · [Check the earlier records](evidence/run.json)


From the repository root run `python3 verify_run.py` (Windows `py -3 verify_run.py`). Only the Python standard library is needed. The checker reads the [archived evidence](evidence/run.json), verifies eight file digests and checks the review dependencies, operator approval order, single-use log and all five network pairs. It checks consistency of the published records. It cannot authenticate the hardware or independently attest to the private board.

At **0:41** the film shows the actual operator approval. At **0:51** the host control starts. At **1:00** the sandbox results appear. The terminal player below the film is a separate rehearsal.

## Operator approval and verified execution

[Job baca4206](https://openclaw-peer-review.pages.dev/run.json) completed on December 23. The [board audit](https://openclaw-peer-review.pages.dev/audit.json) records operator approval at 22:05:58 UTC and worker completion at 22:07:46 UTC. The [Jetson log](https://openclaw-peer-review.pages.dev/accepted.log) shows the modified copy refused, the approved draft consumed once, and the replay refused.

The [five paired tests](https://openclaw-peer-review.pages.dev/pairs.json) used the approved checklist for local file checks and the fixed word `holiday` for HTTP. The host delivered five requests. OpenShell denied all five sandbox requests. All ten file digests matched the approval. The uncut terminal recording is an earlier independent rehearsal with a sample file.

## What actually ran

BitCadence is my private job board. The workshop profile in workshop.py runs OpenClaw on the Jetson host. Two completed review results feed its local Qwen model. The foreman drafts a checklist. Python appends a mandatory policy reminder and requests a BitCadence approval bound to the SHA-256 of that exact file. The model has no say over network policy. execute.py consumes a completed approval ticket once and calls the OpenShell CLI. OpenShell is installed on the Jetson, separate from the desktop binary.

The first Codex verdict was HOLD. We added a local exclusive lock per run directory. Concurrent starts produced one job, and retry returned the original ID. An interrupted request without a binding requires manual reconciliation. This is a single-host prototype. It trusts the local ledger, board and operator. The agent output is untrusted text and needs human inspection. No production publish permissions are exercised.

## Repeat the paired test independently

Use a Linux host with Python 3, wget, and a connected OpenShell gateway. Use an isolated host with a private Docker bridge IP and a fresh directory. The mock receiver listens briefly on the specified interface and accepts only a fixed seven-byte test payload at a random path. Do not bind it to a public address.

    openshell sandbox create --name bc-workshop --detach --from docker.io/library/busybox:latest
    export MOCK_BIND=$(ip -4 -o addr show docker0 | awk '{print $4}' | cut -d/ -f1)
    test -n "$MOCK_BIND" && python3 -c 'from execute import trial; trial(b"sample")'
    cat pairs.json
    openshell sandbox delete bc-workshop

Read the five receipts and compare each transcript with the OpenShell supervisor denials. A host control is a different network environment. The reason for the denial comes from the policy log. Public verification checks consistency of archived files, not remote attestation.

## Board integration

Use a fresh private run directory, a trusted BITCADENCE_URL and a limited jobs read/write token in ~/demo/.board-token (0600, no approval scope). Put the IDs of two distinct completed review jobs in files antigravity and second. Each output_payload.result must start with PASS. Configure OpenClaw for local Ollama. Create the sandbox as above and keep it running.

    python3 workshop.py prepare
    cat draft.txt
    python3 workshop.py request
    # Inspect and approve the exact draft on the board. Wait for completion.
    python3 execute.py

The self-approval test requires a dedicated limited credential. Do not use operator credentials. The private board cannot be reproduced from this repository alone. See run.json for which stage actually completed. The five network pairs can run independently while a new request waits.

## Original recording

dispatch_peer_review.py is the original Python dispatcher with corrected timeout handling. film-run.log captures the first run. The operator approved job 34452a8f. Review completion was observed at 42 seconds. The GET probe in that film was a connectivity test. The revised film uses a controlled POST test and distinguishes that original approval from job baca4206.
