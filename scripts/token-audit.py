#!/usr/bin/env python3
"""Token audit for OpenCode v2.

Reads `~/.local/share/opencode/v2/opencode.db` read-only and reports where tokens go:
per session, per project, and which tool output weighs most in the context.

    ./scripts/token-audit.py                      # top sessions, last 168 h
    ./scripts/token-audit.py --by-project
    ./scripts/token-audit.py --tools
    ./scripts/token-audit.py --hours 24 --top 10 --json

The number that matters is `total`: input + output + cache read + cache write for the session. A
tool's "weighted" cost is its output size multiplied by the later turns that re-send it, which is
why a small repeated output can cost more than one big call.
"""

import argparse
import json
import os
import sqlite3
import sys
import time

DEFAULT_DB = "~/.local/share/opencode/v2/opencode.db"
TOTAL = "s.tokens_input + s.tokens_output + s.tokens_cache_read + s.tokens_cache_write"


def connect(path):
    path = os.path.expanduser(path)
    if not os.path.exists(path):
        sys.exit(f"no database at {path}\nthis reads OpenCode v2; v1 keeps no per-session tokens")
    return sqlite3.connect(f"file:{path}?mode=ro", uri=True)


def megas(n):
    return f"{n / 1e6:.1f}M"


def project_name(row):
    return row or "?"


def top_sessions(c, hours, limit):
    since = int((time.time() - hours * 3600) * 1000)
    rows = c.execute(
        f"""select s.id, s.title, s.tokens_input, s.tokens_output, s.tokens_cache_read,
                   s.tokens_cache_write, p.name, p.worktree
            from session_v2 s left join project p on p.id = s.project_id
            where s.parent_id is null and s.time_created > ?
            order by {TOTAL} desc limit ?""",
        (since, limit),
    ).fetchall()
    out = []
    for sid, title, tin, tout, tcr, tcw, name, worktree in rows:
        out.append(
            {
                "id": sid,
                "title": title or "?",
                "project": name or (os.path.basename(worktree or "") or "?"),
                "input": tin or 0,
                "output": tout or 0,
                "cache_read": tcr or 0,
                "cache_write": tcw or 0,
                "total": (tin or 0) + (tout or 0) + (tcr or 0) + (tcw or 0),
            }
        )
    return out


def by_project(c, hours):
    since = int((time.time() - hours * 3600) * 1000)
    rows = c.execute(
        f"""select p.name, p.worktree, count(*), sum({TOTAL})
            from session_v2 s left join project p on p.id = s.project_id
            where s.parent_id is null and s.time_created > ?
            group by s.project_id order by 4 desc""",
        (since,),
    ).fetchall()
    out = []
    names = [name or (os.path.basename(worktree or "") or "?") for name, worktree, _, _ in rows]
    for (name, worktree, count, total), label in zip(rows, names):
        if names.count(label) > 1:
            base = os.path.basename(worktree or "") or "?"
            if base != label:
                label = f"{label} ({base})"
        out.append({"project": label, "sessions": count, "total": total or 0})
    return out


def tools(c, hours, limit):
    """Tool-output weight over the top sessions: size x later turns that re-send it."""
    agg = {}
    chars_by_tool = {}
    for s in top_sessions(c, hours, limit):
        sid = s["id"]
        ids = [r[0] for r in c.execute(
            "select distinct message_id from session_part where session_id = ? order by time_created",
            (sid,),
        )]
        index = {m: i for i, m in enumerate(ids)}
        turns = len(ids)
        for name, mid, data in c.execute(
            "select json_extract(data,'$.name'), message_id, data from session_part "
            "where session_id = ? and type = 'tool'",
            (sid,),
        ):
            try:
                part = json.loads(data)
            except ValueError:
                continue
            content = (part.get("state") or {}).get("content") or []
            size = sum(len(x.get("text", "")) for x in content if isinstance(x, dict))
            weight = size * (turns - index.get(mid, 0)) / 4
            name = name or "?"
            agg[name] = agg.get(name, 0) + weight
            chars_by_tool[name] = chars_by_tool.get(name, 0) + size
    total = sum(agg.values()) or 1
    return [
        {
            "tool": name,
            "weighted": round(weight),
            "chars": chars_by_tool[name],
            "share": round(100 * weight / total, 1),
        }
        for name, weight in sorted(agg.items(), key=lambda kv: -kv[1])
    ]


def print_sessions(rows):
    print(f"{'total':>8}  {'in':>7} {'out':>7} {'cacheR':>8}  project · session")
    for r in rows:
        print(
            f"{megas(r['total']):>8}  {megas(r['input']):>7} {megas(r['output']):>7} "
            f"{megas(r['cache_read']):>8}  {r['project']} · {r['title'][:56]}"
        )


def print_projects(rows):
    print(f"{'total':>8} {'sessions':>8}  project")
    for r in rows:
        print(f"{megas(r['total']):>8} {r['sessions']:>8}  {r['project']}")


def print_tools(rows):
    print(f"{'share':>6} {'weighted':>9} {'chars':>9}  tool")
    for r in rows:
        print(f"{r['share']:>5.1f}% {megas(r['weighted']):>9} {megas(r['chars']):>9}  {r['tool']}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--hours", type=float, default=168, help="window in hours (default 168 = 7 days)")
    ap.add_argument("--top", type=int, default=12, help="sessions to list (default 12)")
    ap.add_argument("--db", default=DEFAULT_DB, help=f"database path (default {DEFAULT_DB})")
    ap.add_argument("--by-project", action="store_true", help="totals per project")
    ap.add_argument("--tools", action="store_true", help="tool-output weight over the top sessions")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    args = ap.parse_args()

    c = connect(args.db)
    if args.by_project:
        rows = by_project(c, args.hours)
        if args.json:
            print(json.dumps(rows, indent=1))
        else:
            print_projects(rows)
        return 0
    if args.tools:
        rows = tools(c, args.hours, args.top)
        if args.json:
            print(json.dumps(rows, indent=1))
        else:
            print_tools(rows)
        return 0
    rows = top_sessions(c, args.hours, args.top)
    if args.json:
        print(json.dumps(rows, indent=1))
    else:
        print_sessions(rows)
    return 0


if __name__ == "__main__":
    sys.exit(main())
