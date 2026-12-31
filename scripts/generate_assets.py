#!/usr/bin/env python3
"""
Generate animated burgundy-themed SVG assets for NataaNK's GitHub profile README.

Privacy invariant:
  NEVER read, log, cache, or render repository names, commit messages, or org names.
  Only aggregate counts, dates, and language byte totals are used.
"""

from __future__ import annotations

import datetime as dt
import html
import json
import math
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

USERNAME = os.environ.get("GITHUB_USERNAME", "NataaNK")
GITHUB_TOKEN = os.environ.get("STATS_TOKEN") or os.environ.get("GITHUB_TOKEN") or ""
MADRID_TZ = ZoneInfo("Europe/Madrid")
ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
CACHE_PATH = ASSETS_DIR / ".metrics_cache.json"

# ---------------------------------------------------------------------------
# Palettes: Velvet Burgundy (Dark) & Rose Bordeaux (Light)
# ---------------------------------------------------------------------------
THEMES = {
    "dark": {
        "bg": "#12080D",
        "bg2": "#1C0D15",
        "card": "#190C13",
        "card_inner": "#23101A",
        "border": "#4D1D31",
        "border_glow": "#8F2447",
        "accent": "#C42E58",
        "accent_deep": "#7A1634",
        "accent_bright": "#F27999",
        "accent_soft": "#3A1424",
        "champagne": "#F3C69F",
        "text": "#FAF0F3",
        "muted": "#C29EAA",
        "dim": "#8A6574",
        "grid": "#331623",
        "wall": "#220F18",
        "wall_trim": "#351725",
        "floor": "#2E171E",
        "floor_plank": "#3D1F28",
        "wood": "#5C2C35",
        "wood_dark": "#3E1B23",
        "wood_light": "#7D3E4A",
        "monitor_bezel": "#2B1822",
        "monitor_screen": "#12070C",
        "cat_body": "#E6A57E",
        "cat_stripe": "#B56A45",
        "cat_cushion": "#7A1634",
        "lamp_shade": "#B8294E",
        "lamp_glow": "#F3C69F",
        "plant_pot": "#9E2A4A",
        "plant_leaf": "#5FA87A",
        "plant_leaf_dark": "#3D7A56",
        "mug": "#F3E3E8",
        "coffee": "#4A1E1B",
    },
    "light": {
        "bg": "#FDF7F9",
        "bg2": "#F6E9EE",
        "card": "#FFFFFF",
        "card_inner": "#FAF1F4",
        "border": "#E5C8D2",
        "border_glow": "#B83256",
        "accent": "#8C1D3D",
        "accent_deep": "#5E1027",
        "accent_bright": "#C42E58",
        "accent_soft": "#F4DEE6",
        "champagne": "#B87338",
        "text": "#261019",
        "muted": "#6E4958",
        "dim": "#9B7685",
        "grid": "#EEDAE1",
        "wall": "#F5E4EA",
        "wall_trim": "#E2C1CD",
        "floor": "#DFC4B8",
        "floor_plank": "#CFAEA0",
        "wood": "#8C4A52",
        "wood_dark": "#632E36",
        "wood_light": "#AD636C",
        "monitor_bezel": "#3B212C",
        "monitor_screen": "#1A0B12",
        "cat_body": "#DE956A",
        "cat_stripe": "#A35834",
        "cat_cushion": "#8C1D3D",
        "lamp_shade": "#8C1D3D",
        "lamp_glow": "#F5C28B",
        "plant_pot": "#8C1D3D",
        "plant_leaf": "#4C9468",
        "plant_leaf_dark": "#2F6B47",
        "mug": "#FFFFFF",
        "coffee": "#4A1E1B",
    },
}

# Language colors harmonized with the burgundy aesthetic
LANG_COLORS = {
    "Python": "#C42E58",
    "HCL": "#8E44AD",
    "Jupyter Notebook": "#E07A5F",
    "TypeScript": "#D96B8A",
    "Shell": "#6BBF8E",
    "Go": "#5DA9C4",
    "C": "#B5838D",
    "C++": "#9D4E6D",
    "Java": "#D49B54",
    "JavaScript": "#E9B872",
    "HTML": "#D15B6E",
    "CSS": "#A2678A",
    "MATLAB": "#C86D51",
    "Cython": "#A83B5E",
    "Go Template": "#769FB6",
}


# ---------------------------------------------------------------------------
# HTTP helpers
# ---------------------------------------------------------------------------
def http_json(url: str, payload: dict | None = None, headers: dict | None = None) -> dict:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=headers or {})
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def graphql(query: str) -> dict:
    if not GITHUB_TOKEN:
        raise RuntimeError("Missing GITHUB_TOKEN / STATS_TOKEN")
    res = http_json(
        "https://api.github.com/graphql",
        payload={"query": query},
        headers={
            "Authorization": f"bearer {GITHUB_TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "NataaNK-profile-assets",
        },
    )
    if "errors" in res and not res.get("data"):
        raise RuntimeError(f"GraphQL error: {res['errors']}")
    return res["data"]


# ---------------------------------------------------------------------------
# Weather (Madrid, real-time via Open-Meteo, no API key needed)
# ---------------------------------------------------------------------------
def fetch_madrid_weather() -> dict:
    now = dt.datetime.now(MADRID_TZ)
    fallback = {
        "temp": 11,
        "code": 1,
        "label": "Clear",
        "kind": "clear",
        "is_day": 7 <= now.hour < 20,
        "hour": now.hour,
        "time_str": now.strftime("%H:%M CET"),
        "date_str": now.strftime("%Y-%m-%d"),
    }
    url = (
        "https://api.open-meteo.com/v1/forecast"
        "?latitude=40.4168&longitude=-3.7038"
        "&current=temperature_2m,weather_code,is_day"
        "&timezone=Europe%2FMadrid"
    )
    try:
        data = http_json(url, headers={"User-Agent": "NataaNK-profile-assets"})
        cur = data.get("current", {})
        code = int(cur.get("weather_code", 1))
        temp = round(float(cur.get("temperature_2m", 11)))
        is_day = bool(cur.get("is_day", 1 if 7 <= now.hour < 20 else 0))
        label, kind = classify_wmo(code)
        return {
            "temp": temp,
            "code": code,
            "label": label,
            "kind": kind,
            "is_day": is_day,
            "hour": now.hour,
            "time_str": now.strftime("%H:%M %Z"),
            "date_str": now.strftime("%Y-%m-%d"),
        }
    except Exception as exc:
        print(f"[warn] weather fetch failed: {exc}", file=sys.stderr)
        return fallback


def classify_wmo(code: int) -> tuple[str, str]:
    if code == 0:
        return "Clear", "clear"
    if code in (1, 2):
        return "Partly Cloudy", "partly"
    if code in (3, 45, 48):
        return "Cloudy", "cloudy"
    if code in (51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82):
        return "Rain", "rain"
    if code in (71, 73, 75, 77, 85, 86):
        return "Snow", "snow"
    if code in (95, 96, 99):
        return "Storm", "storm"
    return "Clear", "clear"


# ---------------------------------------------------------------------------
# GitHub Metrics (Privacy-safe: zero repo names stored or rendered)
# ---------------------------------------------------------------------------
def load_cache() -> dict:
    if CACHE_PATH.exists():
        try:
            return json.loads(CACHE_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}


def save_cache(metrics: dict) -> None:
    safe = {
        "merged_prs": metrics["merged_prs"],
        "reviewed_prs": metrics["reviewed_prs"],
        "languages": metrics["languages"],
        "stars": metrics["stars"],
        "non_fork_repos": metrics["non_fork_repos"],
    }
    CACHE_PATH.write_text(json.dumps(safe, indent=2), encoding="utf-8")


def fetch_github_metrics() -> dict:
    now_utc = dt.datetime.now(dt.timezone.utc)
    cur_year = now_utc.year
    years = list(range(2021, cur_year + 1))

    year_blocks = []
    for y in years:
        start = f"{y}-01-01T00:00:00Z"
        end = f"{y}-12-31T23:59:59Z"
        year_blocks.append(
            f"""
            y{y}: contributionsCollection(from: "{start}", to: "{end}") {{
              totalCommitContributions
              totalPullRequestContributions
              totalPullRequestReviewContributions
              totalIssueContributions
              restrictedContributionsCount
              contributionCalendar {{
                totalContributions
                weeks {{
                  contributionDays {{ date contributionCount }}
                }}
              }}
            }}
            """
        )

    query = f"""
    query {{
      prs: search(query: "author:{USERNAME} is:pr is:merged", type: ISSUE, first: 100) {{
        issueCount
        nodes {{
          ... on PullRequest {{
            repository {{
              id
              isFork
              languages(first: 10, orderBy: {{field: SIZE, direction: DESC}}) {{
                edges {{ size node {{ name }} }}
              }}
            }}
          }}
        }}
      }}
      reviews: search(query: "reviewed-by:{USERNAME} -author:{USERNAME} is:pr", type: ISSUE, first: 1) {{
        issueCount
      }}
      user(login: "{USERNAME}") {{
        createdAt
        followers {{ totalCount }}
        repositories(first: 100, ownerAffiliations: [OWNER, ORGANIZATION_MEMBER, COLLABORATOR], isFork: false) {{
          totalCount
          nodes {{
            id
            stargazerCount
            languages(first: 10, orderBy: {{field: SIZE, direction: DESC}}) {{
              edges {{ size node {{ name }} }}
            }}
          }}
        }}
        {"".join(year_blocks)}
      }}
    }}
    """
    data = graphql(query)
    user = data["user"]
    cache = load_cache()

    # Aggregate daily contributions across all years
    day_map: dict[str, int] = {}
    total_all_time = 0
    year_totals: dict[int, int] = {}
    restricted_cur = 0
    for y in years:
        col = user[f"y{y}"]
        ytot = col["contributionCalendar"]["totalContributions"]
        year_totals[y] = ytot
        total_all_time += ytot
        if y == cur_year:
            restricted_cur = col["restrictedContributionsCount"]
        for w in col["contributionCalendar"]["weeks"]:
            for d in w["contributionDays"]:
                day_map[d["date"]] = d["contributionCount"]

    today_str = dt.datetime.now(MADRID_TZ).strftime("%Y-%m-%d")
    sorted_days = sorted((k, v) for k, v in day_map.items() if k <= today_str)

    # Longest streak & current streak
    longest_streak = 0
    longest_start = ""
    longest_end = ""
    run = 0
    run_start = ""
    for date_s, count in sorted_days:
        if count > 0:
            if run == 0:
                run_start = date_s
            run += 1
            if run > longest_streak:
                longest_streak = run
                longest_start = run_start
                longest_end = date_s
        else:
            run = 0

    # Current streak (allowing today to still be 0 if yesterday had activity)
    cur_streak = 0
    idx = len(sorted_days) - 1
    if idx >= 0 and sorted_days[idx][1] == 0:
        idx -= 1
    while idx >= 0 and sorted_days[idx][1] > 0:
        cur_streak += 1
        idx -= 1

    # Current year stats
    cur_year_days = [(k, v) for k, v in sorted_days if k.startswith(f"{cur_year}-")]
    active_days_cur = sum(1 for _, v in cur_year_days if v > 0)
    max_day_cur = max((v for _, v in cur_year_days), default=0)

    # Last 30 days & last 16 weeks (weekly sums) for sparkline and activity wave
    last_30 = sorted_days[-30:] if len(sorted_days) >= 30 else sorted_days
    last_112 = sorted_days[-112:] if len(sorted_days) >= 112 else sorted_days
    weekly_sums: list[tuple[str, int]] = []
    for i in range(0, len(last_112), 7):
        chunk = last_112[i : i + 7]
        if chunk:
            weekly_sums.append((chunk[0][0], sum(v for _, v in chunk)))

    # Stars & non-fork repos
    repos_nodes = user["repositories"]["nodes"]
    stars = sum(r["stargazerCount"] for r in repos_nodes)
    non_fork_repos = user["repositories"]["totalCount"]

    # PRs & Reviews (preserve higher private-aware cached value if running with limited token)
    merged_prs = data["prs"]["issueCount"]
    reviewed_prs = data["reviews"]["issueCount"]
    has_private_pr_access = merged_prs >= 50
    if not has_private_pr_access and cache.get("merged_prs", 0) > merged_prs:
        merged_prs = cache["merged_prs"]
    if not has_private_pr_access and cache.get("reviewed_prs", 0) > reviewed_prs:
        reviewed_prs = cache["reviewed_prs"]

    # Languages: combine authored PR repos (weighted x1.5 for production relevance) + own non-fork repos
    seen_ids: set[str] = set()
    lang_bytes: dict[str, float] = {}

    for node in data["prs"]["nodes"]:
        repo = node.get("repository") if node else None
        if not repo or repo["isFork"] or repo["id"] in seen_ids:
            continue
        seen_ids.add(repo["id"])
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            lang_bytes[name] = lang_bytes.get(name, 0.0) + edge["size"] * 1.5

    for repo in repos_nodes:
        if repo["id"] in seen_ids:
            continue
        seen_ids.add(repo["id"])
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            lang_bytes[name] = lang_bytes.get(name, 0.0) + edge["size"]

    total_bytes = sum(lang_bytes.values()) or 1.0
    languages = [
        {"name": k, "pct": round(v * 100.0 / total_bytes, 1)}
        for k, v in sorted(lang_bytes.items(), key=lambda x: -x[1])
        if k not in ("Makefile",)
    ][:6]

    if not has_private_pr_access and cache.get("languages"):
        languages = cache["languages"]

    # Compute rank
    score = total_all_time * 0.45 + merged_prs * 3.0 + reviewed_prs * 2.5 + stars * 4.0
    if score >= 1100:
        rank, rank_pct = "S", 92
    elif score >= 800:
        rank, rank_pct = "A+", 86
    elif score >= 500:
        rank, rank_pct = "A", 78
    else:
        rank, rank_pct = "B+", 68

    first_active_date = next((d for d, c in sorted_days if c > 0), "2021-11-28")

    metrics = {
        "cur_year": cur_year,
        "total_all_time": total_all_time,
        "year_total": year_totals.get(cur_year, 0),
        "restricted_cur": restricted_cur,
        "merged_prs": merged_prs,
        "reviewed_prs": reviewed_prs,
        "stars": max(stars, cache.get("stars", 0)),
        "non_fork_repos": max(non_fork_repos, cache.get("non_fork_repos", 0)),
        "followers": user["followers"]["totalCount"],
        "active_days_cur": active_days_cur,
        "max_day_cur": max_day_cur,
        "cur_streak": cur_streak,
        "longest_streak": longest_streak,
        "longest_start": longest_start,
        "longest_end": longest_end,
        "first_active_date": first_active_date,
        "today_str": today_str,
        "last_30": last_30,
        "weekly_sums": weekly_sums,
        "languages": languages,
        "rank": rank,
        "rank_pct": rank_pct,
    }
    if has_private_pr_access or not CACHE_PATH.exists():
        save_cache(metrics)
    return metrics


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def fmt_num(n: int) -> str:
    return f"{n:,}"


def fmt_short_date(iso: str) -> str:
    if not iso:
        return "—"
    try:
        d = dt.date.fromisoformat(iso)
        return d.strftime("%b %d, %Y")
    except Exception:
        return iso


def esc(s: str) -> str:
    return html.escape(str(s), quote=True)


# ---------------------------------------------------------------------------
# 1. TINY ROOM PIXEL-ART SVG (840 x 320)
# ---------------------------------------------------------------------------
def render_tiny_room(metrics: dict, weather: dict, mode: str) -> str:
    t = THEMES[mode]
    is_day = weather["is_day"]
    wkind = weather["kind"]

    # Window sky palette based on real Madrid time + weather
    if is_day:
        if wkind in ("rain", "storm", "cloudy"):
            sky_top, sky_bot = "#4A3A47", "#7D6270"
        elif 18 <= weather["hour"] <= 20 or 6 <= weather["hour"] <= 8:
            sky_top, sky_bot = "#6A2342", "#E88D72"
        else:
            sky_top, sky_bot = "#4E7EA8", "#9EC5E0"
    else:
        sky_top, sky_bot = "#14091A", "#36162E"

    # Weather particles inside window (x: 44..228, y: 42..168)
    weather_fx = []
    if not is_day:
        stars = [(64, 58), (92, 70), (132, 54), (178, 64), (206, 56), (154, 78), (80, 92)]
        for i, (sx, sy) in enumerate(stars):
            dur = 2.2 + (i % 3) * 0.9
            weather_fx.append(
                f'<rect x="{sx}" y="{sy}" width="3" height="3" fill="#F9E5D2" class="twinkle" '
                f'style="animation-duration:{dur:.1f}s;animation-delay:{i*0.35:.2f}s"/>'
            )
        # Pixel crescent moon
        weather_fx.append(
            '<rect x="190" y="54" width="16" height="16" fill="#F7DFB9"/>'
            '<rect x="196" y="52" width="12" height="12" fill="' + sky_top + '"/>'
        )
    else:
        # Pixel sun
        if wkind in ("clear", "partly"):
            weather_fx.append(
                '<rect x="184" y="54" width="22" height="22" fill="#F9D287"/>'
                '<rect x="188" y="50" width="14" height="30" fill="#F9D287"/>'
                '<rect x="180" y="58" width="30" height="14" fill="#F9D287"/>'
                '<rect x="188" y="58" width="14" height="14" fill="#FFF1C9"/>'
            )

    if wkind in ("partly", "cloudy", "rain", "storm", "snow"):
        cloud_col = "#E8DCE2" if is_day and wkind == "partly" else "#9E8492"
        weather_fx.append(
            f'<g class="cloud-drift">'
            f'<rect x="62" y="76" width="44" height="12" fill="{cloud_col}"/>'
            f'<rect x="70" y="68" width="28" height="10" fill="{cloud_col}"/>'
            f'<rect x="138" y="88" width="52" height="12" fill="{cloud_col}" opacity="0.85"/>'
            f'<rect x="148" y="80" width="30" height="10" fill="{cloud_col}" opacity="0.85"/>'
            f"</g>"
        )

    if wkind in ("rain", "storm"):
        for i in range(10):
            rx = 56 + i * 17
            ry = 92 + (i % 3) * 14
            weather_fx.append(
                f'<rect x="{rx}" y="{ry}" width="2" height="10" fill="#D4B5C8" opacity="0.85" '
                f'class="rain-drop" style="animation-delay:{i*0.18:.2f}s"/>'
            )
    elif wkind == "snow":
        for i in range(9):
            rx = 58 + i * 18
            ry = 86 + (i % 3) * 16
            weather_fx.append(
                f'<rect x="{rx}" y="{ry}" width="4" height="4" fill="#FFFFFF" opacity="0.9" '
                f'class="snow-drop" style="animation-delay:{i*0.25:.2f}s"/>'
            )

    # Madrid skyline silhouette at bottom of window
    skyline = (
        '<rect x="44" y="138" width="24" height="30" fill="#2A111D"/>'
        '<rect x="68" y="126" width="18" height="42" fill="#210D16"/>'
        '<rect x="86" y="142" width="26" height="26" fill="#2A111D"/>'
        '<rect x="112" y="120" width="20" height="48" fill="#1D0B14"/>'
        '<rect x="132" y="134" width="24" height="34" fill="#2A111D"/>'
        '<rect x="156" y="124" width="22" height="44" fill="#210D16"/>'
        '<rect x="178" y="136" width="22" height="32" fill="#2A111D"/>'
        '<rect x="200" y="128" width="28" height="40" fill="#1D0B14"/>'
        # tiny warm apartment windows
        '<rect x="74" y="134" width="4" height="4" fill="#F3C69F" opacity="0.8"/>'
        '<rect x="118" y="128" width="4" height="4" fill="#F3C69F" opacity="0.9"/>'
        '<rect x="118" y="138" width="4" height="4" fill="#F27999" opacity="0.7"/>'
        '<rect x="162" y="132" width="4" height="4" fill="#F3C69F" opacity="0.8"/>'
        '<rect x="208" y="138" width="4" height="4" fill="#F3C69F" opacity="0.8"/>'
    )

    # Bookshelf books dynamically colored by top languages
    top_langs = metrics["languages"][:6]
    books_svg = []
    bx = 612
    book_heights = [38, 34, 40, 32, 36, 30]
    for i, lang in enumerate(top_langs):
        col = LANG_COLORS.get(lang["name"], t["accent"])
        bh = book_heights[i % len(book_heights)]
        by = 114 - bh
        bw = 22
        short = lang["name"][:2].upper()
        if lang["name"] == "Jupyter Notebook":
            short = "JN"
        elif lang["name"] == "TypeScript":
            short = "TS"
        elif lang["name"] == "Python":
            short = "PY"
        elif lang["name"] == "Shell":
            short = "SH"
        elif lang["name"] == "HCL":
            short = "TF"
        books_svg.append(
            f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="{col}"/>'
            f'<rect x="{bx}" y="{by}" width="4" height="{bh}" fill="#FFFFFF" opacity="0.18"/>'
            f'<rect x="{bx+2}" y="{by+5}" width="{bw-4}" height="2" fill="#FAF0F3" opacity="0.55"/>'
            f'<text x="{bx + bw/2}" y="{by + bh - 6}" text-anchor="middle" font-size="8" '
            f'font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-weight="700" fill="#FAF0F3">{esc(short)}</text>'
        )
        bx += bw + 3

    # Monitor scrolling lines (100% privacy-safe: NO internal repo names)
    mon_lines = [
        f"$ ai-studio --status",
        f"> contribs {metrics['cur_year']}: {fmt_num(metrics['year_total'])}",
        f"> prs merged: {fmt_num(metrics['merged_prs'])} ✓",
        f"> code reviews: {fmt_num(metrics['reviewed_prs'])}",
        f"> stack: ADK · LangGraph",
        f"> infra: GKE · ArgoCD · TF",
        f"> paper: CoverSR (SSRN)",
        f"> madrid: {weather['temp']}°C {weather['label']}",
    ]
    # Duplicate lines for seamless vertical scroll
    scroll_items = []
    line_h = 13
    all_lines = mon_lines + mon_lines
    for idx, line in enumerate(all_lines):
        col = t["champagne"] if line.startswith("$") else (t["accent_bright"] if "✓" in line else "#F4DCE3")
        scroll_items.append(
            f'<text x="358" y="{120 + idx * line_h}" font-size="9.5" '
            f'font-family="ui-monospace,SFMono-Regular,Menlo,monospace" fill="{col}">{esc(line)}</text>'
        )
    scroll_dist = len(mon_lines) * line_h

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 320" width="840" height="320" role="img" aria-label="Natalia's Burgundy Pixel Studio in Madrid">
  <defs>
    <linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['bg']}"/>
      <stop offset="100%" stop-color="{t['bg2']}"/>
    </linearGradient>
    <linearGradient id="skyGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{sky_top}"/>
      <stop offset="100%" stop-color="{sky_bot}"/>
    </linearGradient>
    <radialGradient id="lampHalo" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['lamp_glow']}" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="{t['lamp_glow']}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="screenGlow" cx="50%" cy="50%" r="55%">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="{t['accent']}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="winClip">
      <rect x="44" y="42" width="184" height="126"/>
    </clipPath>
    <clipPath id="monClip">
      <rect x="350" y="106" width="176" height="84" rx="2"/>
    </clipPath>
    <style>
      .twinkle {{ animation: twinkle 2.8s ease-in-out infinite; }}
      @keyframes twinkle {{ 0%,100% {{ opacity: 0.25; }} 50% {{ opacity: 1; }} }}
      .cloud-drift {{ animation: drift 14s ease-in-out infinite alternate; }}
      @keyframes drift {{ 0% {{ transform: translateX(-8px); }} 100% {{ transform: translateX(12px); }} }}
      .rain-drop {{ animation: rain 1.1s linear infinite; }}
      @keyframes rain {{ 0% {{ transform: translateY(-16px); opacity: 0; }} 30% {{ opacity: 0.9; }} 100% {{ transform: translateY(58px); opacity: 0; }} }}
      .snow-drop {{ animation: snow 2.8s linear infinite; }}
      @keyframes snow {{ 0% {{ transform: translateY(-12px) translateX(0); opacity: 0; }} 25% {{ opacity: 0.95; }} 100% {{ transform: translateY(56px) translateX(8px); opacity: 0; }} }}
      .term-scroll {{ animation: tscroll 14s linear infinite; }}
      @keyframes tscroll {{ 0% {{ transform: translateY(0); }} 100% {{ transform: translateY(-{scroll_dist}px); }} }}
      .steam1 {{ animation: steam 2.4s ease-out infinite; }}
      .steam2 {{ animation: steam 2.4s ease-out 0.8s infinite; }}
      .steam3 {{ animation: steam 2.4s ease-out 1.6s infinite; }}
      @keyframes steam {{ 0% {{ transform: translateY(0); opacity: 0; }} 30% {{ opacity: 0.75; }} 100% {{ transform: translateY(-16px); opacity: 0; }} }}
      .cat-breathe {{ animation: breathe 3.4s ease-in-out infinite; transform-origin: 158px 258px; }}
      @keyframes breathe {{ 0%,100% {{ transform: scaleY(1); }} 50% {{ transform: scaleY(1.05); }} }}
      .zzz1 {{ animation: zzz 3.2s ease-out infinite; }}
      .zzz2 {{ animation: zzz 3.2s ease-out 1.0s infinite; }}
      .zzz3 {{ animation: zzz 3.2s ease-out 2.0s infinite; }}
      @keyframes zzz {{ 0% {{ transform: translate(0, 0); opacity: 0; }} 25% {{ opacity: 0.95; }} 100% {{ transform: translate(12px, -22px); opacity: 0; }} }}
      .lamp-pulse {{ animation: lpulse 4.5s ease-in-out infinite; }}
      @keyframes lpulse {{ 0%,100% {{ opacity: 0.75; }} 50% {{ opacity: 1; }} }}
      .led-blink {{ animation: blink 1.6s steps(2, end) infinite; }}
      @keyframes blink {{ 0% {{ opacity: 1; }} 100% {{ opacity: 0.2; }} }}
    </style>
  </defs>

  <!-- Outer Card -->
  <rect x="1" y="1" width="838" height="318" rx="14" fill="url(#bgGrad)" stroke="{t['border']}" stroke-width="1.5"/>

  <!-- Top Studio Header Bar -->
  <rect x="1" y="1" width="838" height="30" rx="14" fill="{t['card_inner']}"/>
  <rect x="1" y="18" width="838" height="13" fill="{t['card_inner']}"/>
  <line x1="1" y1="31" x2="839" y2="31" stroke="{t['border']}" stroke-width="1"/>
  <circle cx="20" cy="16" r="4.5" fill="{t['accent']}"/>
  <circle cx="35" cy="16" r="4.5" fill="{t['accent_bright']}"/>
  <circle cx="50" cy="16" r="4.5" fill="{t['champagne']}"/>
  <text x="70" y="20" font-size="11" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-weight="700" letter-spacing="1.4" fill="{t['text']}">NATALIA'S AI STUDIO · PIXEL ROOM</text>
  <rect x="576" y="7" width="248" height="18" rx="9" fill="{t['accent_soft']}" stroke="{t['border']}" stroke-width="1"/>
  <circle cx="589" cy="16" r="3.5" fill="{t['accent_bright']}" class="led-blink"/>
  <text x="599" y="19.5" font-size="9.5" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-weight="700" fill="{t['champagne'] if mode == 'dark' else t['accent']}">MADRID · {weather['temp']}°C · {esc(weather['label'].upper())}</text>

  <!-- Room Backdrop (Pixel-crisp) -->
  <g shape-rendering="crispEdges">
    <!-- Wall -->
    <rect x="14" y="36" width="812" height="196" fill="{t['wall']}"/>
    <!-- Subtle vertical burgundy wallpaper stripes -->
    <rect x="256" y="36" width="6" height="196" fill="{t['wall_trim']}" opacity="0.35"/>
    <rect x="304" y="36" width="6" height="196" fill="{t['wall_trim']}" opacity="0.35"/>
    <rect x="572" y="36" width="6" height="196" fill="{t['wall_trim']}" opacity="0.35"/>
    <!-- Baseboard -->
    <rect x="14" y="224" width="812" height="8" fill="{t['wall_trim']}"/>
    <!-- Floor -->
    <rect x="14" y="232" width="812" height="58" fill="{t['floor']}"/>
    <rect x="14" y="248" width="812" height="2" fill="{t['floor_plank']}"/>
    <rect x="14" y="266" width="812" height="2" fill="{t['floor_plank']}"/>
    <rect x="14" y="282" width="812" height="2" fill="{t['floor_plank']}"/>
    <!-- Cozy Burgundy Rug -->
    <rect x="86" y="242" width="210" height="38" fill="{t['accent_deep']}"/>
    <rect x="92" y="246" width="198" height="30" fill="{t['accent']}" opacity="0.55"/>
    <rect x="98" y="250" width="186" height="22" fill="{t['accent_deep']}"/>

    <!-- WINDOW (Real-time Madrid weather) -->
    <rect x="38" y="38" width="196" height="138" fill="{t['wood_dark']}"/>
    <rect x="44" y="42" width="184" height="126" fill="url(#skyGrad)"/>
  </g>

  <g clip-path="url(#winClip)" shape-rendering="crispEdges">
    {"".join(weather_fx)}
    {skyline}
  </g>

  <!-- Window mullions & sill -->
  <g shape-rendering="crispEdges">
    <rect x="134" y="42" width="5" height="126" fill="{t['wood_dark']}"/>
    <rect x="44" y="106" width="184" height="5" fill="{t['wood_dark']}"/>
    <rect x="32" y="172" width="208" height="8" fill="{t['wood']}"/>
    <rect x="32" y="172" width="208" height="2" fill="{t['wood_light']}"/>
    <!-- Window curtains (burgundy velvet) -->
    <rect x="34" y="38" width="14" height="134" fill="{t['accent_deep']}"/>
    <rect x="38" y="38" width="4" height="134" fill="{t['accent']}"/>
    <rect x="224" y="38" width="14" height="134" fill="{t['accent_deep']}"/>
    <rect x="228" y="38" width="4" height="134" fill="{t['accent']}"/>

    <!-- Framed AI/SR Poster on wall -->
    <rect x="262" y="54" width="66" height="54" fill="{t['wood_dark']}"/>
    <rect x="266" y="58" width="58" height="46" fill="{t['card']}"/>
    <rect x="272" y="64" width="46" height="3" fill="{t['accent_bright']}"/>
    <rect x="272" y="72" width="32" height="3" fill="{t['champagne']}"/>
    <rect x="272" y="80" width="40" height="3" fill="{t['accent']}"/>
    <rect x="272" y="88" width="24" height="3" fill="{t['accent_bright']}"/>
    <rect x="272" y="94" width="46" height="2" fill="{t['border']}"/>

    <!-- BOOKSHELF (Dynamic language books) -->
    <rect x="606" y="62" width="196" height="10" fill="{t['wood_dark']}"/>
    <rect x="606" y="114" width="196" height="9" fill="{t['wood']}"/>
    <rect x="606" y="114" width="196" height="2" fill="{t['wood_light']}"/>
    <rect x="614" y="123" width="6" height="12" fill="{t['wood_dark']}"/>
    <rect x="788" y="123" width="6" height="12" fill="{t['wood_dark']}"/>
  </g>
  <!-- Books + labels -->
  <g shape-rendering="crispEdges">
    {"".join(books_svg)}
    <!-- Hanging plant on bookshelf -->
    <rect x="774" y="92" width="20" height="22" fill="{t['plant_pot']}"/>
    <rect x="772" y="90" width="24" height="4" fill="{t['accent_bright']}"/>
    <rect x="776" y="80" width="6" height="12" fill="{t['plant_leaf']}"/>
    <rect x="784" y="76" width="6" height="16" fill="{t['plant_leaf_dark']}"/>
    <rect x="790" y="82" width="6" height="10" fill="{t['plant_leaf']}"/>
    <rect x="794" y="92" width="5" height="26" fill="{t['plant_leaf']}"/>
    <rect x="798" y="110" width="5" height="18" fill="{t['plant_leaf_dark']}"/>
  </g>

  <!-- Ambient glows (Lamp + Monitor) -->
  <ellipse cx="304" cy="182" rx="76" ry="52" fill="url(#lampHalo)" class="lamp-pulse"/>
  <ellipse cx="438" cy="154" rx="126" ry="72" fill="url(#screenGlow)"/>

  <!-- DESK & SETUP -->
  <g shape-rendering="crispEdges">
    <!-- Desk legs & drawer -->
    <rect x="276" y="210" width="12" height="72" fill="{t['wood_dark']}"/>
    <rect x="598" y="210" width="12" height="72" fill="{t['wood_dark']}"/>
    <rect x="540" y="212" width="58" height="58" fill="{t['wood_dark']}"/>
    <rect x="544" y="216" width="50" height="16" fill="{t['wood']}"/>
    <rect x="564" y="222" width="10" height="3" fill="{t['champagne']}"/>
    <rect x="544" y="236" width="50" height="16" fill="{t['wood']}"/>
    <rect x="564" y="242" width="10" height="3" fill="{t['champagne']}"/>
    <!-- Desk tabletop -->
    <rect x="266" y="202" width="354" height="12" fill="{t['wood']}"/>
    <rect x="266" y="202" width="354" height="3" fill="{t['wood_light']}"/>

    <!-- Desk Lamp (Left of desk) -->
    <rect x="288" y="196" width="24" height="6" fill="{t['wood_dark']}"/>
    <rect x="298" y="160" width="4" height="36" fill="{t['champagne']}"/>
    <rect x="298" y="156" width="14" height="4" fill="{t['champagne']}"/>
    <rect x="302" y="160" width="22" height="12" fill="{t['lamp_shade']}"/>
    <rect x="306" y="172" width="14" height="4" fill="{t['lamp_glow']}" class="lamp-pulse"/>

    <!-- Monitor Stand & Bezel -->
    <rect x="424" y="194" width="28" height="8" fill="{t['monitor_bezel']}"/>
    <rect x="412" y="198" width="52" height="4" fill="{t['monitor_bezel']}"/>
    <rect x="342" y="98" width="192" height="100" fill="{t['monitor_bezel']}"/>
    <rect x="346" y="102" width="184" height="92" fill="{t['monitor_screen']}"/>
    <!-- Monitor power LED -->
    <rect x="524" y="195" width="4" height="2" fill="{t['accent_bright']}" class="led-blink"/>

    <!-- Keyboard & Mouse -->
    <rect x="386" y="204" width="104" height="6" fill="{t['monitor_bezel']}"/>
    <rect x="392" y="205" width="92" height="2" fill="{t['accent_bright']}" opacity="0.65"/>
    <rect x="502" y="204" width="14" height="6" fill="{t['monitor_bezel']}"/>

    <!-- Steaming Coffee Mug -->
    <rect x="556" y="182" width="20" height="20" fill="{t['mug']}"/>
    <rect x="576" y="186" width="6" height="12" fill="{t['mug']}"/>
    <rect x="576" y="189" width="3" height="6" fill="{t['wall']}"/>
    <rect x="559" y="184" width="14" height="3" fill="{t['coffee']}"/>
    <rect x="562" y="190" width="8" height="6" fill="{t['accent']}"/>
  </g>

  <!-- Coffee Steam Particles -->
  <g shape-rendering="crispEdges">
    <rect x="560" y="174" width="3" height="6" fill="{t['champagne']}" class="steam1"/>
    <rect x="566" y="170" width="3" height="8" fill="{t['champagne']}" class="steam2"/>
    <rect x="572" y="174" width="3" height="6" fill="{t['champagne']}" class="steam3"/>
  </g>

  <!-- Monitor Scrolling Terminal -->
  <g clip-path="url(#monClip)">
    <g class="term-scroll">
      {"".join(scroll_items)}
    </g>
  </g>

  <!-- SLEEPING CAT on burgundy cushion (left floor) -->
  <g shape-rendering="crispEdges">
    <!-- Cushion -->
    <rect x="116" y="256" width="84" height="18" fill="{t['cat_cushion']}"/>
    <rect x="122" y="252" width="72" height="6" fill="{t['accent']}"/>
  </g>
  <g class="cat-breathe" shape-rendering="crispEdges">
    <!-- Cat curled body -->
    <rect x="128" y="242" width="52" height="18" fill="{t['cat_body']}"/>
    <rect x="134" y="238" width="38" height="6" fill="{t['cat_body']}"/>
    <!-- Stripes -->
    <rect x="142" y="240" width="5" height="8" fill="{t['cat_stripe']}"/>
    <rect x="154" y="240" width="5" height="8" fill="{t['cat_stripe']}"/>
    <rect x="166" y="242" width="5" height="7" fill="{t['cat_stripe']}"/>
    <!-- Cat head & ears -->
    <rect x="170" y="238" width="22" height="18" fill="{t['cat_body']}"/>
    <rect x="172" y="233" width="5" height="6" fill="{t['cat_body']}"/>
    <rect x="185" y="233" width="5" height="6" fill="{t['cat_body']}"/>
    <rect x="173" y="235" width="3" height="3" fill="{t['accent_bright']}"/>
    <rect x="186" y="235" width="3" height="3" fill="{t['accent_bright']}"/>
    <!-- Sleeping closed eyes & nose -->
    <rect x="175" y="246" width="4" height="2" fill="{t['wood_dark']}"/>
    <rect x="184" y="246" width="4" height="2" fill="{t['wood_dark']}"/>
    <rect x="180" y="249" width="3" height="2" fill="{t['accent_bright']}"/>
    <!-- Curled tail -->
    <rect x="122" y="250" width="12" height="6" fill="{t['cat_stripe']}"/>
  </g>
  <!-- Floating Zzz -->
  <g font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-weight="700" fill="{t['champagne']}">
    <text x="194" y="234" font-size="10" class="zzz1">z</text>
    <text x="200" y="226" font-size="12" class="zzz2">Z</text>
    <text x="208" y="218" font-size="14" class="zzz3">z</text>
  </g>

  <!-- Floor Plant (Far right) -->
  <g shape-rendering="crispEdges">
    <rect x="708" y="236" width="34" height="36" fill="{t['plant_pot']}"/>
    <rect x="704" y="232" width="42" height="6" fill="{t['accent_bright']}"/>
    <rect x="720" y="196" width="8" height="36" fill="{t['plant_leaf_dark']}"/>
    <rect x="708" y="206" width="14" height="26" fill="{t['plant_leaf']}"/>
    <rect x="728" y="202" width="14" height="30" fill="{t['plant_leaf']}"/>
    <rect x="716" y="182" width="12" height="22" fill="{t['plant_leaf']}"/>
    <rect x="732" y="188" width="12" height="18" fill="{t['plant_leaf_dark']}"/>
  </g>

  <!-- Bottom Status Strip -->
  <rect x="1" y="292" width="838" height="27" rx="12" fill="{t['card_inner']}"/>
  <rect x="1" y="292" width="838" height="12" fill="{t['card_inner']}"/>
  <line x1="1" y1="292" x2="839" y2="292" stroke="{t['border']}" stroke-width="1"/>
  <rect x="1" y="1" width="838" height="318" rx="14" fill="none" stroke="{t['border']}" stroke-width="1.5"/>
  <text x="18" y="309" font-size="10" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" fill="{t['muted']}">
    <tspan fill="{t['accent_bright']}">●</tspan> AI Tech Specialist · Orange CoE AI   <tspan fill="{t['dim']}">|</tspan>   Private + Public Stats Synced
  </text>
  <text x="822" y="309" text-anchor="end" font-size="10" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" fill="{t['dim']}">
    Updated {esc(weather['date_str'])} · {esc(weather['time_str'])}
  </text>
</svg>
"""


# ---------------------------------------------------------------------------
# 2. GITHUB STATS CARD (412 x 206)
# ---------------------------------------------------------------------------
def render_stats_card(metrics: dict, mode: str) -> str:
    t = THEMES[mode]
    radius = 40
    circ = 2 * math.pi * radius
    dash_target = circ * (1 - metrics["rank_pct"] / 100.0)

    rows = [
        ("Total Contributions", fmt_num(metrics["total_all_time"]), "all-time"),
        (f"{metrics['cur_year']} Contributions", fmt_num(metrics["year_total"]), "incl. private"),
        ("Merged Pull Requests", fmt_num(metrics["merged_prs"]), "private + pub"),
        ("PR Code Reviews", fmt_num(metrics["reviewed_prs"]), "peer reviews"),
        ("Active Days", f"{metrics['active_days_cur']}d", f"in {metrics['cur_year']}"),
    ]

    rows_svg = []
    for i, (label, val, sub) in enumerate(rows):
        y = 66 + i * 26
        delay = 0.12 * i
        rows_svg.append(
            f'<g class="fade-row" style="animation-delay:{delay:.2f}s">'
            f'<circle cx="24" cy="{y - 4}" r="3" fill="{t["accent_bright"]}"/>'
            f'<text x="35" y="{y}" font-size="12" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif" fill="{t["muted"]}">{esc(label)}</text>'
            f'<text x="248" y="{y}" text-anchor="end" font-size="13" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-weight="700" fill="{t["text"]}">{esc(val)}</text>'
            f"</g>"
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 412 206" width="412" height="206" role="img" aria-label="Natalia GitHub Stats">
  <defs>
    <linearGradient id="ringGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['champagne']}"/>
      <stop offset="50%" stop-color="{t['accent_bright']}"/>
      <stop offset="100%" stop-color="{t['accent']}"/>
    </linearGradient>
    <style>
      .ring-anim {{
        stroke-dasharray: {circ:.1f};
        stroke-dashoffset: {circ:.1f};
        animation: ringFill 1.4s cubic-bezier(0.22, 1, 0.36, 1) forwards;
      }}
      @keyframes ringFill {{
        to {{ stroke-dashoffset: {dash_target:.1f}; }}
      }}
      .fade-row {{ opacity: 0; animation: fadeIn 0.6s ease forwards; }}
      @keyframes fadeIn {{ to {{ opacity: 1; }} }}
      .rank-pulse {{ animation: rpulse 3.2s ease-in-out infinite; }}
      @keyframes rpulse {{ 0%,100% {{ opacity: 0.92; }} 50% {{ opacity: 1; }} }}
    </style>
  </defs>

  <rect x="1" y="1" width="410" height="204" rx="12" fill="{t['card']}" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="1" y="1" width="410" height="4" rx="2" fill="url(#ringGrad)"/>

  <text x="20" y="34" font-size="13.5" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-weight="700" letter-spacing="1" fill="{t['accent_bright']}">GITHUB STATS</text>
  <text x="392" y="33" text-anchor="end" font-size="10" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" fill="{t['dim']}">PRIVATE + PUBLIC</text>
  <line x1="20" y1="44" x2="392" y2="44" stroke="{t['grid']}" stroke-width="1"/>

  {"".join(rows_svg)}

  <!-- Animated Rank Ring -->
  <g transform="translate(332, 122)">
    <circle cx="0" cy="0" r="{radius}" fill="none" stroke="{t['accent_soft']}" stroke-width="7"/>
    <circle cx="0" cy="0" r="{radius}" fill="none" stroke="url(#ringGrad)" stroke-width="7"
            stroke-linecap="round" transform="rotate(-90)" class="ring-anim"/>
    <text x="0" y="6" text-anchor="middle" font-size="26" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif" font-weight="800" fill="{t['text']}" class="rank-pulse">{esc(metrics['rank'])}</text>
    <text x="0" y="22" text-anchor="middle" font-size="9" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" letter-spacing="1" fill="{t['champagne']}">RANK</text>
  </g>
</svg>
"""


# ---------------------------------------------------------------------------
# 3. MOST USED LANGUAGES CARD (412 x 206)
# ---------------------------------------------------------------------------
def render_langs_card(metrics: dict, mode: str) -> str:
    t = THEMES[mode]
    langs = metrics["languages"][:6]
    total_pct = sum(l["pct"] for l in langs) or 100.0

    # Stacked horizontal bar
    bar_x = 20.0
    bar_w = 372.0
    bar_segs = []
    for l in langs:
        seg_w = max(4.0, bar_w * (l["pct"] / total_pct))
        col = LANG_COLORS.get(l["name"], t["accent"])
        bar_segs.append(f'<rect x="{bar_x:.1f}" y="58" width="{seg_w:.1f}" height="12" fill="{col}"/>')
        bar_x += seg_w

    # 2-column legend
    legend_svg = []
    for i, l in enumerate(langs):
        col = LANG_COLORS.get(l["name"], t["accent"])
        cx = 20 if i % 2 == 0 else 214
        cy = 104 + (i // 2) * 30
        name_disp = "Jupyter" if l["name"] == "Jupyter Notebook" else ("Terraform (HCL)" if l["name"] == "HCL" else l["name"])
        delay = 0.1 * i
        legend_svg.append(
            f'<g class="fade-row" style="animation-delay:{delay:.2f}s">'
            f'<rect x="{cx}" y="{cy - 10}" width="10" height="10" rx="3" fill="{col}"/>'
            f'<text x="{cx + 18}" y="{cy - 1}" font-size="12" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif" fill="{t["text"]}">{esc(name_disp)}</text>'
            f'<text x="{cx + 174}" y="{cy - 1}" text-anchor="end" font-size="11.5" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-weight="700" fill="{t["champagne"]}">{l["pct"]:.1f}%</text>'
            f'<rect x="{cx + 18}" y="{cy + 5}" width="156" height="3" rx="1.5" fill="{t["accent_soft"]}"/>'
            f'<rect x="{cx + 18}" y="{cy + 5}" width="{max(4.0, 156.0 * min(l["pct"], 100.0) / 100.0):.1f}" height="3" rx="1.5" fill="{col}" class="bar-grow"/>'
            f"</g>"
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 412 206" width="412" height="206" role="img" aria-label="Most Used Languages">
  <defs>
    <linearGradient id="topBarL" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['accent']}"/>
      <stop offset="50%" stop-color="{t['accent_bright']}"/>
      <stop offset="100%" stop-color="{t['champagne']}"/>
    </linearGradient>
    <clipPath id="stackClip">
      <rect x="20" y="58" width="372" height="12" rx="6"/>
    </clipPath>
    <style>
      .bar-reveal {{ transform-origin: 20px 64px; animation: growX 1.1s cubic-bezier(0.22, 1, 0.36, 1) forwards; }}
      .bar-grow {{ animation: fadeIn 1s ease forwards; }}
      @keyframes growX {{ 0% {{ transform: scaleX(0); }} 100% {{ transform: scaleX(1); }} }}
      .fade-row {{ opacity: 0; animation: fadeIn 0.6s ease forwards; }}
      @keyframes fadeIn {{ to {{ opacity: 1; }} }}
    </style>
  </defs>

  <rect x="1" y="1" width="410" height="204" rx="12" fill="{t['card']}" stroke="{t['border']}" stroke-width="1.5"/>
  <rect x="1" y="1" width="410" height="4" rx="2" fill="url(#topBarL)"/>

  <text x="20" y="34" font-size="13.5" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-weight="700" letter-spacing="1" fill="{t['accent_bright']}">MOST USED LANGUAGES</text>
  <text x="392" y="33" text-anchor="end" font-size="10" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" fill="{t['dim']}">NON-FORK REPOS</text>
  <line x1="20" y1="44" x2="392" y2="44" stroke="{t['grid']}" stroke-width="1"/>

  <rect x="20" y="58" width="372" height="12" rx="6" fill="{t['accent_soft']}"/>
  <g clip-path="url(#stackClip)" class="bar-reveal">
    {"".join(bar_segs)}
  </g>

  {"".join(legend_svg)}
</svg>
"""


# ---------------------------------------------------------------------------
# 4. CONTRIBUTION STREAK & CADENCE CARD (840 x 164)
# ---------------------------------------------------------------------------
def render_streak_card(metrics: dict, mode: str) -> str:
    t = THEMES[mode]
    radius = 36
    circ = 2 * math.pi * radius
    streak_pct = min(100, max(18, int((metrics["longest_streak"] / 30.0) * 100)))
    dash_target = circ * (1 - streak_pct / 100.0)

    # Mini 12-week bar sparkline on the right panel
    weeks = metrics["weekly_sums"][-12:]
    max_w = max((w[1] for w in weeks), default=1) or 1
    spark_bars = []
    for i, (_, cnt) in enumerate(weeks):
        bh = max(4, int((cnt / max_w) * 34))
        bx = 610 + i * 16
        by = 132 - bh
        col = t["champagne"] if cnt == max_w else (t["accent_bright"] if cnt >= max_w * 0.5 else t["accent"])
        spark_bars.append(
            f'<rect x="{bx}" y="{by}" width="10" height="{bh}" rx="3" fill="{col}" opacity="0.92"/>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 164" width="840" height="164" role="img" aria-label="Contribution Streak and Cadence">
  <defs>
    <linearGradient id="streakGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['champagne']}"/>
      <stop offset="50%" stop-color="{t['accent_bright']}"/>
      <stop offset="100%" stop-color="{t['accent']}"/>
    </linearGradient>
    <style>
      .sring {{
        stroke-dasharray: {circ:.1f};
        stroke-dashoffset: {circ:.1f};
        animation: sfill 1.4s cubic-bezier(0.22, 1, 0.36, 1) forwards;
      }}
      @keyframes sfill {{ to {{ stroke-dashoffset: {dash_target:.1f}; }} }}
      .flame {{ animation: flicker 2.2s ease-in-out infinite; transform-origin: 420px 34px; }}
      @keyframes flicker {{ 0%,100% {{ transform: scale(1); opacity: 0.9; }} 50% {{ transform: scale(1.12); opacity: 1; }} }}
    </style>
  </defs>

  <rect x="1" y="1" width="838" height="162" rx="12" fill="{t['card']}" stroke="{t['border']}" stroke-width="1.5"/>

  <!-- Dividers -->
  <line x1="278" y1="22" x2="278" y2="142" stroke="{t['grid']}" stroke-width="1.2"/>
  <line x1="562" y1="22" x2="562" y2="142" stroke="{t['grid']}" stroke-width="1.2"/>

  <!-- Left Panel: Total Contributions -->
  <text x="140" y="38" text-anchor="middle" font-size="11" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-weight="700" letter-spacing="1.2" fill="{t['accent_bright']}">TOTAL CONTRIBUTIONS</text>
  <text x="140" y="92" text-anchor="middle" font-size="38" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif" font-weight="800" fill="{t['text']}">{fmt_num(metrics['total_all_time'])}</text>
  <text x="140" y="118" text-anchor="middle" font-size="11.5" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" fill="{t['muted']}">{esc(fmt_short_date(metrics['first_active_date']))} – Present</text>
  <text x="140" y="138" text-anchor="middle" font-size="10.5" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" fill="{t['champagne']}">{fmt_num(metrics['year_total'])} in {metrics['cur_year']} ({metrics['restricted_cur']} private)</text>

  <!-- Center Panel: Longest Streak Ring -->
  <g transform="translate(420, 74)">
    <circle cx="0" cy="0" r="{radius}" fill="none" stroke="{t['accent_soft']}" stroke-width="6.5"/>
    <circle cx="0" cy="0" r="{radius}" fill="none" stroke="url(#streakGrad)" stroke-width="6.5"
            stroke-linecap="round" transform="rotate(-90)" class="sring"/>
    <text x="0" y="8" text-anchor="middle" font-size="25" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif" font-weight="800" fill="{t['text']}">{metrics['longest_streak']}d</text>
  </g>
  <!-- Flame icon at top of ring -->
  <path class="flame" d="M420 22 C424 28, 427 31, 425 36 C424 39, 422 40, 420 40 C418 40, 416 39, 415 36 C413 31, 416 28, 420 22 Z" fill="{t['champagne']}"/>
  <text x="420" y="130" text-anchor="middle" font-size="11" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-weight="700" letter-spacing="1" fill="{t['accent_bright']}">LONGEST STREAK</text>
  <text x="420" y="146" text-anchor="middle" font-size="10" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" fill="{t['muted']}">{esc(fmt_short_date(metrics['longest_start']))} → {esc(fmt_short_date(metrics['longest_end']))}</text>

  <!-- Right Panel: 2026 Velocity & 12-Week Pulse -->
  <text x="701" y="38" text-anchor="middle" font-size="11" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-weight="700" letter-spacing="1.2" fill="{t['accent_bright']}">{metrics['cur_year']} PEAK &amp; 12W PULSE</text>
  <text x="610" y="68" font-size="12" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif" fill="{t['muted']}">Best Day</text>
  <text x="794" y="68" text-anchor="end" font-size="14" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-weight="700" fill="{t['champagne']}">{metrics['max_day_cur']} contribs</text>
  <text x="610" y="88" font-size="12" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif" fill="{t['muted']}">Current Streak</text>
  <text x="794" y="88" text-anchor="end" font-size="14" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-weight="700" fill="{t['text']}">{metrics['cur_streak']} days</text>
  {"".join(spark_bars)}
  <text x="701" y="148" text-anchor="middle" font-size="9.5" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" fill="{t['dim']}">Last 12 weeks activity cadence</text>
</svg>
"""


# ---------------------------------------------------------------------------
# 5. ACTIVITY WAVE GRAPH (840 x 210)
# ---------------------------------------------------------------------------
def render_activity_graph(metrics: dict, mode: str) -> str:
    t = THEMES[mode]
    series = metrics["weekly_sums"]
    if not series:
        series = [("2026-01-01", 0)]
    max_v = max(v for _, v in series) or 1
    y_top, y_bot = 58.0, 168.0
    x_left, x_right = 52.0, 808.0
    step_x = (x_right - x_left) / max(1, len(series) - 1)

    pts: list[tuple[float, float, str, int]] = []
    for i, (d_str, val) in enumerate(series):
        x = x_left + i * step_x
        y = y_bot - (val / max_v) * (y_bot - y_top)
        pts.append((x, y, d_str, val))

    # Smooth cubic bezier path
    path_d = f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(1, len(pts)):
        x0, y0 = pts[i - 1][0], pts[i - 1][1]
        x1, y1 = pts[i][0], pts[i][1]
        cx = (x0 + x1) / 2.0
        path_d += f" C {cx:.1f} {y0:.1f}, {cx:.1f} {y1:.1f}, {x1:.1f} {y1:.1f}"

    area_d = f"{path_d} L {pts[-1][0]:.1f} {y_bot:.1f} L {pts[0][0]:.1f} {y_bot:.1f} Z"

    # Horizontal gridlines
    grid_svg = []
    for frac in (0.0, 0.5, 1.0):
        gy = y_bot - frac * (y_bot - y_top)
        gv = round(max_v * frac)
        grid_svg.append(
            f'<line x1="{x_left:.0f}" y1="{gy:.1f}" x2="{x_right:.0f}" y2="{gy:.1f}" stroke="{t["grid"]}" stroke-dasharray="3,4"/>'
            f'<text x="{x_left - 10:.0f}" y="{gy + 3.5:.1f}" text-anchor="end" font-size="9.5" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" fill="{t["dim"]}">{gv}</text>'
        )

    # Nodes & x-axis labels (every 3rd week)
    nodes_svg = []
    labels_svg = []
    for i, (x, y, d_str, val) in enumerate(pts):
        is_peak = val == max_v and val > 0
        r = 4.5 if is_peak else 3.0
        fill = t["champagne"] if is_peak else t["accent_bright"]
        nodes_svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{t["card"]}" stroke-width="1.5"/>')
        if is_peak:
            nodes_svg.append(
                f'<text x="{x:.1f}" y="{y - 10:.1f}" text-anchor="middle" font-size="10" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-weight="700" fill="{t["champagne"]}">{val}</text>'
            )
        if i % 3 == 0 or i == len(pts) - 1:
            short_d = d_str[5:]  # MM-DD
            labels_svg.append(
                f'<text x="{x:.1f}" y="190" text-anchor="middle" font-size="9.5" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" fill="{t["dim"]}">{esc(short_d)}</text>'
            )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 210" width="840" height="210" role="img" aria-label="16-Week Contribution Activity Wave">
  <defs>
    <linearGradient id="waveLine" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['accent']}"/>
      <stop offset="50%" stop-color="{t['accent_bright']}"/>
      <stop offset="100%" stop-color="{t['champagne']}"/>
    </linearGradient>
    <linearGradient id="waveArea" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['accent_bright']}" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="{t['accent']}" stop-opacity="0.02"/>
    </linearGradient>
    <style>
      .wave-stroke {{
        stroke-dasharray: 1400;
        stroke-dashoffset: 1400;
        animation: drawWave 2.0s cubic-bezier(0.22, 1, 0.36, 1) forwards;
      }}
      @keyframes drawWave {{ to {{ stroke-dashoffset: 0; }} }}
    </style>
  </defs>

  <rect x="1" y="1" width="838" height="208" rx="12" fill="{t['card']}" stroke="{t['border']}" stroke-width="1.5"/>

  <text x="24" y="32" font-size="13" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-weight="700" letter-spacing="1" fill="{t['accent_bright']}">CONTRIBUTION ACTIVITY WAVE</text>
  <text x="816" y="31" text-anchor="end" font-size="10" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" fill="{t['dim']}">LAST 16 WEEKS · WEEKLY TOTALS (PRIVATE + PUBLIC)</text>

  {"".join(grid_svg)}

  <path d="{area_d}" fill="url(#waveArea)"/>
  <path d="{path_d}" fill="none" stroke="url(#waveLine)" stroke-width="2.8" stroke-linecap="round" class="wave-stroke"/>

  {"".join(nodes_svg)}
  {"".join(labels_svg)}
</svg>
"""


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    weather = fetch_madrid_weather()
    metrics = fetch_github_metrics()

    outputs = {
        "tiny-room-dark.svg": render_tiny_room(metrics, weather, "dark"),
        "tiny-room-light.svg": render_tiny_room(metrics, weather, "light"),
        "stats-card-dark.svg": render_stats_card(metrics, "dark"),
        "stats-card-light.svg": render_stats_card(metrics, "light"),
        "langs-card-dark.svg": render_langs_card(metrics, "dark"),
        "langs-card-light.svg": render_langs_card(metrics, "light"),
        "streak-card-dark.svg": render_streak_card(metrics, "dark"),
        "streak-card-light.svg": render_streak_card(metrics, "light"),
        "activity-graph-dark.svg": render_activity_graph(metrics, "dark"),
        "activity-graph-light.svg": render_activity_graph(metrics, "light"),
    }

    for fname, content in outputs.items():
        (ASSETS_DIR / fname).write_text(content, encoding="utf-8")

    print(
        f"Generated {len(outputs)} SVGs | "
        f"all_time={metrics['total_all_time']} "
        f"year={metrics['year_total']} "
        f"prs={metrics['merged_prs']} "
        f"reviews={metrics['reviewed_prs']} "
        f"streak={metrics['longest_streak']}d "
        f"madrid={weather['temp']}°C ({weather['label']})"
    )


if __name__ == "__main__":
    main()
