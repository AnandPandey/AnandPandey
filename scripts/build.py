"""Draws the animated cards on my GitHub profile. Run by .github/workflows/profile.yml."""
import base64, html, json, os, urllib.request
from datetime import datetime, timedelta, timezone

USER = "AnandPandey"
OUT = "dist"
SITES = [("POSH Learn", "https://app.poshlearn.in/"),
         ("CodeForge", "https://codeforge-coding.vercel.app/"),
         ("MergeReady", "https://mergeready.onrender.com/"),
         ("Weather Insights", "https://weather-insights-cpsm.onrender.com/"),
         ("FinTrack", "https://fin-track-dyb4.onrender.com/"),
         ("CalcInterpreter", "https://calc-interpreter.onrender.com/"),
         ("Portfolio", "https://anandpandey.github.io/")]
BG, LINE, TEXT, MUTED = "#0d1224", "#26304f", "#eef1ff", "#97a0c3"
VIOLET, CYAN, AMBER, PINK = "#8b7cff", "#3de0d0", "#ffb020", "#ff6b9a"
FONT = "font-family='Segoe UI,Helvetica,Arial,sans-serif'"

QUERY = """query($u:String!){user(login:$u){
 avatarUrl(size:240) followers{totalCount}
 pullRequests(states:MERGED){totalCount}
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}
 repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false,orderBy:{field:PUSHED_AT,direction:DESC}){
  totalCount nodes{name pushedAt stargazerCount
   defaultBranchRef{target{... on Commit{messageHeadline}}}
   languages(first:8,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}}}}"""

def fetch():
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
        headers={"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": USER})
    reply = json.load(urllib.request.urlopen(req, timeout=60))
    if reply.get("errors"):
        raise SystemExit(reply["errors"])
    return reply["data"]["user"]

def esc(s, limit=99):
    s = s if len(s) <= limit else s[:limit - 1] + "…"
    return html.escape(s)

def text(x, y, s, size=14, fill=TEXT, weight=400, extra=""):
    return f"<text x='{x}' y='{y}' font-size='{size}' font-weight='{weight}' fill='{fill}' {FONT} {extra}>{s}</text>"

def save(name, w, h, body, css=""):
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' viewBox='0 0 {w} {h}'>"
           f"<style>{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>"
           f"<rect x='1' y='1' width='{w-2}' height='{h-2}' rx='18' fill='{BG}' stroke='{LINE}'/>{body}</svg>")
    with open(f"{OUT}/{name}.svg", "w", encoding="utf-8") as f:
        f.write(svg)

def hero(user):
    try:
        raw = urllib.request.urlopen(user["avatarUrl"], timeout=30)
        photo = f"data:{raw.headers.get_content_type()};base64," + base64.b64encode(raw.read()).decode()
    except Exception:
        photo = ""
    roles = ["Building PoshLearn and AI-driven automation", "Ex-SWE Intern at Beans.ai",
             "Project Admin, Winter of Code Social 2026", "Looking for SWE internships and SDE roles"]
    css = (".r{opacity:0;animation:r 12s infinite}@keyframes r{0%{opacity:0;transform:translateY(10px)}"
           "4%,22%{opacity:1;transform:translateY(0)}26%,100%{opacity:0;transform:translateY(-10px)}}"
           ".h{transform-box:fill-box;transform-origin:70% 80%;animation:w 2.4s infinite}"
           "@keyframes w{0%,60%,100%{transform:rotate(0)}10%,30%{transform:rotate(18deg)}20%,40%{transform:rotate(-8deg)}}"
           ".o{transform-origin:750px 130px;animation:t 14s linear infinite}@keyframes t{to{transform:rotate(360deg)}}"
           ".s{animation:s 3s ease-in-out infinite}@keyframes s{50%{opacity:.15}}")
    b = "".join(f"<circle class='s' style='animation-delay:{i*.37:.2f}s' cx='{(i*137)%860+20}' cy='{(i*71)%228+16}' r='1.6' fill='{MUTED}'/>" for i in range(36))
    b += text(48, 68, "Hii! <tspan>👋</tspan>", 24, CYAN, 600, "class='h'")
    b += text(48, 122, "I’m Anand Kumar Pandey", 42, TEXT, 800)
    b += text(48, 156, "B.Tech Computer Science, Sitare University and SRMU", 17, MUTED)
    for i, r in enumerate(roles):
        b += f"<g class='r' style='animation-delay:{i*3}s'>" + text(48, 204, esc(r), 21, VIOLET, 700) + "</g>"
    b += f"<g class='o'><circle cx='750' cy='130' r='104' fill='none' stroke='{VIOLET}' stroke-width='2' stroke-dasharray='4 9'/>"
    b += "".join(f"<circle cx='{x}' cy='{y}' r='8' fill='{c}'/>" for x, y, c in ((750, 26, CYAN), (854, 130, AMBER), (750, 234, PINK), (646, 130, VIOLET))) + "</g>"
    b += f"<clipPath id='c'><circle cx='750' cy='130' r='84'/></clipPath><circle cx='750' cy='130' r='87' fill='{CYAN}'/>"
    if photo:
        b += f"<image href='{photo}' x='666' y='46' width='168' height='168' clip-path='url(#c)' preserveAspectRatio='xMidYMid slice'/>"
    save("hero", 900, 260, b, css)

def stats(user):
    repos = user["repositories"]
    cal = user["contributionsCollection"]["contributionCalendar"]
    items = [(cal["totalContributions"], "contributions this year", CYAN),
             (user["pullRequests"]["totalCount"], "pull requests merged", VIOLET),
             (repos["totalCount"], "public repositories", AMBER),
             (sum(r["stargazerCount"] for r in repos["nodes"]), "stars earned", PINK)]
    css = ".u{opacity:0;animation:u .8s forwards}@keyframes u{from{opacity:0;transform:translateY(12px)}to{opacity:1}}.g{transform-origin:40px 0;animation:g 1.4s ease-out}@keyframes g{from{transform:scaleX(0)}}"
    b = ""
    for i, (n, label, c) in enumerate(items):
        x = 130 + i * 213
        b += f"<g class='u' style='animation-delay:{i*.15}s'>" + text(x, 62, f"{n:,}", 38, c, 800, "text-anchor='middle'") + text(x, 86, label, 13, MUTED, 400, "text-anchor='middle'") + "</g>"
    langs = {}
    for r in repos["nodes"]:
        for e in r["languages"]["edges"]:
            name = e["node"]["name"]
            size, color = langs.get(name, (0, e["node"]["color"] or MUTED))
            langs[name] = (size + e["size"], color)
    top = sorted(langs.items(), key=lambda kv: -kv[1][0])[:6]
    total = sum(v[0] for _, v in top) or 1
    x, b = 40, b + "<g class='g'>"
    for name, (size, color) in top:
        w = 820 * size / total
        b += f"<rect x='{x:.1f}' y='112' width='{w:.1f}' height='12' fill='{color}'/>"
        x += w
    b += "</g>"
    for i, (name, (size, color)) in enumerate(top):
        x = 40 + i * 138
        b += f"<circle cx='{x+5}' cy='148' r='5' fill='{color}'/>" + text(x + 16, 153, f"{esc(name, 12)} {100*size/total:.0f}%", 12)
    save("stats", 900, 176, b, css)

def pulse(user):
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"][-53:]
    peak = max((d["contributionCount"] for w in weeks for d in w["contributionDays"]), default=0) or 1
    css = ".d{animation:p 5s ease-in-out infinite}@keyframes p{0%,14%,100%{opacity:1}7%{opacity:.25}}"
    b = text(28, 34, "A year of contributions", 16, TEXT, 700)
    for i, w in enumerate(weeks):
        for j, day in enumerate(w["contributionDays"]):
            n = day["contributionCount"]
            fill = CYAN if n else "#1b2340"
            alpha = .35 + .65 * min(1, (n / peak) ** .5) if n else 1
            b += f"<g class='d' style='animation-delay:{i*.07:.2f}s'><rect x='{28+i*15.9:.1f}' y='{50+j*15}' width='12' height='12' rx='3' fill='{fill}' fill-opacity='{alpha:.2f}'/></g>"
    save("pulse", 900, 172, b, css)

def activity(user):
    rows = [r for r in user["repositories"]["nodes"] if r["name"] != USER][:5]
    css = ".u{opacity:0;animation:u .7s forwards}@keyframes u{from{opacity:0;transform:translateX(-14px)}to{opacity:1}}.b{animation:b 1.6s infinite}@keyframes b{50%{opacity:.2}}"
    b = text(28, 36, "What I pushed lately", 16, TEXT, 700) + f"<circle class='b' cx='196' cy='31' r='5' fill='{CYAN}'/>"
    for i, r in enumerate(rows):
        y = 70 + i * 32
        ref = r["defaultBranchRef"]
        msg = ref["target"]["messageHeadline"] if ref else ""
        day = datetime.fromisoformat(r["pushedAt"].replace("Z", "+00:00")).strftime("%d %b %Y")
        b += f"<g class='u' style='animation-delay:{i*.18:.2f}s'>" + text(28, y, esc(r["name"], 26), 14, VIOLET, 700)
        b += text(262, y, esc(msg, 68), 13, MUTED) + text(872, y, day, 12, MUTED, 400, "text-anchor='end'") + "</g>"
    save("activity", 900, 218, b, css)

def up(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 profile-status"})
        return urllib.request.urlopen(req, timeout=90).status < 400
    except Exception:
        return False

def status():
    css = ".b{animation:b 1.8s ease-in-out infinite}@keyframes b{50%{opacity:.25}}"
    now = datetime.now(timezone(timedelta(hours=5, minutes=30))).strftime("%d %b %Y, %H:%M IST")
    b = text(28, 36, "Are my projects up?", 16, TEXT, 700) + text(872, 36, "Checked " + now, 12, MUTED, 400, "text-anchor='end'")
    for i, (name, url) in enumerate(SITES):
        x, y = 28 + (i % 4) * 214, 56 + (i // 4) * 52
        ok = up(url)
        b += f"<rect x='{x}' y='{y}' width='202' height='42' rx='10' fill='none' stroke='{LINE}'/>"
        b += f"<circle class='b' cx='{x+18}' cy='{y+21}' r='6' fill='{CYAN if ok else AMBER}'/>"
        b += text(x + 34, y + 18, name, 13, TEXT, 700) + text(x + 34, y + 34, "online" if ok else "no response", 11, MUTED)
    save("status", 900, 170, b, css)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    data = fetch()
    hero(data); stats(data); pulse(data); activity(data); status()
