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

## Event gate

Import the authorized public repository into the organizer-approved SonarQube
Cloud project and run analysis on the exact main commit with the event gate
unchanged. Pass the assigned project and organization identifiers to the scanner
and inject SONAR_TOKEN from the CI secret store; do not commit it. Keep the
actual analysis URL and conclusion with the evidence. The scanner configuration
here is not a gate result.

[Rules](https://www.wemakedevs.org/hackathons/nightshift/rules) ·
[Resources](https://www.wemakedevs.org/hackathons/nightshift/resources)
