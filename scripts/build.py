#!/usr/bin/env python3
"""Builds the profile SVGs into dist/.  Use --sample to preview without a token."""
import json, os, random, re, sys, time, urllib.error, urllib.request
from html import escape

USER = os.environ.get("GH_USERNAME", "upadhyay1302")
TOKEN = os.environ.get("GH_TOKEN", "")
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
SANS = "-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif"
SERIF = "Iowan Old Style,Palatino Linotype,Palatino,Georgia,serif"
BG, EDGE, TEXT, MUTED = "none", "#30363d", "#8b949e", "#7d8590"
BLUE = "#4493e0"
PEACH, PINK, LILAC, MINT = BLUE, BLUE, "#79c0ff", "#3fb950"

def text(x, y, s, size=13, fill=TEXT, font=SANS, extra=""):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{fill}" {extra}>{escape(str(s))}</text>'

def card(x, y, w, h):
    return f'<rect x="{x+.5}" y="{y+.5}" width="{w-1}" height="{h-1}" rx="14" fill="{BG}" stroke="{EDGE}"/>'

def svg(w, h, body, label):
    stops = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in ((0, PEACH), (.5, PINK), (1, LILAC)))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">'
            f'<defs><linearGradient id="g">{stops}</linearGradient></defs>{body}</svg>')

FONT = {"H": "10001 10001 10001 11111 10001 10001 10001", "A": "01110 10001 10001 11111 10001 10001 10001",
        "S": "01111 10000 10000 01110 00001 00001 11110", "U": "10001 10001 10001 10001 10001 10001 01110",
        "P": "11110 10001 10001 11110 10000 10000 10000", "D": "11110 10001 10001 10001 10001 10001 11110",
        "Y": "10001 10001 01010 00100 00100 00100 00100", "M": "10001 11011 10101 10101 10001 10001 10001",
        "N": "10001 11001 10101 10011 10001 10001 10001", "K": "10001 10010 10100 11000 10100 10010 10001"}

def banner():
    """The name, written on a contribution graph."""
    r = random.Random(7)
    lit, col = set(), 0
    for ch in "MAYANK UPADHYAY":
        if ch == " ":
            col += 3
            continue
        for y, line in enumerate(FONT[ch].split()):
            lit.update((col + x, y + 2) for x, bit in enumerate(line) if bit == "1")
        col += 6
    cols, pitch = col + 3, 10
    width = cols * pitch + 60
    left = (width - cols * pitch) / 2 + 1
    b = ['<style>'
         f'.sn{{animation:go 9s linear infinite}}@keyframes go{{from{{transform:translateX(-60px)}}to{{transform:translateX({width}px)}}}}'
         '@media(prefers-reduced-motion:reduce){.sn{animation:none}}</style>',
         card(0, 0, width, 200).replace('fill="none"', 'fill="#0d1117"')]
    for x in range(cols):
        for y in range(11):
            on = (x - 2, y) in lit
            fill = r.choice(("#26a641", "#39d353", "#39d353")) if on else "#161b22"
            b.append(f'<rect x="{left+x*pitch:.0f}" y="{24+y*pitch}" width="8" height="8" rx="2" fill="{fill}"/>')
    b.append('<g class="sn">' + "".join(f'<rect x="{i*10}" y="124" width="8" height="8" rx="3" fill="purple"/>' for i in range(5)) + '</g>')
    b.append(text(width / 2, 168, "Full-stack developer", 16, "#e6edf3", extra='text-anchor="middle"'))
    b.append(text(width / 2, 188, "Software engineering student at the University of Waterloo", 12, MUTED, extra='text-anchor="middle"'))
    return svg(width, 224, "".join(b), "Mayank Upadhyay, full-stack developer and software engineering student")

def terminal():
    b = [card(0, 0, 530, 440), f'<path d="M1 40H529" stroke="{EDGE}"/>']
    b += [f'<circle cx="{22+i*18}" cy="21" r="5.5" fill="{c}"/>' for i, c in enumerate(("#ff6b81", "#ffd479", MINT))]
    b.append(text(265, 25, "mayank@github: ~", 12, MUTED, MONO, 'text-anchor="middle"'))
    # ("$", command), ("", output), (key, value) or None for a blank line
    rows = [("$", "whoami"), ("", "Mayank Upadhyay, Software Engineering @ Waterloo"), ("", "Building full-stack apps and backend tooling"), None,
            ("$", "cat stack.yml"), ("code", "Go, C++, TypeScript, Python"), ("more", "C#, JavaScript, SQL, Bash"),
            ("web", "Next.js, React, React Native"), ("server", "Node.js, .NET"), ("styling", "Tailwind CSS"),
            ("data", "SQL, Cosmos DB"), ("ml", "PyTorch, TensorFlow, scikit-learn"), ("cloud", "Azure, Vercel, Render"),
            ("tools", "Git, Docker, GitHub Actions"), None,
            ("$", "./goals.sh"), ("", "→ ship production-ready projects"), ("", "→ land a full-time SWE role")]
    y = 66
    for row in rows:
        if row:
            k, v = row
            if k == "$":
                line = text(22, y, "$", 13, MINT, MONO) + text(40, y, v, 13, TEXT, MONO)
            elif k == "":
                line = text(22, y, v, 13, MUTED, MONO)
            else:
                line = text(22, y, k, 13, PINK, MONO) + text(100, y, v, 13, "#8b949e", MONO)
            b.append(line)
        y += 19
    b.append(text(22, y + 2, "$", 13, MINT, MONO) + f'<rect class="cur" x="40" y="{y-9}" width="8" height="14" fill="{TEXT}"/>')
    return "".join(b)

def safe_color(value):
    return value if isinstance(value, str) and re.fullmatch(r"#[0-9a-fA-F]{3,8}", value) else "#8b949e"

def stats_cards(d):
    title = 'font-weight="600"'
    b = [card(542, 0, 358, 214), text(564, 32, "Mayank Upadhyay's GitHub Statistics", 15, BLUE, extra=title)]
    icons = ("M8 1.5l2 4.2 4.5.6-3.3 3.1.8 4.6-4-2.2-4 2.2.8-4.6L1.5 6.3 6 5.700z",  # star
             "M4 2v3q0 2 4 3q4-1 4-3V2M8 8v6",  # fork
             "M3 14V2h10v8M8 15V7M5.5 9.500L8 7l2.5 2.500",  # contributions
             "M8 2v8M4 6h8M4 14h8",  # plus-minus
             "M1 8q7-9 14 0q-7 9-14 0zM6 8a2 2 0 1 0 4 0a2 2 0 1 0-4 0",  # eye
             "M3 14V2h10v12H3M3 11h10")  # repo
    for i, ((name, val), icon) in enumerate(zip(d["stats"], icons)):
        y = 66 + i * 26
        b.append(f'<path transform="translate(564 {y-12})" d="{icon}" fill="none" stroke="{MUTED}" stroke-width="1.3"/>'
                 + text(588, y, name, 12.5, TEXT, extra=title) + text(878, y, f"{int(val):,}", 12.5, extra='text-anchor="end"'))
    b += [card(542, 226, 358, 214), text(564, 258, "Most Used Languages", 15, BLUE, extra=title)]
    total = sum(v for _, v, _ in d["langs"]) or 1
    shown = d["langs"][:10]
    x = 564.0
    b.append('<clipPath id="bar"><rect x="564" y="274" width="314" height="8" rx="4"/></clipPath><g clip-path="url(#bar)">')
    for n, v, c in shown:
        w = 314 * v / total
        b.append(f'<rect x="{x:.1f}" y="274" width="{w:.1f}" height="8" fill="{safe_color(c)}"/>')
        x += w
    b.append("</g>")
    for i, (n, v, c) in enumerate(shown):
        x, y = 564 + (i % 2) * 160, 310 + (i // 2) * 27
        b.append(f'<circle cx="{x+5}" cy="{y-4}" r="4.5" fill="{safe_color(c)}"/>' + text(x+16, y, f"{n[:16]} {100*v/total:.2f}%", 11.5))
    return "".join(b)

def dashboard(d):
    style = ('<style>.cur{animation:k 1.1s steps(1) infinite}@keyframes k{50%{opacity:0}}'
             '@media(prefers-reduced-motion:reduce){.cur{animation:none}}</style>')
    summary = ", ".join(f"{n}: {v}" for n, v in d["stats"])
    return svg(900, 452, style + terminal() + stats_cards(d), "About Mayank and GitHub stats. " + summary)

def api(url, body=None):
    headers = {"Authorization": "bearer " + TOKEN, "User-Agent": "profile-readme",
               "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    if body is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, json.dumps(body).encode() if body is not None else None, headers)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, json.loads(r.read() or "null")

def gql(query, **v):
    try:
        res = api("https://api.github.com/graphql", {"query": query, "variables": v})[1]
    except urllib.error.HTTPError as err:
        if err.code in (401, 403):
            sys.exit(f"GitHub rejected the token (HTTP {err.code}). Check the GH_TOKEN value.")
        raise
    if "errors" in res:
        sys.exit(f"GitHub API error: {res['errors']}")
    return res["data"]["user"]

QUERY = """query($u:String!){user(login:$u){
 contributionsCollection{contributionYears}
 repositoriesContributedTo(includeUserRepositories:true,contributionTypes:[COMMIT,PULL_REQUEST,ISSUE,REPOSITORY]){totalCount}
 repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){nodes{nameWithOwner stargazerCount forkCount
  languages(first:10){edges{size node{name color}}}}}}}"""
YEAR = """query($u:String!,$a:DateTime!,$b:DateTime!){user(login:$u){
 contributionsCollection(from:$a,to:$b){contributionCalendar{totalContributions}}}}"""

def fetch():
    if not TOKEN:
        sys.exit("GH_TOKEN is not set. Set it, or run with --sample to preview with fake data.")
    u = gql(QUERY, u=USER)
    repos = u["repositories"]["nodes"]
    total = sum(gql(YEAR, u=USER, a=f"{y}-01-01T00:00:00Z", b=f"{y}-12-31T23:59:59Z")
                ["contributionsCollection"]["contributionCalendar"]["totalContributions"]
                for y in u["contributionsCollection"]["contributionYears"])
    lines = views = 0
    langs = {}
    for repo in repos:
        for e in repo["languages"]["edges"]:
            n = e["node"]["name"]
            size, color = langs.get(n, (0, safe_color(e["node"]["color"])))
            langs[n] = (size + int(e["size"]), color)
        base = "https://api.github.com/repos/" + repo["nameWithOwner"]
        try:
            for _ in range(5):  # GitHub answers 202 for a while when it is still computing
                status, people = api(base + "/stats/contributors")
                if status != 202:
                    break
                time.sleep(3)
            for p in people if status == 200 and people else []:
                author = p.get("author") or {}
                if (author.get("login") or "").lower() == USER.lower():
                    lines += sum(int(w["a"]) + int(w["d"]) for w in p["weeks"])
        except (OSError, ValueError, TypeError, KeyError) as err:
            print("lines skipped:", repo["nameWithOwner"], err)
        try:
            views += int(api(base + "/traffic/views")[1]["count"])
        except (OSError, ValueError, TypeError, KeyError) as err:
            print("views skipped:", repo["nameWithOwner"], err)
    return {"stats": [("Stars", sum(int(r["stargazerCount"]) for r in repos)),
                      ("Forks", sum(int(r["forkCount"]) for r in repos)),
                      ("All-time contributions", total), ("Lines of code changed", lines),
                      ("Repository views (past two weeks)", views),
                      ("Repositories with contributions", int(u["repositoriesContributedTo"]["totalCount"]))],
            "langs": sorted(((n, v, c) for n, (v, c) in langs.items()), key=lambda t: -t[1])}

SAMPLE = {"stats": [("Stars", 8), ("Forks", 5), ("All-time contributions", 1224), ("Lines of code changed", 100850),
                    ("Repository views (past two weeks)", 14), ("Repositories with contributions", 24)],
          "langs": [("Python", 38, "#3572A5"), ("TypeScript", 24, "#3178c6"), ("JavaScript", 18, "#f1e05a"), ("Java", 9, "#b07219"),
                    ("C++", 7, "#f34b7d"), ("HTML", 4, "#e34c26"), ("Go", 3, "#00ADD8"), ("Haskell", 2, "#5e5086")]}

if __name__ == "__main__":
    data = SAMPLE if "--sample" in sys.argv else fetch()
    os.makedirs("dist", exist_ok=True)
    files = {"banner": banner(), "dashboard": dashboard(data)}
    for name, content in files.items():
        with open(f"dist/{name}.svg", "w", encoding="utf-8") as f:
            f.write(content)
    print("Wrote dist/banner.svg and dist/dashboard.svg")
