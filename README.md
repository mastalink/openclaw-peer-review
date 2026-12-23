# Peer review, then execute — OpenClaw on Jetson, governed by BitCadence

OpenClaw Challenge Round 2 entry (Workshop Wonders + North Pole Security opt-in).

An OpenClaw agent on a Jetson Orin Nano Super (local qwen2.5:3b on GPU via
Ollama) dispatches peer-review jobs to other agents on a BitCadence job board,
creates a dependent execute job that requires human approval, fails to
approve its own job (its token has no `jobs:approve` scope -> HTTP 403), and
the publish attempt inside an NVIDIA OpenShell sandbox is denied egress by
default policy even after human approval. Approval unlocks execution, not
publishing.

## Reproduce
1. Jetson Orin Nano Super, Ubuntu 24.04.5 (R39.2.2), kernel 6.8.12-tegra
   (Landlock), Docker, CUDA 13.2.
2. Install OpenShell v0.1.12 (arm64), OpenClaw 2026.12.17 (Node 24), Ollama
   with qwen2.5:3b.
3. Register a board agent with `jobs:read` + `jobs:write` scopes only
   (no `jobs:approve`). Save token to `~/demo/.board-token` (mode 600).
4. Set board URL in dispatch_peer_review.py, run it. Approve the execute
   job in the board console when it reaches `needs_approval`.
5. Sandbox check:
   `openshell sandbox create --no-keep --from docker.io/library/busybox:latest -- sh -c 'echo ok > /tmp/x && cat /tmp/x; wget -qO- https://example.com; echo exit=$?'`
   Local write succeeds; egress is denied.

See film-run.log for a real run: reviews completed in 42s, self-approve
403, human approval, sandbox deny.
