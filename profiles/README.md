# BitCadence workshop profiles

This is a scoped release adapter for an existing BitCadence board. The Jetson runs OpenClaw as the local planner. Python validates the role order and drives three separate NVIDIA OpenShell sandboxes. A desktop reader polls the Jetson and exposes only a small JSON snapshot to Overture. The profiles apply to this release workflow, not every existing BitCadence job.

| Role | Actual boundary | Check |
| --- | --- | --- |
| Foreman | OpenClaw on the trusted Jetson host | The plan has to specify Builder, Reviewer, Delivery in order. No shell commands are taken from the model. |
| Builder | Writes in /tmp, no network rules | Packs the article, film, captions, release note, nine earlier evidence files and SHA256SUMS. A write to /sandbox and an outbound POST must fail. |
| Reviewer | Reads a stream, no regular writable directory | Hashes the archive independently. Listing members must work and writing /tmp/edit must fail. |
| Delivery | Only wget to the bridge endpoint on TCP 38473 | A second port is denied. The private receiver independently checks approval, the exact bytes and single use. |

## Verify the saved run

Run `python3 verify.py` in this directory. Pass a downloaded workshop.tar as the first argument to verify all fourteen files. The saved records support consistency checks. They are not remote attestation. The package contains the prior 84-second release so it cannot include the later footage of itself being delivered.

## Reproduce with your own private board

Use a fresh trusted run directory, Python 3.10+, a connected OpenShell gateway, BusyBox, and OpenClaw configured for a local model. The host must have a private isolated staging interface in 172.16.0.0/12 that the sandbox gateway can reach. Set STAGING_IP to that host address. Never use a public listener. The two temporary ports must be unused. The receiver is a one-run test fixture without TLS, designed for an isolated development machine.

Set BITCADENCE_URL to a trusted gateway and configure the restricted token as described in the repository root. Set REVIEW_ID to the ID of a completed advisory BitCadence review with a result string. Place your approved article.md, demo.mp4 and captions.vtt in inputs/ and copy the repository's original evidence/ into inputs/evidence/. Use a fresh directory for every run. Never delete a ledger to retry a delivery.

    export PYTHONPATH=..
    for role in build review delivery; do
      sed "s/STAGING_IP/$STAGING_IP/g" "profiles/$role.yaml" > "$role.yaml"
      openshell policy lint "$role.yaml" || exit 1
      openshell sandbox create --name "bc-$role" --policy "$role.yaml" --detach --from docker.io/library/busybox:latest || exit 1
    done
    openclaw agent --local --session-id "$(cat /proc/sys/kernel/random/uuid)" --message-file prompt.txt --json > foreman.raw
    python3 pipeline.py
    cat ticket.json
    sha256sum workshop.tar

Review the actual file before approving through the board. Wait for the dependent job to complete. Run `python3 deliver.py` once. It checks the current policy fingerprints and tests denial with the receiver gate closed before enabling the approved transfer. It sends a one-byte mutation, the exact file and a replay to the private test receiver. Only the exact file can be staged once. Compare workshop.tar with staged.tar. Delete only sandboxes you created when finished.

The host trusts the board to enforce requires_approval and the operator to control the local run directory. OpenShell limits destinations. The receiver handles content and replay. No worker has a DEV publishing credential in the release payload.
