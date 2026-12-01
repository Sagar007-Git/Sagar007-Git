#!/usr/bin/env python3
"""
Writes the ~/projects block of README.md: private projects under display names,
with commits and pull requests from the last 30 days and the last push date.

Only display names, descriptions and numbers are ever written. The real repo
names live in the PRIVATE_PROJECTS secret, never in this public repo, and this
script prints nothing about them (Action logs on a public repo are public).

Env:
  ACTIVITY_TOKEN    read-only token for the private repos
  PRIVATE_PROJECTS  JSON list: [{"name": "...", "desc": "...", "repos": ["owner/repo", ...]}]

Run from the repo root:  python3 tools/private_activity.py
Standard library only.
"""

import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

START, END = "<!--PRIVATE:start-->", "<!--PRIVATE:end-->"
DAYS = 30
API = "https://api.github.com"


def get(url, token):
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "profile-private-activity",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def paged(url, token, stop=None):
    """Yield items page by page; stop(item) -> True ends early."""
    page = 1
    while True:
        sep = "&" if "?" in url else "?"
        items = get(f"{url}{sep}per_page=100&page={page}", token)
        if not items:
            return
        for it in items:
            if stop and stop(it):
                return
            yield it
        if len(items) < 100:
            return
        page += 1


def stats(repos, token, since):
    commits = prs = 0
    last = None
    since_iso = since.strftime("%Y-%m-%dT%H:%M:%SZ")
    for repo in repos:
        info = get(f"{API}/repos/{repo}", token)
        pushed = datetime.fromisoformat(info["pushed_at"].replace("Z", "+00:00"))
        last = max(last, pushed) if last else pushed
        try:
            commits += sum(1 for _ in paged(f"{API}/repos/{repo}/commits?since={since_iso}", token))
        except urllib.error.HTTPError as e:
            if e.code != 409:  # 409 = empty repository, counts as 0
                raise
        created = lambda p: datetime.fromisoformat(p["created_at"].replace("Z", "+00:00"))
        prs += sum(1 for _ in paged(
            f"{API}/repos/{repo}/pulls?state=all&sort=created&direction=desc", token,
            stop=lambda p: created(p) < since))
    return commits, prs, last


def block(projects, token):
    since = datetime.now(timezone.utc) - timedelta(days=DAYS)
    lines = ["<pre>"]
    for p in projects:
        c, n, last = stats(p["repos"], token, since)
        lines.append(f"drwx------  {p['name']:<30}{p['desc']}")
        plural = lambda k, w: f"{k} {w}" + ("" if k == 1 else "s")
        lines.append(f"{'':12}{plural(c, 'commit')} · {plural(n, 'PR')} · last push {last:%d %b %Y}")
    lines.append("")
    lines.append(f"<i># drwx------ = private. Activity: last {DAYS} days, updated weekly.</i>")
    lines.append("<i># Happy to walk you through any of it.</i>")
    lines.append("</pre>")
    return "\n".join(lines)


def main():
    token = os.environ.get("ACTIVITY_TOKEN")
    raw = os.environ.get("PRIVATE_PROJECTS")
    if not token or not raw:
        print("ACTIVITY_TOKEN or PRIVATE_PROJECTS not set; nothing changed.")
        return 0
    try:
        new = block(json.loads(raw), token)
    except Exception as e:  # never echo repo names or URLs
        print(f"Activity update failed ({type(e).__name__}); README left as is.")
        return 1
    readme = Path(__file__).resolve().parent.parent / "README.md"
    text = readme.read_text(encoding="utf-8")
    head, rest = text.split(START, 1)
    _, tail = rest.split(END, 1)
    readme.write_text(f"{head}{START}\n{new}\n{END}{tail}", encoding="utf-8")
    print("README updated.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
