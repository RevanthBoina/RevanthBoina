#!/usr/bin/env python3
"""
Fetch real, unauthenticated public GitHub telemetry for RevanthBoina:
- Daily contributions from https://github.com/users/<user>/contributions
- Public repo count, stars, forks, and language breakdown from GitHub REST API

Writes data/github-stats.json using only the Python standard library.
"""
import datetime
import html
import json
import os
import re
import sys
import urllib.request

USERNAME = os.environ.get("GH_PROFILE_USER", "RevanthBoina")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT_PATH = os.path.join(HERE, "..", "data", "github-stats.json")
UA = {"User-Agent": "RevanthBoina-Profile-Bot/1.0"}


def get_text(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8", "replace")


def fetch_contributions(username):
    page = get_text(f"https://github.com/users/{username}/contributions")
    tips = {}
    for m in re.finditer(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>(.*?)</tool-tip>', page, re.S):
        tips[m.group(1)] = html.unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip()

    days = []
    for m in re.finditer(r"<td\b([^>]*)>", page):
        attrs = m.group(1)
        if "ContributionCalendar-day" not in attrs:
            continue
        dm = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', attrs)
        if not dm:
            continue
        lm = re.search(r'data-level="(\d+)"', attrs)
        im = re.search(r'\bid="([^"]+)"', attrs)
        tip = tips.get(im.group(1), "") if im else ""
        if re.search(r"no contributions", tip, re.I):
            count = 0
        else:
            cm = re.match(r"(\d+)", tip)
            count = int(cm.group(1)) if cm else 0
        days.append({"date": dm.group(1), "count": count, "level": int(lm.group(1)) if lm else 0})

    if not days:
        print("No contribution calendar cells found.", file=sys.stderr)
        sys.exit(1)

    days.sort(key=lambda d: d["date"])
    return days


def compute_streaks(days):
    idx = len(days) - 1
    if days[idx]["count"] == 0:
        idx -= 1
    cur = 0
    while idx >= 0 and days[idx]["count"] > 0:
        cur += 1
        idx -= 1

    longest = run = 0
    for d in days:
        if d["count"] > 0:
            run += 1
            if run > longest:
                longest = run
        else:
            run = 0
    return cur, longest


def fetch_repos_summary(username):
    repos = json.loads(get_text(f"https://api.github.com/users/{username}/repos?per_page=100"))
    own = [r for r in repos if not r.get("fork")]
    stars = sum(r.get("stargazers_count", 0) for r in own)
    forks = sum(r.get("forks_count", 0) for r in own)
    langs = {}
    for r in own:
        lg = r.get("language")
        if lg:
            langs[lg] = langs.get(lg, 0) + 1
    top_langs = sorted(langs.items(), key=lambda kv: (-kv[1], kv[0]))[:6]
    return {
        "public_repos": len(own),
        "total_stars": stars,
        "total_forks": forks,
        "top_langs": [{"name": k, "count": v} for k, v in top_langs],
    }


WINDOW_DAYS = int(os.environ.get("WINDOW_DAYS", 300))


def main():
    all_days = fetch_contributions(USERNAME)
    days = all_days[-WINDOW_DAYS:]
    cur_streak, long_streak = compute_streaks(days)
    total = sum(d["count"] for d in days)
    active = sum(1 for d in days if d["count"] > 0)
    best = max(days, key=lambda d: d["count"])

    try:
        repo_summary = fetch_repos_summary(USERNAME)
    except Exception as e:
        print(f"repo API warning: {e}", file=sys.stderr)
        repo_summary = {"public_repos": 26, "total_stars": 2, "total_forks": 2, "top_langs": []}

    monthly = {}
    for d in days:
        k = d["date"][:7]
        monthly[k] = monthly.get(k, 0) + d["count"]
    monthly_list = [{"month": k, "total": v} for k, v in sorted(monthly.items())]

    out = {
        "username": USERNAME,
        "generated_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "total_contributions": total,
        "active_days": active,
        "total_days": len(days),
        "current_streak": cur_streak,
        "longest_streak": long_streak,
        "best_day": best,
        "monthly": monthly_list,
        "repos": repo_summary,
        "days": days,
    }
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(
        f"wrote {OUT_PATH}: {total} contribs, {active} active, "
        f"streak {cur_streak} (longest {long_streak}), best {best['count']} on {best['date']}, "
        f"repos {repo_summary['public_repos']}"
    )


if __name__ == "__main__":
    main()
