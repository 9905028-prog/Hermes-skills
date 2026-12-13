#!/usr/bin/env python3
"""Resolve a cron job's model-info footer from agent.log (Failure Mode #32).

Usage:
  python3 cron_get_model_footer.py --job-id JOB_ID [--hours N]
  python3 cron_get_model_footer.py <session_id> [hours]

Resolves the run's session from the job id (Running job ... (ID: <JOB_ID>) ->
timestamp -> platform=cron turn_context / API call line -> session id), then
sums that session's in/out/total/latency. Prints:
  模型：{model} | 耗时：{Σlatency:.1f}s | Token：in={Σin} out={Σout} total={Σtotal}

Pitfalls encoded: Python glob does NOT expand `~` (use expanduser + join); the
API-call regex must tolerate the OPTIONAL cache= field after latency= (use
re.search, not re.match — timestamp precedes the API-call text on the line).
"""
import re
import glob
import os
import sys
from datetime import datetime, timedelta

LOG_DIR = os.path.expanduser("~/.hermes/logs")

LOG_PATTERN = re.compile(
    r"API call #(\d+): model=(\S+) provider=\S+ in=(\d+) out=(\d+) total=(\d+) latency=([\d.]+)s"
)


def find_session_by_job_id(job_id, hours=24):
    """Locate the session id for a job's most recent run."""
    cutoff = datetime.now() - timedelta(hours=hours)
    target_ts = None
    files = sorted(
        glob.glob(os.path.join(LOG_DIR, "agent.log*")),
        key=lambda f: os.path.getmtime(f) if os.path.exists(f) else 0,
        reverse=True,
    )
    for log_file in files:
        try:
            with open(log_file, "r", encoding="utf-8", errors="replace") as f:
                lines = f.readlines()
                for line in reversed(lines):
                    if job_id not in line:
                        continue
                    if "Running job" in line or f"ID: {job_id}" in line:
                        ts_match = re.match(r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3})", line)
                        if ts_match:
                            ts = datetime.strptime(ts_match.group(1), "%Y-%m-%d %H:%M:%S,%f")
                            if ts >= cutoff:
                                target_ts = ts
                                break
                if target_ts:
                    break
        except Exception:
            continue
    if not target_ts:
        return None
    window_start = target_ts - timedelta(seconds=30)
    window_end = target_ts + timedelta(minutes=30)
    for log_file in files:
        try:
            with open(log_file, "r", encoding="utf-8", errors="replace") as f:
                for line in f:
                    ts_match = re.match(r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3})", line)
                    if not ts_match:
                        continue
                    ts = datetime.strptime(ts_match.group(1), "%Y-%m-%d %H:%M:%S,%f")
                    if not (window_start <= ts <= window_end):
                        continue
                    if "agent.turn_context" in line and "platform=cron" in line:
                        m = re.search(r"session=(\S+)", line)
                        if m:
                            return m.group(1)
                    if "agent.conversation_loop" in line and "API call" in line:
                        m = re.search(r"\[(\S+)\]", line)
                        if m and m.group(1).startswith("local-"):
                            return m.group(1)
        except Exception:
            continue
    return None


def find_recent_cron_session(hours=1):
    """Fallback: newest cron session in the last N hours."""
    cutoff = datetime.now() - timedelta(hours=hours)
    files = sorted(
        glob.glob(os.path.join(LOG_DIR, "agent.log*")),
        key=lambda f: os.path.getmtime(f) if os.path.exists(f) else 0,
        reverse=True,
    )
    for log_file in files:
        try:
            with open(log_file, "r", encoding="utf-8", errors="replace") as f:
                lines = f.readlines()
                for line in reversed(lines):
                    if "platform=cron" in line or "scheduled cron job" in line:
                        m = re.search(r"\[(\S+)\] agent\.turn_context", line)
                        if m:
                            ts_match = re.match(r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3})", line)
                            if ts_match:
                                ts = datetime.strptime(ts_match.group(1), "%Y-%m-%d %H:%M:%S,%f")
                                if ts >= cutoff:
                                    return m.group(1)
        except Exception:
            continue
    return None


def parse_api_calls(session_id=None, hours=24):
    """Sum a session's API-call lines within the window."""
    calls = []
    cutoff = datetime.now() - timedelta(hours=hours)
    for pattern in (os.path.join(LOG_DIR, "agent.log"), os.path.join(LOG_DIR, "agent.log.*")):
        for log_file in glob.glob(pattern):
            try:
                with open(log_file, "r", encoding="utf-8", errors="replace") as f:
                    for line in f:
                        m = LOG_PATTERN.search(line)
                        if not m:
                            continue
                        ts_match = re.match(r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3})", line)
                        if not ts_match:
                            continue
                        ts = datetime.strptime(ts_match.group(1), "%Y-%m-%d %H:%M:%S,%f")
                        if ts < cutoff:
                            continue
                        sid_match = re.search(r"\[(\S+)\]", line)
                        sid = sid_match.group(1) if sid_match else None
                        if session_id and sid != session_id:
                            continue
                        calls.append({
                            "model": m.group(2),
                            "in": int(m.group(3)),
                            "out": int(m.group(4)),
                            "total": int(m.group(5)),
                            "latency": float(m.group(6)),
                        })
            except Exception as e:
                print(f"Warning: failed to read {log_file}: {e}", file=sys.stderr)
    return calls


def format_footer(calls):
    if not calls:
        return "模型：N/A | 耗时：N/A | Token：in=N/A out=N/A total=N/A"
    model = calls[-1]["model"]
    total_latency = sum(c["latency"] for c in calls)
    total_in = sum(c["in"] for c in calls)
    total_out = sum(c["out"] for c in calls)
    total_total = sum(c["total"] for c in calls)
    return f"模型：{model} | 耗时：{total_latency:.1f}s | Token：in={total_in} out={total_out} total={total_total}"


def main():
    args = sys.argv[1:]
    job_id = None
    hours = 24
    i = 0
    while i < len(args):
        if args[i] == "--job-id" and i + 1 < len(args):
            job_id = args[i + 1]
            i += 2
        elif args[i] == "--hours" and i + 1 < len(args):
            hours = int(args[i + 1])
            i += 2
        elif args[i].startswith("--job-id="):
            job_id = args[i].split("=", 1)[1]
            i += 1
        elif args[i].startswith("--hours="):
            hours = int(args[i].split("=", 1)[1])
            i += 1
        else:
            if not job_id:
                job_id = args[i]
            i += 1
    session_id = None
    if job_id:
        session_id = find_session_by_job_id(job_id, hours=hours)
        if not session_id and job_id.startswith("local-"):
            session_id = job_id
    if not session_id:
        session_id = os.environ.get("HERMES_SESSION_ID", "")
    if not session_id:
        session_id = find_recent_cron_session(hours=min(hours, 1))
    calls = parse_api_calls(session_id=session_id, hours=hours)
    print(format_footer(calls))


if __name__ == "__main__":
    main()
