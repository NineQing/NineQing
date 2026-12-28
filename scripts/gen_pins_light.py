#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""本地生成精选项目的浅色清爽 pin 卡（零外链、永不裂图）。
风格与主页一致：#f0f9ff→#ecfeff 浅底 + #bae6fd 描边 + 青蓝标题。
用法: python3 gen_pins_light.py [out_dir]
"""
import os, sys, urllib.request, json

OUT = sys.argv[1] if len(sys.argv) > 1 else "assets"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
USER = "NineQing"

# 精选项目：repo -> (emoji, 中文说明, 覆盖语言/星标展示)
REPOS = [
    ("nineqingaudiovisual", "📺", "玖卿视听 · 音视频点播站点源码", "PHP", "0EA5E9"),
    ("mowebhtv",            "📱", "响应式影视网站前端",           "HTML", "14B8A6"),
    ("ax",                  "🛠️", "个人工具 / 实验项目",           "Tool", "6366F1"),
    ("NineQing",            "🌊", "主页配置 · 动图/卡片/奖杯源码",  "Config", "F59E0B"),
]

LANGC = {"PHP": "#0EA5E9", "HTML": "#14B8A6", "JavaScript": "#F59E0B",
         "Tool": "#6366F1", "Config": "#F59E0B", "Python": "#3498db"}

def fetch(repo):
    h = {"Authorization": f"token {TOKEN}"} if TOKEN else {}
    try:
        u = f"https://api.github.com/repos/{USER}/{repo}"
        d = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=h), timeout=20).read())
        return d.get("stargazers_count", 0), (d.get("language") or "")
    except Exception:
        return 0, ""

def card(repo, emoji, desc, lang, accent):
    stars, rlang = fetch(repo)
    lang = rlang or lang
    W, H = 460, 118
    lc = LANGC.get(lang, "#0EA5E9")
    star = f'<path d="M0 2.2 2.7 5 6.6 5 3.4 7 4.6 10.8 0 8.6-4.6 10.8-3.4 7-6.6 5-2.7 2.2 0 0Z" fill="#F59E0B" transform="translate(0,0)"/>'
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Segoe UI,PingFang SC,monospace">
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f0f9ff"/><stop offset="1" stop-color="#ecfeff"/></linearGradient></defs>
<rect width="{W}" height="{H}" rx="12" fill="url(#bg)" stroke="#bae6fd"/>
<text x="20" y="34" font-size="15" font-weight="700" fill="#{accent}">{emoji} {USER}/{repo}</text>
<text x="20" y="56" font-size="11.5" fill="#64748b">{desc}</text>
<g transform="translate(22,74)">
  <circle cx="4" cy="4" r="4" fill="{lc}"/>
  <text x="14" y="8" font-size="10.5" fill="#475569" font-weight="600">{lang}</text>
  <g transform="translate(120,0)">{star}</g>
  <text x="132" y="8" font-size="10.5" fill="#475569" font-weight="600">{stars}</text>
  <text x="175" y="8" font-size="9.5" fill="#94a3b8">updated daily · Actions</text>
</g>
</svg>'''
    return svg

def main():
    os.makedirs(OUT, exist_ok=True)
    for repo, emoji, desc, lang, accent in REPOS:
        s = card(repo, emoji, desc, lang, accent)
        with open(os.path.join(OUT, f"pin-{repo}.svg"), "w", encoding="utf-8") as f:
            f.write(s)
        print("✅", repo)
    # 顺便浅色奖杯已由 gen_trophy_light 生成

if __name__ == "__main__":
    main()
