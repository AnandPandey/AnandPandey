"""Splits the number card into clickable tiles and lists who starred what. Runs after extra.py."""
import json, os, re, urllib.request
import build
from build import CYAN, VIOLET, AMBER, PINK, TEXT, MUTED, text, save

RAW = "https://raw.githubusercontent.com/AnandPandey/AnandPandey/output/"
ME = "https://github.com/AnandPandey"
TILES = [("contributions", "contributions, 12 months", CYAN, ME + "?tab=overview"),
         ("prs", "public pull requests merged", VIOLET,
          "https://github.com/search?q=author%3AAnandPandey+is%3Apr+is%3Amerged+is%3Apublic&type=pullrequests"),
         ("repos", "public repositories", AMBER, ME + "?tab=repositories&type=source"),
         ("stars", "stars earned", PINK, ME + "/AnandPandey/blob/main/STARS.md")]
QUERY = """query($u:String!){user(login:$u){repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false){
 nodes{name stargazerCount}}}}"""

def cards():
    svg = open(f"{build.OUT}/stats.svg", encoding="utf-8").read()
    numbers = re.findall(r"font-size='38'[^>]*>([^<]+)<", svg)
    assert len(numbers) == 4, numbers
    for (slug, label, color, _), number in zip(TILES, numbers):
        body = (text(108, 52, number, 36, color, 800, "text-anchor='middle'")
                + text(108, 76, label, 12, MUTED, 400, "text-anchor='middle'")
                + text(108, 97, "view ↗", 11, color, 700, "class='v' text-anchor='middle'"))
        save("tile-" + slug, 216, 110, body, ".v{animation:v 2s infinite}@keyframes v{50%{opacity:.35}}")
    bars = svg[svg.index("<g class='g'>"):svg.rindex("</svg>")]
    save("languages", 900, 82, f"<g transform='translate(0,-90)'>{bars}</g>",
         ".g{transform-origin:40px 0;animation:g 1.4s ease-out}@keyframes g{from{transform:scaleX(0)}}")

def who(repo):
    """Public list of accounts. The workflow token may not read it, so ask without one."""
    try:
        req = urllib.request.Request(f"https://api.github.com/repos/{build.USER}/{repo}/stargazers?per_page=100", headers={"User-Agent": build.USER})
        return [{"login": p["login"], "url": p["html_url"]} for p in json.load(urllib.request.urlopen(req, timeout=30))]
    except Exception as error:
        print("Could not list stargazers of", repo, error)
        return []

def stars():
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"u": build.USER}}).encode(),
        headers={"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": build.USER})
    reply = json.load(urllib.request.urlopen(req, timeout=60))
    if reply.get("errors"):
        print("Could not read stargazers:", reply["errors"])
    nodes = reply["data"]["user"]["repositories"]["nodes"]
    out = ["# Who starred my repositories", ""]
    for r in sorted(nodes, key=lambda r: -r["stargazerCount"]):
        if not r["stargazerCount"]:
            continue
        repo = f"{ME}/{r['name']}"
        out += [f"## [{r['name']}]({repo}) — ★ {r['stargazerCount']}", ""]
        people = who(r["name"])
        out += [f"- [@{p['login']}]({p['url']})" for p in people] or [f"- [See the accounts]({repo}/stargazers)"]
        out.append("")
    with open("STARS.md", "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    starred = [r["name"] for r in nodes if r["stargazerCount"]]
    return f"{ME}/{starred[0]}/stargazers" if len(starred) == 1 else TILES[3][3]

def point(link):
    """Send the stars tile straight to the list of accounts."""
    old = open("README.md", encoding="utf-8").read()
    new = re.sub(r'<a href="[^"]*"><img src="([^"]*tile-stars\.svg)"', lambda m: f'<a href="{link}"><img src="{m.group(1)}"', old)
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(new)

def readme():
    old = open("README.md", encoding="utf-8").read()
    if "output/tile-prs.svg" in old:
        return
    tiles = "\n".join(f'<a href="{url}"><img src="{RAW}tile-{slug}.svg" width="24%" alt="{label}"></a>' for slug, label, _, url in TILES)
    block = f'<p align="center">\n{tiles}\n</p>\n<p align="center"><img src="{RAW}languages.svg" width="100%" alt="Languages I use"></p>'
    new = re.sub(r'<p align="center"><img src="[^"]*output/stats\.svg"[^\n]*</p>', lambda m: block, old)
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(new)

if __name__ == "__main__":
    cards(); link = stars(); readme(); point(link)
