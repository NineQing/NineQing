#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
本地生成 GitHub 成就奖杯 SVG，零外链依赖、永不裂图。
数据来自 GitHub API（用 CI 的 GITHUB_TOKEN），按经典 github-profile-trophy 的
维度与段位规则计算，画成深色 oneDark + 青金配色的奖杯卡片。
用法: GITHUB_TOKEN=xxx python gen_trophy.py NineQing assets/trophy.svg
"""
import os, sys, json, urllib.request

TIER_GRAY="#64748b"  # 未解锁灰（浅底适配）

USER = sys.argv[1] if len(sys.argv) > 1 else "NineQing"
OUT = sys.argv[2] if len(sys.argv) > 2 else "assets/trophy.svg"
TOKEN = os.environ.get("GITHUB_TOKEN", "")

# 经典段位：按数值阈值 -> (段位, 颜色)
RANKS = [
    (10000, "SSS", "#e74c3c"), (5000, "SS", "#e67e22"), (1000, "S", "#f1c40f"),
    (500, "AAA", "#27ae60"), (200, "AA", "#16a085"), (100, "A", "#3498db"),
    (50, "B", "#9b59b6"), (10, "C", "#95a5a6"), (0, "?", TIER_GRAY),
]

def rank(v):
    for th, r, c in RANKS:
        if v >= th:
            return r, c
    return "?", TIER_GRAY

def gh(query):
    """GraphQL 汇总用户统计"""
    q = {
        "query": """query($u:String!){
          user(login:$u){
            repositories(ownerAffiliations:OWNER, first:100, orderBy:{field:STARGAZERS,direction:DESC}){
              nodes{ stargazerCount primaryLanguage{name} }
            }
            followers{totalCount}
            contributionsCollection{ totalCommitContribution totalPullRequestContribution totalIssueContribution }
            repositoriesContributedTo(first:1){totalCount}
          }
        }""",
        "variables": {"u": USER},
    }
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps(q).encode(),
        headers={"Authorization": f"bearer {TOKEN}",
                 "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())["data"]["user"]

def gh_rest(USER):
    """REST 回退（Token 无 graphql 权限时）"""
    h = {"Authorization": f"token {TOKEN}"} if TOKEN else {}
    u = f"https://api.github.com/users/{USER}"
    d = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=h), timeout=30).read())
    repos = json.loads(urllib.request.urlopen(
        urllib.request.Request(f"https://api.github.com/users/{USER}/repos?per_page=100&sort=stars", headers=h), timeout=30).read())
    return {"repositories": {"nodes": [{"stargazerCount": r.get("stargazers_count", 0),
                                        "primaryLanguage": {"name": r.get("language") or "Code"}} for r in repos]},
            "followers": {"totalCount": d.get("followers", 0)},
            "contributionsCollection": {"totalCommitContribution": 0,
                                         "totalPullRequestContribution": 0,
                                         "totalIssueContribution": 0},
            "repositoriesContributedTo": {"totalCount": 0}}

def main():
    d = None
    for fn, label in ((gh, "GraphQL"), (gh_rest, "REST")):
        try:
            d = fn(USER) if fn.__name__=="gh" else fn(USER)
            print(f"{label} 成功")
            break
        except Exception as e:
            print(f"{label} 失败:", e)
    if d is None:
        print("全部失败，生成占位")

    if d:
        repos = d["repositories"]["nodes"]
        stars = sum(r["stargazerCount"] for r in repos)
        commits = d["contributionsCollection"]["totalCommitContribution"]
        prs = d["contributionsCollection"]["totalPullRequestContribution"]
        followers = d["followers"]["totalCount"]
        lang = next((r["primaryLanguage"]["name"] for r in repos
                     if r.get("primaryLanguage")), "Code")
    else:
        stars = commits = prs = followers = 0
        lang = "Code"

    # 6 个奖杯维度（经典分类）
    issues = d["contributionsCollection"]["totalIssueContribution"] if d else 0
    contributed = d["repositoriesContributedTo"]["totalCount"] if d else 0
    trophies = [
        ("Stars", stars), ("Commits", commits), ("Followers", followers),
        ("PRs", prs), ("Issues", issues),
        ("Contributed", contributed),
    ]

    # 计算每个维度段位
    items=[(n,v,*rank(v)) for n,v in trophies]

    # 布局：3 列 x 2 行
    cw, ch, cols, pad = 118, 92, 3, 12
    rows = (len(trophies) + cols - 1) // cols
    W = pad + cols * (cw + pad)
    H = 46 + rows * (ch + pad) + pad
    BG, CARD, TXT, SUB = "#f0f9ff", "#ffffff", "#0f172a", "#64748b"

    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
         f'viewBox="0 0 {W} {H}" font-family="Fira Code,Segoe UI,monospace">',
         f'<rect width="{W}" height="{H}" rx="12" fill="{BG}"/>',
         f'<text x="{W/2}" y="30" fill="#F59E0B" font-size="17" font-weight="700" '
         f'text-anchor="middle">🏆 GitHub Achievements</text>']

    for i, (name, val, rk, c) in enumerate(items):
        row, col = i // cols, i % cols
        x = pad + col * (cw + pad)
        y = 44 + row * (ch + pad)
        s.append(f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="9" '
                 f'fill="{CARD}" stroke="#bae6fd"/>')
        # 奖杯图标
        cx = x + cw / 2
        s.append(f'<path d="M{cx-9},{y+14} h18 v3 a9,9 0 0 1 -9,9 a9,9 0 0 1 -9,-9 z" '
                 f'fill="{c}"/>')
        s.append(f'<rect x="{cx-2}" y="{y+26}" width="4" height="6" fill="{c}"/>')
        s.append(f'<rect x="{cx-8}" y="{y+32}" width="16" height="3" rx="1.5" fill="{c}"/>')
        # 段位
        s.append(f'<text x="{cx}" y="{y+50}" fill="{c}" font-size="15" '
                 f'font-weight="700" text-anchor="middle">{rk}</text>')
        # 维度名 + 数值
        s.append(f'<text x="{cx}" y="{y+66}" fill="{TXT}" font-size="10" '
                 f'text-anchor="middle">{name}</text>')
        s.append(f'<text x="{cx}" y="{y+80}" fill="{SUB}" font-size="9" '
                 f'text-anchor="middle">{val}</text>')
    s.append('</svg>')

    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("".join(s))
    print(f"✅ trophy -> {OUT}  stars={stars} commits={commits} followers={followers}")

if __name__ == "__main__":
    main()
