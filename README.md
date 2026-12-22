# Night Shift

Investigate test-order failures overnight without changing application code.
Three Omega agents propose a reproduction, a minimal failing subsequence, and
a negative control. Fresh Python processes run the orders; a model answer alone
cannot mark a failure verified. The included synthetic fixture simulates
shared-state contamination; it does not exercise a production test suite.

## Run locally

Requires Linux, Python 3.12, Node.js, and Ollama on loopback. From this directory:

```sh
npm install --prefix .local @future-agi/omega@1.8.3
ollama pull qwen3:4b-instruct
python3 -u shift.py runs/smoke
python3 -u recovery.py
python3 -u shift.py runs/overnight --cases 26 --interval 900
```

The scheduled mode dispatches 26 seeded cases 15 minutes apart (6 hours 15
minutes from first to last due time). It investigates continuously on that
cadence, not by sleeping six hours after the last case. Resume with the same
directory and arguments. The stored schedule catches up elapsed slots; it
does not claim missed slots ran while the process was down.

## Read the evidence

Each run directory contains the SQLite evidence ledger, agent sessions, and
`morning.md`. Stage records hold the model output, actual test transcripts,
timestamps and outcomes. SQLite WAL and full synchronization protect committed
records. A file lock rejects concurrent runners. An interrupted *uncommitted*
stage may execute again; committed stages never replay. Fixture runs do not
have external effects. A missing or invalid agent answer is not counted as a
confirmed test result.

The recovery check captures an uninterrupted run, sends a real SIGKILL after a
committed reproduction, restarts on the same ledger, checks integrity and raw
committed evidence, then checks matching verified results and an idempotent
second restart.

## Evidence and tooling

[Morning report and runnable witness](runs/morning.md) · [Omega run log](runs/omega-20261222.txt) · [SonarQube Cloud analysis](https://sonarcloud.io/dashboard?id=Mizzen-Studios_night-shift-omega)

Tirion drafted the SQLite ledger from a persistence contract. The implementation was reviewed and hardened locally. Omega ran with local Qwen3 via Ollama. OpenAI Codex and OpenClaw assisted with engineering, orchestration, review, demo preparation and submission. The demo uses synthetic narration. SonarQube Cloud analyzes the public main branch independently, not inside the agents.

This is a controlled investigation, not autonomous repair. The minimizer receives hints. Of 26 cases, 14 had verified controls. The remaining 12 are unresolved, not successes. Confirmed stages span 6h17m13s on a 15-minute schedule, not continuous computation.
