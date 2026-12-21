"""Run a real Omega baseline and kill/resume comparison; no stubs."""
import os
from pathlib import Path
import signal
import sqlite3
import subprocess
import sys
from tempfile import mkdtemp

from ledger import Ledger
from shift import ROOT


def run(directory, expected=0, **env):
    result = subprocess.run(
        [sys.executable, "-u", str(ROOT / "shift.py"), str(directory)],
        env={**os.environ, **env}, check=False)
    print(f"{directory.name}: exit={result.returncode}", flush=True)
    if result.returncode != expected:
        raise RuntimeError(f"Expected {expected}; got {result.returncode}")


def rows(directory):
    with sqlite3.connect(directory / "evidence.sqlite") as db:
        if db.execute("PRAGMA integrity_check").fetchone() != ("ok",):
            raise RuntimeError("Corrupt SQLite database")
        return dict(db.execute("SELECT key,value FROM evidence"))


def semantic(directory):
    return {key: (value["proposal"], value["confirmed"],
                  [p["code"] for p in value["probes"]])
            for key, value in Ledger(directory / "evidence.sqlite").items()
            if key.startswith("case/")}


def main():
    parent = ROOT / "runs"
    parent.mkdir(exist_ok=True)
    trial = Path(mkdtemp(prefix="recovery-", dir=parent))
    print(f"Evidence: {trial}", flush=True)
    baseline, restarted = trial / "baseline", trial / "restarted"
    run(baseline)
    run(restarted, -signal.SIGKILL, SHIFT_KILL_AFTER="case/0000/reproduce")
    before = rows(restarted)
    if set(before) != {"schedule", "case/0000/reproduce"}:
        raise RuntimeError(f"Unexpected checkpoint: {sorted(before)}")
    run(restarted)
    after = rows(restarted)
    if any(after.get(key) != value for key, value in before.items()):
        raise RuntimeError("Committed evidence changed")
    clean, recovered = semantic(baseline), semantic(restarted)
    if clean != recovered or len(recovered) != 3 or not all(v[1] for v in recovered.values()):
        raise RuntimeError(f"Unverified or different findings: {clean=} {recovered=}")
    run(restarted)
    if rows(restarted) != after:
        raise RuntimeError("Resume duplicated evidence")
    print("PASS: SIGKILL; SQLite integrity OK; committed rows unchanged; 3 unique matching agent stages.", flush=True)


if __name__ == "__main__":
    main()
