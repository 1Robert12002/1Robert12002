"""Builds the neofetch-style profile card (dark_mode.svg and light_mode.svg).

Edit PROFILE below to change the text. The GitHub Action in .github/workflows
runs this script every day and on every push, so the stats stay up to date.
Run it locally with:  python generate.py   (set GITHUB_TOKEN for live stats)

To add a contact line, add an entry under ("section", "Contact"), for example:
    ("kv", "LinkedIn", "your-handle"),
"""
import datetime as dt
import html
import json
import os
import urllib.request

USER = "1Robert12002"
WIDTH = 58  # characters in the info column

PROFILE = [
    ("title", "robert@canciu"),
    ("kv", "OS", "Windows"),
    ("kv", "Uptime", "{uptime}"),
    ("kv", "Host", '"Lucian Blaga" University of Sibiu'),
    ("kv", "Kernel", "MSc, Advanced Computing Systems"),
    ("kv", "IDE", "IntelliJ IDEA, Visual Studio, VS Code"),
    ("blank",),
    ("kv", "Languages.Programming", "Python, C++, Java, C#, JS"),
    ("kv", "Languages.Computer", "HTML, CSS, GLSL, Batch"),
    ("kv", "Languages.Real", "English, Romanian, German"),
    ("blank",),
    ("kv", "Interests.Software", "AI, Compression, 3D Graphics"),
    ("kv", "Projects.Featured", "LZ77 Steganography, Solar System"),
    ("blank",),
    ("section", "Contact"),
    ("kv", "GitHub", USER),
    ("kv", "Email", "robertcanciu4@gmail.com"),
    ("kv", "Location", "Sibiu, Romania"),
    ("blank",),
    ("section", "GitHub Stats"),
    ("pair", ("Repos", "{repos} "), ("Followers", "{followers}")),
    ("pair", ("Commits", "{commits}"), ("Contributions (1y)", "{contrib}")),
]

# Original ASCII art: a ringed planet with a moon, rendered from a 3D model (not traced from any image)
ART = [
    "",
    "    .                           .",
    "               .                    ..:",
    "                       .           :=%#.",
    "                                    .:-",
    "",
    "  :=**#########**++****+=-:    :",
    ".#%##******###*#%########**+-",
    "=%##+**%%*-:.+#%%%@@@%%#**+=-:.:",
    ".###+*#%+   +@@@@@%##****+++=-.-#*=.",
    " .*##+*##: .############**+=-:. -+*#*=.",
    "   :*#***#*=*##%%%%##**+==--:... ..:=*#*:",
    "     .=*#**#####***+++++==-:....   ...=##*.",
    "        .=*#**###**++++=-::.       :-=*+###.",
    "            -+*##*###**+=::.....:-+%%**=##%+",
    "               .:=+**#***###*#####*****##%#:",
    "                     .:-=++**##########*+-",
    "    .   .                        ..",
    "                   .     .   .",
    "    .",
    "                                        .",
    "           .",
]

THEMES = {
    "dark": dict(bg="#161b22", border="#30363d", text="#c9d1d9", key="#ffa657",
                 value="#a5d6ff", dots="#616e7f", art="#c9d1d9"),
    "light": dict(bg="#f6f8fa", border="#d0d7de", text="#24292f", key="#953800",
                  value="#0a3069", dots="#c2cfde", art="#24292f"),
}


# ---------------------------------------------------------------- stats
def api(url, token, data=None):
    req = urllib.request.Request(url, data=data, headers={"Accept": "application/vnd.github+json", "User-Agent": USER})
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def fetch_stats():
    token = os.environ.get("GITHUB_TOKEN")
    cache_file = "stats.json"
    stats = {"repos": "-", "stars": "-", "followers": "-", "commits": "-", "contrib": "-", "created": None}
    if os.path.exists(cache_file):
        stats.update(json.load(open(cache_file)))
    try:
        user = api(f"https://api.github.com/users/{USER}", token)
        stats["followers"] = user["followers"]
        stats["created"] = user["created_at"]
        repos = api(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner", token)
        own = [r for r in repos if not r["fork"]]
        stats["repos"] = len(own)
        stats["stars"] = sum(r["stargazers_count"] for r in own)
        found = api(f"https://api.github.com/search/commits?q=author:{USER}&per_page=1", token)
        stats["commits"] = found["total_count"]
        if token:
            q = {"query": f'{{ user(login: "{USER}") {{ contributionsCollection {{ contributionCalendar {{ totalContributions }} }} }} }}'}
            res = api("https://api.github.com/graphql", token, data=json.dumps(q).encode())
            stats["contrib"] = res["data"]["user"]["contributionsCollection"]["contributionCalendar"]["totalContributions"]
        json.dump(stats, open(cache_file, "w"), indent=1)
    except Exception as e:  # keep the last good numbers if the API is unreachable
        print("stats fetch failed, using cached values:", e)
    return stats


def uptime(created):
    """Time since the GitHub account was created, as 'X years, Y months, Z days'."""
    if not created:
        return "-"
    start = dt.date.fromisoformat(created[:10])
    today = dt.date.today()
    months = (today.year - start.year) * 12 + today.month - start.month
    if today.day < start.day:
        months -= 1
    m_index = start.month - 1 + months
    anchor = dt.date(start.year + m_index // 12, m_index % 12 + 1, min(start.day, 28))
    days = (today - anchor).days
    y, m = divmod(months, 12)
    plural = lambda n, w: f"{n} {w}{'' if n == 1 else 's'}"
    return f"{plural(y, 'year')}, {plural(m, 'month')}, {plural(days, 'day')}"


# ---------------------------------------------------------------- svg
def tspan(text, cls):
    return f'<tspan class="{cls}">{html.escape(text)}</tspan>'


def leader(key, value, width):
    """'. Key: ...... value' padded to exactly `width` characters."""
    dots = max(width - len(key) - len(value) - 5, 1)
    return tspan(". ", "dots") + tspan(key, "key") + ":" + tspan(" " + "." * dots + " ", "dots") + tspan(value, "value")


def rule(label, width):
    return tspan(" -" + "—" * (width - len(label) - 5) + "-—-", "dots")


def build_lines(fields):
    out = []
    for item in PROFILE:
        kind = item[0]
        if kind == "title":
            out.append(html.escape(item[1]) + rule(item[1], WIDTH))
        elif kind == "section":
            out.append("- " + html.escape(item[1]) + rule(item[1], WIDTH - 2))
        elif kind == "blank":
            out.append(tspan(".", "dots"))
        elif kind == "kv":
            out.append(leader(item[1], item[2].format(**fields), WIDTH))
        elif kind == "pair":
            (k1, v1), (k2, v2) = item[1], item[2]
            v1, v2 = v1.format(**fields), v2.format(**fields)
            left_w = WIDTH // 2
            right_dots = max(WIDTH - left_w - 6 - len(k2) - len(v2), 1)   # " | Key: ... value" fills the rest
            out.append(leader(k1, v1, left_w) + " | " + tspan(k2, "key") + ":"
                       + tspan(" " + "." * right_dots + " ", "dots") + tspan(v2, "value"))
    return out


def svg(theme, lines):
    t = THEMES[theme]
    fs, lh, cw = 16, 20, 9.6
    art_cols = max(len(a) for a in ART)
    info_x = 20 + (art_cols + 3) * cw
    width = int(info_x + (WIDTH + 1) * cw + 20)
    rows = max(len(ART), len(lines))
    height = 30 + rows * lh + 6
    art_top = 30 + (rows - len(ART)) * lh // 2
    info_top = 30 + (rows - len(lines)) * lh // 2
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" font-family="ConsolasFallback,Consolas,\'Courier New\',monospace" width="{width}px" height="{height}px" font-size="{fs}px">',
        "<style>",
        "@font-face{src:local('Consolas'),local('Consolas Bold');font-family:'ConsolasFallback';font-display:swap;-webkit-size-adjust:109%;size-adjust:109%;}",
        f".key{{fill:{t['key']}}} .value{{fill:{t['value']}}} .dots{{fill:{t['dots']}}} text,tspan{{white-space:pre}}",
        "</style>",
        f'<rect width="{width}px" height="{height}px" fill="{t["bg"]}" rx="15"/>',
        f'<rect x="0.5" y="0.5" width="{width-1}px" height="{height-1}px" fill="none" stroke="{t["border"]}" rx="15"/>',
        f'<text x="20" y="{art_top}" fill="{t["art"]}" class="ascii">',
    ]
    for i, a in enumerate(ART):
        parts.append(f'<tspan x="20" y="{art_top + i * lh}">{html.escape(a)}</tspan>')
    parts.append("</text>")
    parts.append(f'<text x="{info_x:.0f}" y="{info_top}" fill="{t["text"]}">')
    for i, l in enumerate(lines):
        parts.append(f'<tspan x="{info_x:.0f}" y="{info_top + i * lh}">{l}</tspan>')
    parts.append("</text></svg>")
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    s = fetch_stats()
    fields = dict(uptime=uptime(s.get("created")), repos=s["repos"], stars=s["stars"],
                  followers=s["followers"], commits=s["commits"], contrib=s["contrib"])
    lines = build_lines(fields)
    for theme in THEMES:
        open(f"{theme}_mode.svg", "w", encoding="utf-8").write(svg(theme, lines))
    print("wrote dark_mode.svg and light_mode.svg", fields)
