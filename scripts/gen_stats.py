"""Generate assets/stats.svg (stats + top languages) for the profile README.
Runs in GitHub Actions (needs GH_TOKEN) or locally with sample data: python scripts/gen_stats.py --sample"""
import json, os, sys, urllib.request
from xml.sax.saxutils import escape as esc

USER = os.environ.get('GH_USER', 'kavya-sree-9')
FONT = "font-family:'Segoe UI',-apple-system,BlinkMacSystemFont,'Helvetica Neue',Arial,sans-serif"

HIDE = {x.strip().lower() for x in os.environ.get('GH_HIDE_LANGS', 'HTML,CSS,JSON').split(',') if x.strip()}

def top_languages(langs, n=6):
    """langs: {name: [bytes, color]}. Hidden languages are removed BEFORE percentages are computed."""
    kept = {k: v for k, v in langs.items() if k.lower() not in HIDE}
    tot = sum(v[0] for v in kept.values()) or 1
    return sorted(((k, v[0]/tot*100, v[1]) for k, v in kept.items()), key=lambda x: -x[1])[:n]

def fetch():
    q = """query($u:String!){user(login:$u){followers{totalCount}
      contributionsCollection{totalCommitContributions totalPullRequestContributions totalIssueContributions contributionCalendar{totalContributions}}
      repositories(ownerAffiliations:OWNER,isFork:false,first:100,privacy:PUBLIC){totalCount nodes{stargazerCount languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}}}}"""
    req = urllib.request.Request('https://api.github.com/graphql', json.dumps({'query': q, 'variables': {'u': USER}}).encode(),
        {'Authorization': 'bearer ' + os.environ['GH_TOKEN'], 'Content-Type': 'application/json', 'User-Agent': 'profile-stats'})
    u = json.load(urllib.request.urlopen(req))['data']['user']
    cc = u['contributionsCollection']; repos = u['repositories']['nodes']
    langs = {}
    for r in repos:
        for e in r['languages']['edges']:
            n = e['node']; d = langs.setdefault(n['name'], [0, n['color'] or '#a855f7']); d[0] += e['size']
    top = top_languages(langs)
    return dict(contrib=cc['contributionCalendar']['totalContributions'], commits=cc['totalCommitContributions'],
                prs=cc['totalPullRequestContributions'], issues=cc['totalIssueContributions'],
                repos=u['repositories']['totalCount'], stars=sum(r['stargazerCount'] for r in repos),
                followers=u['followers']['totalCount'], langs=top)

SAMPLE = dict(contrib=0, commits=0, prs=0, issues=0, repos=0, stars=0, followers=0,
              langs=[('JavaScript', 46, '#f1e05a'), ('TypeScript', 26, '#3178c6'), ('C#', 14, '#178600'), ('Java', 8, '#b07219'), ('Python', 6, '#3572A5')])

def render(d):
    W, H = 1010, 250
    s = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs><linearGradient id="card" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#120a25"/><stop offset="1" stop-color="#0c0719"/></linearGradient>
<linearGradient id="acc" x1="0" x2="1"><stop offset="0" stop-color="#8b5cf6"/><stop offset="1" stop-color="#e879f9"/></linearGradient></defs>
<style>text{{{FONT}}} .t{{fill:#f5ebff;font-weight:700}} .b{{fill:#e9d5ff}} .m{{fill:#b9a0e8}}</style>
<rect x=".75" y=".75" width="498.5" height="{H-1.5}" rx="18" fill="url(#card)" stroke="#4c2a85" stroke-width="1.5"/>
<rect x="510.75" y=".75" width="498.5" height="{H-1.5}" rx="18" fill="url(#card)" stroke="#4c2a85" stroke-width="1.5"/>
<text x="26" y="40" class="t" style="font-size:18px">GitHub Stats</text>"""
    rows = [('Total Contributions (last year)', d['contrib']), ('Commits', d['commits']), ('Pull Requests', d['prs']), ('Issues', d['issues']), ('Public Repos', d['repos']), ('Stars Earned', d['stars'])]
    for i, (k, v) in enumerate(rows):
        y = 82 + i*30
        s += f'<circle cx="32" cy="{y-4}" r="4" fill="url(#acc)"/><text x="48" y="{y}" class="b" style="font-size:14px">{esc(k)}</text><text x="472" y="{y}" text-anchor="end" class="t" style="font-size:15px">{v}</text>'
    s += '<text x="536" y="40" class="t" style="font-size:18px">Most Used Languages</text>'
    if not d['langs']:
        s += '<text x="536" y="90" class="m" style="font-size:13px">Language data appears after the first workflow run.</text>'
    for i, (n, p, c) in enumerate(d['langs']):
        y = 82 + i*30
        s += f'<circle cx="542" cy="{y-4}" r="5" fill="{c}"/><text x="558" y="{y}" class="b" style="font-size:14px">{esc(n)}</text>'
        s += f'<rect x="670" y="{y-12}" width="240" height="10" rx="5" fill="#2a1250"/><rect x="670" y="{y-12}" width="{max(8,240*p/100):.0f}" height="10" rx="5" fill="url(#acc)"/><text x="984" y="{y}" text-anchor="end" class="m" style="font-size:13px">{p:.0f}%</text>'
    return s + '</svg>'

if __name__ == '__main__':
    d = SAMPLE if '--sample' in sys.argv else fetch()
    out = sys.argv[-1] if sys.argv[-1].endswith('.svg') else 'assets/stats.svg'
    open(out, 'w', encoding='utf-8').write(render(d)); print('wrote', out)
