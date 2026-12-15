#!/usr/bin/env python3
"""Generate an animated Cyber-Cyan Pixel Gemini-Cat SVG pet for GitHub Profile."""

from __future__ import annotations

import datetime as dt
import json
import math
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

USERNAME = os.environ.get("GITHUB_USERNAME", "Oct-Madeline")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUTPUT_PATH = Path(__file__).resolve().parent.parent / "assets" / "gemini-pet.svg"


def fetch_github_stats(username: str, token: str) -> dict[str, Any]:
    """Fetch yearly & 7-day contributions via GraphQL (with REST fallback)."""
    stats: dict[str, Any] = {
        "total_contributions": 12,
        "week_contributions": 4,
        "streak_days": 2,
        "public_repos": 4,
        "followers": 1,
    }

    if token:
        query = """
        query($login: String!) {
          user(login: $login) {
            followers { totalCount }
            repositories(privacy: PUBLIC) { totalCount }
            contributionsCollection {
              contributionCalendar {
                totalContributions
                weeks {
                  contributionDays {
                    contributionCount
                    date
                  }
                }
              }
            }
          }
        }
        """
        payload = json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8")
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=payload,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "User-Agent": "gemini-pet-generator",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            user = data.get("data", {}).get("user")
            if user:
                cal = user["contributionsCollection"]["contributionCalendar"]
                days = [d for w in cal["weeks"] for d in w["contributionDays"]]
                recent_7 = days[-7:] if len(days) >= 7 else days
                week_sum = sum(d["contributionCount"] for d in recent_7)

                streak = 0
                for idx, d in enumerate(reversed(days)):
                    if d["contributionCount"] > 0:
                        streak += 1
                    elif idx == 0:
                        continue
                    else:
                        break

                stats["total_contributions"] = int(cal["totalContributions"])
                stats["week_contributions"] = int(week_sum)
                stats["streak_days"] = int(streak)
                stats["public_repos"] = int(user["repositories"]["totalCount"])
                stats["followers"] = int(user["followers"]["totalCount"])
                return stats
        except Exception as exc:
            print(f"[warn] GraphQL fetch failed, falling back to REST: {exc}")

    try:
        req = urllib.request.Request(
            f"https://api.github.com/users/{username}",
            headers={"User-Agent": "gemini-pet-generator"},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            u = json.loads(resp.read().decode("utf-8"))
        stats["public_repos"] = int(u.get("public_repos", stats["public_repos"]))
        stats["followers"] = int(u.get("followers", stats["followers"]))
    except Exception as exc:
        print(f"[warn] REST fallback skipped: {exc}")

    return stats


def compute_pet_state(stats: dict[str, Any]) -> dict[str, Any]:
    total = stats["total_contributions"]
    week = stats["week_contributions"]
    streak = stats["streak_days"]
    repos = stats["public_repos"]

    xp_total = total * 12 + repos * 25 + streak * 15
    level = max(1, int(math.floor(math.sqrt(xp_total / 35))) + 1)
    curr_lvl_xp = 35 * ((level - 1) ** 2)
    next_lvl_xp = 35 * (level ** 2)
    span = max(1, next_lvl_xp - curr_lvl_xp)
    xp_in_level = max(0, xp_total - curr_lvl_xp)
    exp_pct = min(100, int(round((xp_in_level / span) * 100)))

    if week >= 15 or streak >= 5:
        mood_code = "OVERDRIVE"
        mood_label = "HYPER CODING"
        mood_badge = "#00f5d4"
        dialogue = "Turbo purring! Commits are flowing like neon light ~"
    elif week >= 4 or streak >= 2:
        mood_code = "FOCUSED"
        mood_label = "DEEP FOCUS"
        mood_badge = "#22d3ee"
        dialogue = "Tap-tap-tap... Crafting clean cyber code with Anbi!"
    elif week >= 1:
        mood_code = "CRUISING"
        mood_label = "CHILL CRUISE"
        mood_badge = "#38bdf8"
        dialogue = "Sipping cyber coffee &amp; watching the stars blink."
    else:
        mood_code = "STANDBY"
        mood_label = "RECHARGING"
        mood_badge = "#67e8f9"
        dialogue = "Charging neon batteries... Push a commit to feed me!"

    return {
        "level": level,
        "xp_total": xp_total,
        "exp_pct": exp_pct,
        "mood_code": mood_code,
        "mood_label": mood_label,
        "mood_badge": mood_badge,
        "dialogue": dialogue,
    }


def render_svg(stats: dict[str, Any], pet: dict[str, Any]) -> str:
    now_str = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=8)).strftime("%Y-%m-%d %H:%M CST")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="760" height="228" viewBox="0 0 760 228" role="img" aria-label="Gemini-Cat Cyber Pet">
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#050914"/>
      <stop offset="55%" stop-color="#071221"/>
      <stop offset="100%" stop-color="#082032"/>
    </linearGradient>
    <linearGradient id="cyanBar" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0891b2"/>
      <stop offset="55%" stop-color="#06b6d4"/>
      <stop offset="100%" stop-color="#00f5d4"/>
    </linearGradient>
    <linearGradient id="starGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#e0f2fe"/>
      <stop offset="50%" stop-color="#22d3ee"/>
      <stop offset="100%" stop-color="#00f5d4"/>
    </linearGradient>
    <pattern id="scanlines" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="#22d3ee" fill-opacity="0.045"/>
    </pattern>
    <filter id="glow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="3.2" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <style>
      .mono {{ font-family: 'Fira Code', 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
      .cat-bob {{ animation: bob 2.6s ease-in-out infinite; transform-origin: 120px 140px; }}
      .tail-wag {{ animation: wag 1.8s ease-in-out infinite; transform-origin: 162px 158px; }}
      .paw-tap {{ animation: tap 0.9s steps(2, end) infinite; }}
      .eyes-open {{ animation: blinkOpen 4.2s infinite; }}
      .eyes-closed {{ animation: blinkClosed 4.2s infinite; }}
      .star-float {{ animation: starFloat 2.8s ease-in-out infinite; transform-origin: 120px 58px; }}
      .spark-1 {{ animation: twinkle 2.2s ease-in-out infinite; }}
      .spark-2 {{ animation: twinkle 2.8s ease-in-out 0.7s infinite; }}
      .spark-3 {{ animation: twinkle 2.4s ease-in-out 1.3s infinite; }}
      .pulse-dot {{ animation: pulse 1.8s ease-in-out infinite; }}
      .cursor-blink {{ animation: cursor 1.1s steps(2, end) infinite; }}

      @keyframes bob {{
        0%, 100% {{ transform: translateY(0px); }}
        50% {{ transform: translateY(-4px); }}
      }}
      @keyframes wag {{
        0%, 100% {{ transform: rotate(0deg); }}
        50% {{ transform: rotate(10deg); }}
      }}
      @keyframes tap {{
        0% {{ transform: translateY(0px); }}
        50% {{ transform: translateY(-3px); }}
      }}
      @keyframes blinkOpen {{
        0%, 91%, 100% {{ opacity: 1; }}
        94%, 97% {{ opacity: 0; }}
      }}
      @keyframes blinkClosed {{
        0%, 91%, 100% {{ opacity: 0; }}
        94%, 97% {{ opacity: 1; }}
      }}
      @keyframes starFloat {{
        0%, 100% {{ transform: translateY(0px) scale(1); }}
        50% {{ transform: translateY(-5px) scale(1.08); }}
      }}
      @keyframes twinkle {{
        0%, 100% {{ opacity: 0.25; }}
        50% {{ opacity: 1; }}
      }}
      @keyframes pulse {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.35; }}
      }}
      @keyframes cursor {{
        0% {{ opacity: 1; }}
        50% {{ opacity: 0; }}
      }}
    </style>
  </defs>

  <rect x="2" y="2" width="756" height="224" rx="14" fill="url(#bgGrad)" stroke="#164e63" stroke-width="1.6"/>
  <rect x="2" y="2" width="756" height="224" rx="14" fill="url(#scanlines)"/>

  <path d="M 2 16 Q 2 2 16 2 L 744 2 Q 758 2 758 16 L 758 34 L 2 34 Z" fill="#0a1929" fill-opacity="0.9"/>
  <line x1="2" y1="34" x2="758" y2="34" stroke="#164e63" stroke-width="1"/>
  <circle cx="22" cy="18" r="4.5" fill="#00f5d4" class="pulse-dot"/>
  <circle cx="38" cy="18" r="4.5" fill="#06b6d4" fill-opacity="0.7"/>
  <circle cx="54" cy="18" r="4.5" fill="#164e63"/>
  <text x="72" y="22" class="mono" font-size="11.5" font-weight="600" fill="#22d3ee" letter-spacing="0.8">GEMINI-CAT // PET_OS v2.0</text>
  <text x="740" y="22" text-anchor="end" class="mono" font-size="10.5" fill="#64748b">SYNCED {now_str}</text>

  <rect x="18" y="48" width="206" height="162" rx="10" fill="#040914" stroke="#164e63" stroke-width="1"/>
  <ellipse cx="121" cy="184" rx="60" ry="10" fill="#06b6d4" fill-opacity="0.16"/>
  <ellipse cx="121" cy="184" rx="38" ry="5" fill="#00f5d4" fill-opacity="0.22"/>

  <rect x="38" y="72" width="5" height="5" fill="#22d3ee" class="spark-1"/>
  <rect x="196" y="84" width="5" height="5" fill="#00f5d4" class="spark-2"/>
  <rect x="46" y="156" width="4" height="4" fill="#38bdf8" class="spark-3"/>
  <rect x="188" y="150" width="4" height="4" fill="#22d3ee" class="spark-1"/>

  <g class="star-float" filter="url(#glow)">
    <path d="M121 53 C122.2 61.5 123.5 62.8 132 64 C123.5 65.2 122.2 66.5 121 75 C119.8 66.5 118.5 65.2 110 64 C118.5 62.8 119.8 61.5 121 53 Z" fill="url(#starGrad)"/>
  </g>

  <g class="cat-bob">
    <g class="tail-wag">
      <rect x="153" y="150" width="16" height="8" fill="#1e293b"/>
      <rect x="161" y="134" width="8" height="16" fill="#1e293b"/>
      <rect x="161" y="134" width="8" height="8" fill="#22d3ee"/>
    </g>

    <rect x="81" y="86" width="16" height="16" fill="#1e293b"/>
    <rect x="145" y="86" width="16" height="16" fill="#1e293b"/>
    <rect x="89" y="94" width="8" height="8" fill="#06b6d4"/>
    <rect x="145" y="94" width="8" height="8" fill="#06b6d4"/>

    <rect x="89" y="94" width="64" height="8" fill="#1e293b"/>
    <rect x="81" y="102" width="80" height="40" fill="#1e293b"/>
    <rect x="117" y="104" width="8" height="6" fill="#00f5d4"/>

    <rect x="89" y="142" width="64" height="32" fill="#1e293b"/>
    <rect x="105" y="150" width="32" height="24" fill="#e2f8ff"/>

    <rect x="85" y="142" width="72" height="8" fill="#06b6d4"/>
    <rect x="117" y="146" width="8" height="10" fill="#00f5d4"/>

    <rect x="89" y="170" width="16" height="10" fill="#e2f8ff" class="paw-tap"/>
    <rect x="137" y="170" width="16" height="10" fill="#e2f8ff"/>

    <rect x="87" y="128" width="8" height="5" fill="#0891b2" fill-opacity="0.85"/>
    <rect x="147" y="128" width="8" height="5" fill="#0891b2" fill-opacity="0.85"/>

    <g class="eyes-open">
      <rect x="97" y="114" width="14" height="14" fill="#e0f2fe"/>
      <rect x="131" y="114" width="14" height="14" fill="#e0f2fe"/>
      <rect x="101" y="118" width="8" height="8" fill="#00f5d4"/>
      <rect x="135" y="118" width="8" height="8" fill="#00f5d4"/>
      <rect x="101" y="118" width="3" height="3" fill="#ffffff"/>
      <rect x="135" y="118" width="3" height="3" fill="#ffffff"/>
    </g>

    <g class="eyes-closed">
      <rect x="97" y="121" width="14" height="4" fill="#22d3ee"/>
      <rect x="131" y="121" width="14" height="4" fill="#22d3ee"/>
    </g>

    <rect x="119" y="128" width="4" height="4" fill="#38bdf8"/>
  </g>

  <text x="121" y="201" text-anchor="middle" class="mono" font-size="11" font-weight="600" fill="#cbd5e1">GEMINI-CAT · #{USERNAME.upper()}</text>

  <g transform="translate(242, 48)">
    <text x="0" y="18" class="mono" font-size="17" font-weight="700" fill="#e0f2fe">LV.{pet["level"]:02d}</text>
    <text x="64" y="18" class="mono" font-size="13" fill="#94a3b8">CYBER COMPANION</text>

    <rect x="364" y="2" width="134" height="22" rx="11" fill="#082f49" stroke="{pet["mood_badge"]}" stroke-width="1"/>
    <circle cx="378" cy="13" r="3.5" fill="{pet["mood_badge"]}" class="pulse-dot"/>
    <text x="388" y="17" class="mono" font-size="10.5" font-weight="600" fill="#e0f2fe">{pet["mood_label"]}</text>

    <text x="0" y="45" class="mono" font-size="11" fill="#94a3b8">EXP PROGRESS</text>
    <text x="498" y="45" text-anchor="end" class="mono" font-size="11" fill="#22d3ee">{pet["xp_total"]} XP ({pet["exp_pct"]}%)</text>
    <rect x="0" y="53" width="498" height="10" rx="5" fill="#0f172a" stroke="#164e63" stroke-width="1"/>
    <rect x="2" y="55" width="{max(16, int(round(494 * pet["exp_pct"] / 100)))}" height="6" rx="3" fill="url(#cyanBar)"/>

    <g transform="translate(0, 76)">
      <rect x="0" y="0" width="158" height="44" rx="8" fill="#040914" stroke="#164e63" stroke-width="1"/>
      <text x="12" y="17" class="mono" font-size="10" fill="#64748b">CONTRIBUTIONS (1Y)</text>
      <text x="12" y="35" class="mono" font-size="16" font-weight="700" fill="#00f5d4">{stats["total_contributions"]}</text>

      <rect x="170" y="0" width="158" height="44" rx="8" fill="#040914" stroke="#164e63" stroke-width="1"/>
      <text x="182" y="17" class="mono" font-size="10" fill="#64748b">LAST 7 DAYS</text>
      <text x="182" y="35" class="mono" font-size="16" font-weight="700" fill="#22d3ee">+{stats["week_contributions"]}</text>

      <rect x="340" y="0" width="158" height="44" rx="8" fill="#040914" stroke="#164e63" stroke-width="1"/>
      <text x="352" y="17" class="mono" font-size="10" fill="#64748b">ACTIVE STREAK</text>
      <text x="352" y="35" class="mono" font-size="16" font-weight="700" fill="#38bdf8">{stats["streak_days"]} DAYS</text>
    </g>

    <rect x="0" y="130" width="498" height="32" rx="8" fill="#040914" stroke="#164e63" stroke-width="1"/>
    <text x="12" y="150" class="mono" font-size="11.5" fill="#cbd5e1"><tspan fill="#00f5d4">&gt;_</tspan> {pet["dialogue"]}<tspan fill="#22d3ee" class="cursor-blink"> _</tspan></text>
  </g>
</svg>
"""


def main() -> None:
    stats = fetch_github_stats(USERNAME, TOKEN)
    pet = compute_pet_state(stats)
    svg = render_svg(stats, pet)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(svg, encoding="utf-8")
    print(f"Generated {OUTPUT_PATH} | LV.{pet['level']} | {pet['mood_code']} | {stats}")


if __name__ == "__main__":
    main()
