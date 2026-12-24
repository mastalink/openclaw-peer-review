# How a real BitCadence review changed the verifier

The film covers a workshop archive. This follow-up is a separate engineering task on the same hardware. It fixes two real weaknesses in the original offline checkers. The old checks accepted changes to audit hashes and internally consistent substitutions of the test digests.

1. BitCadence sent the same [draft](proposal.py) to independent workers. The Jetson checked the jobs had completed, came from different workers and included the draft before using their [findings](peers.json).
2. OpenClaw read both reviews and chose HOLD. Automatic repair stopped. Codex proposed a separate patch that pinned the list. Studio 7 passed version two, while the Mac reviewer held it until the checker could run outside the downloaded folder. Both passed version three. Delivery stayed on hold.
3. The first build stopped on a line-ending mismatch. After normalizing the template to LF, the Builder sandbox inserted the pinned manifest fingerprint into a fixed template. The Reviewer sandbox independently hashed the resulting bytes. [Version two](build.json) matches [the intermediate file](v2.py). The [split review](v2-reviews.json) led to [version three](v3-build.json), which matches [the shipped verifier](../evidence_lock.py).
4. The same two workers received the revised Python source in new BitCadence jobs. [Read the follow-up](v3-reviews.json). This exercise left Delivery on hold. GitHub publication is a separate operator-authorized action.

[Compare the Overture captures](https://openclaw-peer-review.pages.dev/#peers). The monitor reads a limited snapshot and checks each effective OpenShell policy against its expected fingerprint. The two board reviewers are distinct from the read-only Reviewer sandbox.

## Verification

Run `python coordination/verify.py` from the root. It checks the exported board records, routing input, event order and candidate digest. It cannot attest to a private agent's identity or the hardware. Live operation requires the private board, OpenClaw and the release workspace described in [profiles](../profiles/). The archived controller is specific to this run and its job IDs. Its inputs are fixed review jobs and a locally authored template. Never run a model response as shell code.

## What is trusted

The list in evidence-lock.json was generated from the 28 published evidence blobs in commit 7d5c8f6398da39530dc00d7ff49830d320bf1471. The verifier pins the digest of that list in code. A trusted copy of the verifier is required. Invoke the independent checker on a static target with `python3 -I /trusted/evidence_lock.py /path/to/bundle`. Changing both code and evidence is outside this check. The baseline proves byte equality with that revision, not the authenticity of an upstream audit chain. Later test and coordination files are separate from those original 28.
