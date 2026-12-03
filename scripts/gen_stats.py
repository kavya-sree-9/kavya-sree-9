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

TOKEN = os.environ.get('GH_TOKEN', '')
PRIVATE = os.environ.get('GH_INCLUDE_PRIVATE', '') == '1'   # only works with a personal access token

def call(url, data=None):
    h = {'User-Agent': 'profile-stats', 'Accept': 'application/vnd.github+json'}
    if TOKEN: h['Authorization'] = 'bearer ' + TOKEN
    if data is not None: h['Content-Type'] = 'application/json'
    return json.load(urllib.request.urlopen(urllib.request.Request(url, data, h), timeout=30))

def gql(q, **v):
    r = call('https://api.github.com/graphql', json.dumps({'query': q, 'variables': v}).encode())
    if r.get('errors') or not r.get('data'):
        raise RuntimeError('GraphQL error: ' + json.dumps(r.get('errors'))[:400])
    return r['data']

def fetch():
    # --- 1) contributions (last 12 months) ---
    try:
        cc = gql("""query($u:String!){user(login:$u){followers{totalCount}
          contributionsCollection{totalCommitContributions totalPullRequestContributions totalIssueContributions restrictedContributionsCount contributionCalendar{totalContributions}}}}""", u=USER)['user']
        c = cc['contributionsCollection']
        contrib = c['contributionCalendar']['totalContributions']; commits = c['totalCommitContributions']
        prs = c['totalPullRequestContributions']; issues = c['totalIssueContributions']
    except Exception as e:
        print('WARN contributions failed:', e); contrib = commits = prs = issues = 0
    # --- 2) repositories, stars, languages (REST, paged) ---
    repos, page = [], 1
    while True:
        url = (f'https://api.github.com/user/repos?per_page=100&page={page}&affiliation=owner&visibility=all' if PRIVATE
               else f'https://api.github.com/users/{USER}/repos?per_page=100&page={page}&type=owner')
        chunk = call(url)
        repos += [r for r in chunk if not r['fork'] and r['owner']['login'].lower() == USER.lower()]
        if len(chunk) < 100: break
        page += 1
    langs, stars = {}, 0
    for r in repos:
        stars += r['stargazers_count']
        try:
            for name, size in call(r['languages_url']).items():
                d = langs.setdefault(name, [0, COLORS.get(name, '#a855f7')]); d[0] += size
        except Exception as e:
            print('WARN languages failed for', r['name'], e)
    print(f'repos={len(repos)} stars={stars} contrib={contrib} commits={commits} langs={len(langs)}')
    if not repos and not contrib:
        raise SystemExit('No data returned - check token/permissions (see SETUP.md). Not overwriting stats.svg.')
    return dict(contrib=contrib, commits=commits, prs=prs, issues=issues, repos=len(repos), stars=stars, langs=top_languages(langs))

COLORS = {'JavaScript': '#f1e05a', 'TypeScript': '#3178c6', 'C#': '#178600', 'Java': '#b07219', 'Python': '#3572A5', 'HTML': '#e34c26', 'CSS': '#7c5fd0',
          'SQL': '#e38c00', 'PLpgSQL': '#336790', 'Shell': '#89e051', 'C': '#555555', 'C++': '#f34b7d', 'PHP': '#4F5D95', 'Kotlin': '#A97BFF', 'Dart': '#00B4AB', 'SCSS': '#c6538c'}

SAMPLE = dict(contrib=0, commits=0, prs=0, issues=0, repos=0, stars=0, 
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
    rows = [('Total Contributions (last year)', d['contrib']), ('Commits', d['commits']), ('Pull Requests', d['prs']), ('Issues', d['issues']), ('Repositories', d['repos']), ('Stars Earned', d['stars'])]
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
