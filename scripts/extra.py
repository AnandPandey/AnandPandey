"""Animated header, contribution snake, streaks and project cards. Run by .github/workflows/profile.yml."""
import json, os, re, urllib.request
from datetime import date, datetime
import base64
import build
from build import BG, LINE, TEXT, MUTED, VIOLET, CYAN, AMBER, PINK, text, esc, save

RAW = "https://raw.githubusercontent.com/AnandPandey/AnandPandey/output/"
GH = "https://github.com/AnandPandey/"
# name, repo (None if private), live site, description. Tag any other repo with the topic "featured" to add it.
FEATURED = [
    ("POSH Learn", None, "https://app.poshlearn.in/", "AI-assisted POSH training and compliance for organizations in India"),
    ("CodeForge", "CodeForge", "https://codeforge-coding.vercel.app/", "Solve, write and run code in multiple languages"),
    ("MergeReady", "mergeready", "https://mergeready.onrender.com/", "Shows what open pull requests are still missing"),
    ("Weather Insights", "Weather-Insights", "https://weather-insights-cpsm.onrender.com/", "Real-time weather, predictions and air quality"),
    ("FinTrack", "Fin--Track", "https://fin-track-dyb4.onrender.com/", "Expense tracking with charts and reports"),
    ("CalcInterpreter", "Calc-Interpreter", "https://calc-interpreter.onrender.com/", "Lexing, parsing and evaluating expressions"),
    ("Nexus", "Nexus-Custom-Search-Engine", "https://nexus-search-vl6s.onrender.com/", "Search engine built from scratch: crawler, index, ranking and search by meaning")]

QUERY = """query($u:String!){user(login:$u){repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false,orderBy:{field:CREATED_AT,direction:DESC}){
 nodes{name description homepageUrl pushedAt stargazerCount primaryLanguage{name color} repositoryTopics(first:10){nodes{topic{name}}}}}}}"""

def repos():
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"u": build.USER}}).encode(),
        headers={"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": build.USER})
    return json.load(urllib.request.urlopen(req, timeout=60))["data"]["user"]["repositories"]["nodes"]

def public_calendar(user):
    """Return (total, [(date, count)]) exactly as a visitor sees the profile calendar."""
    try:
        req = urllib.request.Request(f"https://github.com/users/{build.USER}/contributions", headers={"User-Agent": "Mozilla/5.0"})
        page = urllib.request.urlopen(req, timeout=60).read().decode()
        ids = {}
        for tag in re.findall(r"<td[^>]*data-date=[^>]*>", page):
            ids[re.search(r'id="([^"]+)"', tag).group(1)] = re.search(r'data-date="([^"]+)"', tag).group(1)
        days = {}
        for ref, tip in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', page):
            if ref in ids:
                n = re.match(r"\s*([\d,]+) contribution", tip)
                days[ids[ref]] = int(n.group(1).replace(",", "")) if n else 0
        assert len(days) > 300
        return sum(days.values()), sorted(days.items())
    except Exception as error:
        print("Public calendar unavailable, using the API:", error)
        cal = user["contributionsCollection"]["contributionCalendar"]
        days = [(d.get("date", ""), d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]]
        return cal["totalContributions"], days

def streaks(days):
    best = run = 0
    for _, n in days:
        run = run + 1 if n else 0
        best = max(best, run)
    now = 0
    for i, (_, n) in enumerate(reversed(days)):
        if n:
            now += 1
        elif i:          # an empty "today" does not break the streak yet
            break
    return now, best

def hero(user):
    try:
        raw = urllib.request.urlopen(user["avatarUrl"], timeout=30)
        photo = f"data:{raw.headers.get_content_type()};base64," + base64.b64encode(raw.read()).decode()
    except Exception:
        photo = ""
    roles = ["Building PoshLearn and AI-driven automation", "Ex-SWE Intern at Beans.ai",
             "Project Admin, Winter of Code Social 2026", "Looking for SWE internships and SDE roles"]
    css = (".r{opacity:0;animation:r 12s infinite}@keyframes r{0%{opacity:0;transform:translateY(12px)}"
           "4%,22%{opacity:1;transform:translateY(0)}26%,100%{opacity:0;transform:translateY(-12px)}}"
           ".h{transform-box:fill-box;transform-origin:70% 80%;animation:w 2.4s infinite}"
           "@keyframes w{0%,60%,100%{transform:rotate(0)}10%,30%{transform:rotate(18deg)}20%,40%{transform:rotate(-8deg)}}"
           ".a{animation:a 11s ease-in-out infinite alternate}@keyframes a{to{transform:translate(90px,36px)}}")
    b = "<defs><clipPath id='box'><rect x='2' y='2' width='896' height='296' rx='17'/></clipPath><clipPath id='c'><circle cx='735' cy='150' r='82'/></clipPath>"
    for i, c in enumerate((VIOLET, CYAN, PINK)):
        b += f"<radialGradient id='g{i}'><stop offset='0' stop-color='{c}' stop-opacity='.42'/><stop offset='1' stop-color='{c}' stop-opacity='0'/></radialGradient>"
    b += (f"<linearGradient id='n' gradientUnits='userSpaceOnUse' x1='0' y1='0' x2='420' y2='0' spreadMethod='reflect'>"
          f"<stop offset='0' stop-color='{TEXT}'/><stop offset='.5' stop-color='{CYAN}'/><stop offset='1' stop-color='{VIOLET}'/>"
          f"<animateTransform attributeName='gradientTransform' type='translate' from='0 0' to='840 0' dur='7s' repeatCount='indefinite'/></linearGradient></defs>")
    b += "<g clip-path='url(#box)'>"
    for i, (x, y, r) in enumerate(((120, 30, 260), (470, 300, 240), (780, 40, 220))):
        b += f"<circle class='a' style='animation-delay:{-i*4}s' cx='{x}' cy='{y}' r='{r}' fill='url(#g{i})'/>"
    b += "</g>"
    b += text(48, 80, "Hii! <tspan>👋</tspan>", 24, CYAN, 600, "class='h'")
    b += text(48, 138, "I’m Anand Kumar Pandey", 44, "url(#n)", 800)
    b += text(48, 174, "B.Tech Computer Science, Sitare University and SRMU", 17, MUTED)
    for i, r in enumerate(roles):
        b += f"<g class='r' style='animation-delay:{i*3}s'>" + text(48, 230, esc(r), 22, "#b9afff", 700) + "</g>"
    ring = "M735 40a110 110 0 1 1 -.1 0z"
    b += f"<path d='{ring}' fill='none' stroke='{VIOLET}' stroke-width='1.5' stroke-dasharray='4 9'/><circle cx='735' cy='150' r='86' fill='{CYAN}'/>"
    if photo:
        b += f"<image href='{photo}' x='653' y='68' width='164' height='164' clip-path='url(#c)' preserveAspectRatio='xMidYMid slice'/>"
    for i, (label, c) in enumerate((("Java", AMBER), ("Python", CYAN), ("JavaScript", "#f1e05a"), ("Spring Boot", "#7ee787"), ("Next.js", PINK))):
        w = len(label) * 7 + 18
        b += (f"<g><rect x='{-w/2}' y='-12' width='{w}' height='24' rx='12' fill='{BG}' stroke='{c}'/>"
              + text(0, 4, label, 12, c, 700, "text-anchor='middle'")
              + f"<animateMotion path='{ring}' dur='20s' begin='-{i*4}s' repeatCount='indefinite'/></g>")
    save("hero", 900, 300, b, css)

def snake(total, days):
    start = date.fromisoformat(days[0][0]).isoweekday() % 7
    cells = [(divmod(i + start, 7), n) for i, (_, n) in enumerate(days)]
    peak = max((n for _, n in days), default=0) or 1
    weeks = cells[-1][0][0] + 1
    step = 844 / weeks
    b = text(28, 34, "A year of contributions", 16, TEXT, 700) + text(872, 34, f"{total:,} in the last 12 months", 12, MUTED, 400, "text-anchor='end'")
    for (w, d), n in cells:
        fill = CYAN if n else "#1b2340"
        alpha = .35 + .65 * min(1, (n / peak) ** .5) if n else 1
        b += f"<rect class='d' style='animation-delay:{w*.03:.2f}s' x='{28+w*step:.1f}' y='{52+d*15}' width='12' height='12' rx='3' fill='{fill}' fill-opacity='{alpha:.2f}'/>"
    points = []
    for w in range(weeks):
        x = 34 + w * step
        points += [(x, 58), (x, 148)] if w % 2 == 0 else [(x, 148), (x, 58)]
    path = "M" + " L".join(f"{x:.1f} {y}" for x, y in points)
    for i in range(14, -1, -1):
        b += (f"<circle r='{7-i*.3:.1f}' fill='{PINK if i == 0 else VIOLET}' fill-opacity='{1-i*.055:.2f}'>"
              f"<animateMotion path='{path}' dur='45s' begin='{i*.075-45:.3f}s' repeatCount='indefinite'/></circle>")
    save("pulse", 900, 176, b, ".d{opacity:0;animation:d .6s forwards}@keyframes d{to{opacity:1}}")

def streak(days):
    now, best = streaks(days)
    top_day, top = max(days, key=lambda d: d[1])
    items = [(now, "day current streak", AMBER), (best, "day longest streak", PINK),
             (sum(1 for _, n in days if n), "active days this year", CYAN),
             (top, "best day, " + date.fromisoformat(top_day).strftime("%d %b %Y"), VIOLET)]
    b = ""
    for i, (n, label, c) in enumerate(items):
        x = 130 + i * 213
        b += f"<circle cx='{x}' cy='62' r='40' fill='none' stroke='{LINE}' stroke-width='6'/>"
        b += f"<circle class='o' style='animation-delay:{i*.2}s' cx='{x}' cy='62' r='40' fill='none' stroke='{c}' stroke-width='6' stroke-linecap='round' stroke-dasharray='251' transform='rotate(-90 {x} 62)'/>"
        b += text(x, 71, str(n), 26, TEXT, 800, "text-anchor='middle'") + text(x, 128, label, 13, MUTED, 400, "text-anchor='middle'")
    save("streak", 900, 148, b, ".o{animation:o 1.6s ease-out backwards}@keyframes o{from{stroke-dashoffset:251}}")

def wrap(s, width=52):
    lines = [""]
    for word in s.split():
        if len(lines[-1]) + len(word) + 1 > width and lines[-1]:
            lines.append("")
        lines[-1] = (lines[-1] + " " + word).strip()
    if len(lines) > 2:
        lines = [lines[0], lines[1][:width - 1] + "…"]
    return lines

def card(slug, name, desc, repo, online, i):
    color = (CYAN, VIOLET, AMBER, PINK)[i % 4]
    b = (f"<defs><linearGradient id='s' x1='0' x2='1'><stop offset='0' stop-color='{color}' stop-opacity='0'/>"
         f"<stop offset='.5' stop-color='{color}'/><stop offset='1' stop-color='{color}' stop-opacity='0'/></linearGradient></defs>")
    b += f"<rect class='l' x='20' y='1' width='150' height='3' fill='url(#s)'/>"
    b += text(24, 46, esc(name, 30), 22, TEXT, 800)
    for j, line in enumerate(wrap(desc)):
        b += text(24, 78 + j * 21, esc(line), 14, MUTED)
    if online is not None:
        b += f"<circle class='p' cx='368' cy='38' r='5' fill='{CYAN if online else AMBER}'/>"
        b += text(380, 43, "online" if online else "asleep", 12, MUTED)
    if repo:
        lang = repo["primaryLanguage"] or {"name": "Code", "color": MUTED}
        when = datetime.fromisoformat(repo["pushedAt"].replace("Z", "+00:00")).strftime("%d %b %Y")
        b += f"<circle cx='30' cy='139' r='6' fill='{lang['color'] or MUTED}'/>" + text(44, 144, esc(lang["name"]), 13)
        b += text(420, 144, f"★ {repo['stargazerCount']}   updated {when}", 12, MUTED, 400, "text-anchor='end'")
    else:
        b += text(24, 144, "Live product", 13, color, 700)
    save(slug, 440, 165, b, ".l{animation:l 4s ease-in-out infinite alternate}@keyframes l{to{transform:translateX(250px)}}.p{animation:p 1.6s infinite}@keyframes p{50%{opacity:.25}}")

def projects(all_repos):
    by_name = {r["name"]: r for r in all_repos}
    items = list(FEATURED)
    listed = {f[1] for f in FEATURED} | {build.USER, build.USER + ".github.io"}
    for r in all_repos:
        topics = {t["topic"]["name"] for t in r["repositoryTopics"]["nodes"]}
        if "featured" in topics and r["name"] not in listed:
            items.append((r["name"], r["name"], r["homepageUrl"] or "", r["description"] or ""))
            listed.add(r["name"])
    cells, sources = [], []
    for i, (name, repo, live, desc) in enumerate(items):
        slug = "p-" + re.sub(r"\W+", "-", name.lower())
        card(slug, name, desc, by_name.get(repo), build.up(live) if live else None, i)
        cells.append(f'<a href="{live or GH + repo}"><img src="{RAW}{slug}.svg" width="49%" alt="{esc(name)}: {esc(desc)}"></a>')
        if repo:
            sources.append(f"[{name}]({GH}{repo})")
    out = ["### Projects", "", "Click a card to open the live site.", "", '<p align="center">', *cells, "</p>", "",
           "**Source code:** " + " · ".join(sources), ""]
    newest = [r for r in all_repos if r["name"] not in listed][:4]
    if newest:
        out += ["**Newest repositories**", ""]
        for r in newest:
            about = f": {r['description']}" if r["description"] else ""
            out.append(f"- [{r['name']}]({GH}{r['name']}){about}")
        out.append("")
    return "\n".join(out)

def readme(section):
    start, end = "<!--auto:start-->", "<!--auto:end-->"
    old = open("README.md", encoding="utf-8").read()
    block = f"{start}\n{section}\n{end}\n\n"
    if start in old:
        new = re.sub(f"{start}.*?{end}\n*", lambda m: block, old, flags=re.S)
    else:            # first run: replace the old hand-written projects table and status card
        new = re.sub(r"### Projects.*?(?=### Tech stack)", lambda m: block, old, flags=re.S)
    if "output/streak.svg" not in new:
        new = new.replace('<p align="center"><img src="' + RAW + 'pulse.svg"',
                          f'<p align="center"><img src="{RAW}streak.svg" width="100%" alt="Contribution streaks"></p>\n<p align="center"><img src="{RAW}pulse.svg"')
    new = new.replace("about every six hours", "every hour")
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(new)

if __name__ == "__main__":
    os.makedirs(build.OUT, exist_ok=True)
    user = build.fetch()
    total, days = public_calendar(user)
    user["contributionsCollection"]["contributionCalendar"]["totalContributions"] = total
    hero(user); snake(total, days); streak(days)
    build.stats(user); build.activity(user)
    path = f"{build.OUT}/stats.svg"
    svg = open(path, encoding="utf-8").read().replace("contributions this year", "contributions, 12 months").replace("pull requests merged", "public pull requests merged")
    open(path, "w", encoding="utf-8").write(svg)
    readme(projects(repos()))
