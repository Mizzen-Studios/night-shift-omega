"""Run a bounded investigation against an explicitly synthetic test suite."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import random
import re
import signal
import subprocess
import sys
import time
from datetime import datetime, timezone

from ledger import Ledger

ROOT = Path(__file__).resolve().parent
OMEGA = ROOT / ".local/node_modules/.bin/omega"
ROLES = ("reproduce", "minimize", "verify")


def now():
    return datetime.now(timezone.utc).isoformat()


def case(seed):
    rng = random.Random(seed)
    names = [f"test_{i:04x}" for i in rng.sample(range(65536), 8)]
    polluter, victim, cleaner, *rest = names
    # Randomize the irrelevant tests and offsets but preserve the observed
    # failure: no cleaner may appear between the polluter and victim.
    observed = [polluter, victim]
    observed.insert(rng.choice([0, 2]), cleaner)
    for test in rest:
        observed.insert(rng.randrange(len(observed) + 1), test)
    return dict(polluter=polluter, victim=victim, cleaner=cleaner), observed


def process(argv, timeout, cwd):
    # Own a process group so a timeout cannot leave children running.
    with subprocess.Popen(argv, cwd=cwd, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, text=True, start_new_session=True,
                          env={**os.environ, "OMEGA_AGENTS_TRACE": "off",
                               "OLLAMA_HOST": "http://127.0.0.1:11434",
                               "OMEGA_MODEL_FIRST_BYTE_TIMEOUT_MS": "300000"}) as proc:
        try:
            out, err = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            out, err = proc.communicate()
            return {"code": 124, "stdout": out, "stderr": err}
        return {"code": proc.returncode, "stdout": out, "stderr": err}


def probe(order, config):
    return {"order": order, **process(
        [sys.executable, str(ROOT / "fixture.py"), json.dumps({"order": order, **config})],
        15, ROOT)}


def failing(probe_result):
    return probe_result["code"] == 1 and "leaked shared state" in probe_result["stderr"]


def ask(role, observed, evidence, workspace):
    task = {
        "reproduce": "Replay the complete observed failure in exactly that order.",
        "minimize": "Return exactly two test indices: the writer followed by the failing reader. Exclude the cleaner and all other tests.",
        "verify": "Take the two indices from the minimized failing order and return them reversed as a passing negative control.",
    }[role]
    labels = " ".join(f"{i}={name}" for i, name in enumerate(observed, 1))
    prompt = (f"You are the {role} agent for synthetic Python tests. {task} "
              f"Tests in observed order: {labels}. Earlier evidence: {evidence}. "
              "Do not use tools. Reply only with indices (digits 1-8) separated by spaces, no names or prose.")
    raw = process([str(OMEGA), "agents", "run", prompt, "--model", "ollama:qwen3:4b-instruct",
                   "--workspace", str(workspace), "--no-memory", "--no-browser",
                   "--approval", "deny", "--max-model-calls", "1",
                   "--max-tool-calls", "1", "--timeout-ms", "420000", "--json"],
                  435, workspace)
    try:
        data = json.loads(raw["stdout"])
        answer = next(data[key] for key in ("answer", "output", "text", "response")
                      if isinstance(data.get(key), str))
        answer = answer.strip()
        if re.fullmatch(r"[1-8](?:\s+[1-8])*", answer):
            order = [observed[int(i) - 1] for i in answer.split()]
        else:
            order = []
    except (ValueError, StopIteration, AttributeError, TypeError):
        order = []
    if raw["code"] or len(order) != len(set(order)) or any(x not in observed for x in order):
        order = []
    return raw, order


def investigate(ledger, seed, workspace):
    config, observed = case(seed)
    evidence = {}
    for role in ROLES:
        key = f"case/{seed:04d}/{role}"
        record = ledger.get(key)
        if record is None:
            if role != "reproduce" and not evidence[ROLES[ROLES.index(role) - 1]]["confirmed"]:
                break
            started = now()
            hints = (f"Fixture source roles: writer=#{observed.index(config['polluter']) + 1}, "
                      f"reader=#{observed.index(config['victim']) + 1}, "
                      f"cleaner=#{observed.index(config['cleaner']) + 1}. "
                      "The reader failed on leaked state in reproduction."
                     if role == "minimize" else
                     [observed.index(x) + 1 for x in evidence["minimize"]["proposal"]]
                     if role == "verify" else [])
            print(f"{started} {key}: starting Omega ({role})", flush=True)
            agent, order = ask(role, observed, hints, workspace)
            probes = [probe(order, config)] if order else []
            confirmed = False
            if role == "reproduce":
                confirmed = order == observed and failing(probes[0])
            elif role == "minimize" and len(order) == 2:
                if [test for test in observed if test in order] == order:
                    probes += [probe([test], config) for test in order]
                    confirmed = failing(probes[0]) and all(p["code"] == 0 for p in probes[1:])
            elif role == "verify":
                minimal = evidence["minimize"]["proposal"]
                if order == minimal[::-1]:
                    probes += [probe(minimal, config) for _ in range(3)]
                    confirmed = probes[0]["code"] == 0 and all(failing(p) for p in probes[1:])
            record = dict(started=started, finished=now(), agent=agent,
                          proposal=order, probes=probes, confirmed=confirmed)
            ledger.put(key, record)
            print(f"{record['finished']} {key} agent_exit={agent['code']} confirmed={confirmed}", flush=True)
            # Kill only after a durable checkpoint; used for the pull-the-plug test.
            if os.environ.get("SHIFT_KILL_AFTER") == key:
                os.kill(os.getpid(), signal.SIGKILL)
        evidence[role] = record


def report(ledger, path):
    rows = ledger.items()
    lines = ["# Night Shift morning report", "", f"Generated {now()}", "",
             "Workload: synthetic Python test-order failures. No production code changed.", ""]
    results = [(key, value) for key, value in rows if key.startswith("case/")]
    lines += [f"Committed agent stages: {len(results)}",
              f"Independently verified cases: {sum(k.endswith('/verify') and v['confirmed'] for k,v in results)}"]
    unconfirmed = sum(not value["confirmed"] for _, value in results)
    lines.append(f"Unconfirmed stages (inspect stored output): {unconfirmed}")
    if results:
        lines += [f"First stage started: {min(v['started'] for _,v in results)}",
                  f"Last stage finished: {max(v['finished'] for _,v in results)}", ""]
    for key, value in results:
        status = "confirmed" if value["confirmed"] else "not confirmed"
        lines.append(f"- {key}: {status}; order: {', '.join(value['proposal']) or 'none'}")
    temp = path.with_suffix(".tmp")
    with temp.open("w") as out:
        out.write("\n".join(lines) + "\n")
        out.flush()
        os.fsync(out.fileno())
    temp.replace(path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--cases", type=int, default=1)
    parser.add_argument("--interval", type=int, default=0)
    args = parser.parse_args()
    if args.cases < 1 or args.interval < 0:
        parser.error("positive case count and non-negative interval required")
    directory = args.directory.resolve()
    directory.mkdir(parents=True, exist_ok=True)
    workspace = directory / "omega"
    workspace.mkdir(exist_ok=True)
    with (directory / "lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        ledger = Ledger(directory / "evidence.sqlite")
        schedule = ledger.get("schedule")
        implementation = hashlib.sha256(
            b"".join((ROOT / name).read_bytes() for name in ("shift.py", "fixture.py", "ledger.py"))
        ).hexdigest()
        params = {"cases": args.cases, "interval": args.interval,
                  "implementation": implementation}
        if schedule is None:
            schedule = {**params, "start": time.time(), "utc": now()}
            ledger.put("schedule", schedule)
        if any(schedule.get(k) != v for k, v in params.items()):
            parser.error("resume with the original source and schedule arguments")
        for seed in range(args.cases):
            time.sleep(max(0, schedule["start"] + seed * args.interval - time.time()))
            investigate(ledger, seed, workspace)
            report(ledger, directory / "morning.md")
        ledger.put("completed", ledger.get("completed") or {"utc": now()})
        print(f"{now()} schedule complete", flush=True)


if __name__ == "__main__":
    main()
