"""Build the public pages from reviewed Markdown and JSON. Python-Markdown 3.5.2."""
from pathlib import Path
from html import escape as e
from datetime import datetime
from email.utils import format_datetime
import json
import re
import xml.etree.ElementTree as ET
import markdown

root = Path(__file__).resolve().parent
base = 'https://aipmandy.github.io/FreeGuard/'
intro, *parts = (root/'guide.md').read_text().split('\n## ')
pages = {}
for part in parts:
    head, body = part.split('\n', 1)
    key, title, desc = head.split(' | ')
    pages[key] = dict(title=title, desc=desc, body=body.strip(), url=base+key+'.html')
roles = dict(zip(list(pages)[:4], ['学生','职场新人','管理者','小企业']))
news = json.loads((root/'news.json').read_text())
date = news['checked']
stamp = f'<small data-check="{date}">核验 {date[:10]} · {date[11:16]} UTC · 人工选编</small>'
items = news['items']
(root/'guides.json').write_text(json.dumps(pages, ensure_ascii=False, indent=2)+'\n')
repo = 'https://github.com/AIPMAndy/FreeGuard'
def page(key, title, content):
    en = key == "en"
    description = pages.get(key, {}).get("desc", {
        "index":"从邮箱、AI 应用授权到支付和备份，按学生、职场新人、管理者和小企业四种身份逐项自查。",
        "news":"查阅原始安全公告、适用范围和对应的处置步骤。",
        "print":"四类读者的基础自查、深入检查与复查计划。",
        "en":"A practical guide to account recovery, AI permissions and backups."
    }.get(key, title))
    alternate = f'<link rel="alternate" hreflang="en" href="{base}en.html"><link rel="alternate" hreflang="zh-CN" href="{base}">' if key in ("index","en") else ""
    html = f"""<!doctype html>
<html lang="{'en' if en else 'zh-CN'}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self'; script-src 'self'; img-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="referrer" content="no-referrer"><meta name="theme-color" content="#ffffff">
{alternate}<meta name="description" content="{e(description)}"><title>{e(title)} · FreeGuard</title>
<link rel="canonical" href="{base}{'' if key=='index' else key+'.html'}">
<link rel="apple-touch-icon" href="guard-192.png"><link rel="icon" href="guard-192.png">
<link rel="alternate" type="application/rss+xml" href="feed.xml" title="FreeGuard 安全情报">
<link rel="stylesheet" href="style.css"><script defer src="page.js"></script></head>
<body><header><a href="index.html"><b><i>Free</i>Guard</b></a>
<nav><a href="en.html" lang="en">EN</a><a href="index.html#chapters">目录</a><a href="news.html">安全情报</a><a href="tools.html">官方工具</a><a href="print.html">打印</a><a href="emergency.html">紧急处理</a></nav></header>
<main>{content}</main>
<footer><div class="family"><a href="https://metaver.vip/">Andy 个人官网 ↗</a><a href="https://www.a6no1.cn/">星觉科技 ↗</a><a href="https://k.a6no1.cn/">FreeKit 工具库 ↗</a></div><a href="tools.html">使用与隐私</a><a href="https://raw.githubusercontent.com/AIPMAndy/FreeGuard/main/FreeGuard.zip">离线包</a><a href="guide.md">Markdown</a><a href="{repo}">源码与 MCP</a><a href="feed.xml">RSS</a><a href="news.json">JSON</a><a href="LICENSE">MIT</a><span>更新 {date[:10]}</span></footer></body></html>"""
    if en:
        html = re.sub(r'<nav>.*?</nav>', '<nav><a href="index.html">中文</a><a href="news.html">News</a><a href="print.html">Print</a><a href="emergency.html">Emergency</a></nav>', html)
        for zh,english in [('Andy 个人官网','Andy'), ('星觉科技','Xingjue Technology'), ('工具库',''), ('使用与隐私','Privacy'), ('离线包','Offline'), ('源码与 MCP','Source &amp; MCP'), ('更新 ','Updated ')]:
            html=html.replace(zh,english)
    (root/(key+'.html')).write_text(html+'\n')

page("en", "Personal and small business security", '<article class="english">'+markdown.markdown((root/'en.md').read_text())+'</article>')
durations = dict(zip(roles, ["20 / 75", "25 / 90", "20 / 90", "30 / 120"]))
def card(k, n):
    p = pages[k]
    timing = f'<em>基础 / 深入　{durations[k]} 分钟</em>' if k in roles else ''
    return f'<a class="card" href="{k}.html"><small>{n:02d}</small><strong>{e(p["title"])}</strong><span>{e(p["desc"])}</span>{timing}</a>'

digest = ''.join(f'<a class="headline" href="news.html#{i["id"]}"><time>{i["date"][5:]}</time>{e(i["title"])}</a>' for i in items[:3])
cards = [card(k,n) for n,k in enumerate(pages,1)]
page('index','安全自救手册',f"""
<div class="hero"><div><span class="stamp">FREEGUARD　/　个人与一人公司</span><h1>安全自救手册</h1>
<p>先确认邮箱能找回，再检查 AI 能读哪些资料、谁能改收款账户。<br>无需登录，不扫描设备，不上传答案。</p>
<a class="btn" href="start.html">开始 30 分钟自查　→</a>　<a class="urgent" href="emergency.html">已经出事了？</a></div>
<div class="digest"><div class="row"><strong>最新安全情报</strong><a href="news.html">查看全部 ↗</a></div>{stamp}{digest}</div></div>
<h2>选择你的自查清单</h2><div class="grid roles">{''.join(cards[:4])}</div>
<h2 id="chapters">按问题查找</h2><div class="grid topics">{''.join(cards[4:])}</div>
<details><summary>使用范围与授权</summary>{markdown.markdown(intro.split(chr(10)*2,2)[2])}</details>""")
def layout(k, content):
    links = ''.join('<a href="'+j+'.html"'+(' aria-current="page"' if j==k else '')+'>'+e(p['title'])+'</a>' for j,p in pages.items())
    return f'<div class="layout"><aside>{links}</aside><article><details class="mobile"><summary>切换章节</summary>{links}</details>{content}</article></div>'

def render(body):
    html = markdown.markdown(body)
    def task(m):
        title = re.sub('<[^>]+>', '', m[1]).split('。')[0]
        return '<li><input type="checkbox" aria-label="'+e(title)+'" autocomplete="off"><div>'+m[1]+'</div></li>'
    return re.sub(r'<li>\[ \] (.*?)</li>', task, html)

sheets = []
for k,p in pages.items():
    body = render(p['body'])
    count = body.count('<input')
    action = f'<div class="progress"><progress max="{count}" value="0" aria-label="本页核对进度"></progress><output aria-live="polite"></output>仅本页，不保存 · 只查获授权资产</div>' if count else ''
    heading = f'<span class="stamp">FREEGUARD / {e(p["desc"])}</span><h1>{e(p["title"])}</h1>'
    page(k,p['title'],layout(k,heading+'<p class="note">资金或设备失控请先看<a href="emergency.html">紧急处理</a>。未能核实的项目留空，改动前确认有恢复办法。</p>'+action+body+'<button>打印本章</button>'))
    if k in roles:
        sheets.append('<div class="sheet">'+heading+body+'</div>')
page('print','四类自查表','<div class="row"><h2>四类自查表</h2><button>打印或保存 PDF</button></div><p class="note">只需一类？打开对应章节，选底部打印本章。仅本人授权范围，未知项留空。不记录秘密。</p><article>'+''.join(sheets)+'</article>')
rss = ET.Element('rss',version='2.0')
channel = ET.SubElement(rss,'channel')
def put(node, **pairs):
    for key,val in pairs.items():
        ET.SubElement(node,key).text = val
def rfc(s):
    return format_datetime(datetime.fromisoformat(s.replace('Z','+00:00')),usegmt=True)
put(channel,title='FreeGuard 安全情报',link=base+'news.html',description='公开通报与防御建议',lastBuildDate=rfc(date))
content = f"""<span class="stamp">FREEGUARD / 简报</span><h1>安全情报</h1>{stamp}
<p>先看自己是否使用相关产品。高优先表示范围匹配时今天核查，常规表示安排更新。级别为编辑建议，不能证明你已受影响。每条事实来自所引原文，行动建议由手册整理。快照超过七天请复查原站。</p>
<p><a href="feed.xml">订阅 RSS</a> · <a href="news.json">JSON</a> · <a href="https://chromereleases.googleblog.com/feeds/posts/default">Chrome 官方订阅</a> · <a href="https://status.w3.org/">W3C 状态与订阅</a> · <a href="https://support.apple.com/en-us/100100">苹果更新</a> · <a href="https://www.cisa.gov/known-exploited-vulnerabilities-catalog">CISA 已知利用目录</a></p>"""
brief = ["# FreeGuard 安全情报", f"最后核验 {date}。超过七天请复查公告。优先级仅表示与产品匹配时的行动建议。"]
for i in items:
    actions = ' '.join(roles[k]+' · '+v for k,v in i['actions'].items())
    link = base+'news.html#'+i['id']
    put(ET.SubElement(channel,'item'),title=i['title'],link=link,guid=link,category=i['severity'],pubDate=rfc(i['date']+'T00:00:00Z'),description=' '.join([i['date'],i['scope'],i['fact'],i['limit'],actions,i['source'],'核验',i['checked']]))
    brief.extend(["## "+i["id"], "### "+i["title"], i["date"]+" 发布 · "+i["severity"]+"优先 · "+i["scope"],i["fact"],i["limit"],actions,"[官方原文]("+i["source"]+") · 更新 "+i["checked"]])
    target = {"ivanti":"apps", "w3c":"start", "apple":"desktop", "chrome":"desktop", "pixel":"phone", "serdia":"emergency"}.get(i["id"],"start")
    lines = ''.join(f'<li><a href="{k}.html">{roles[k]}</a>　{e(v)}</li>' for k,v in i['actions'].items())
    content += f"""<section id="{i['id']}"><span class="stamp">{i['date']} 发布 / {i['severity']}优先</span>
<h2>{e(i['title'])}</h2><p><strong>相关范围　</strong>{e(i['scope'])}</p><p>{e(i['fact'])}</p>
<p class="note">证据边界　{e(i['limit'])}</p><ul>{lines}</ul><p class="fix"><a href="{target}.html">查看处理步骤 · {e(pages[target]["title"])} →</a></p><a href="{e(i['source'])}">查看原始公告 ↗</a>
<small data-check="{i['checked']}">　更新核验 {i['checked'][:10]} {i['checked'][11:16]} UTC</small></section>"""
page('news','安全情报',layout('news',content))
ET.ElementTree(rss).write(root/'feed.xml',encoding='utf-8',xml_declaration=True)
(root/'news.md').write_text('\n\n'.join(brief)+'\n')

urls = ["", "en.html", "news.html", "print.html"] + [k+".html" for k in pages]
tree=ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
for url in urls:
    put(ET.SubElement(tree,"url"),loc=base+url)
ET.ElementTree(tree).write(root/"sitemap.xml",encoding="utf-8",xml_declaration=True)
(root/"llms.txt").write_text("# FreeGuard\n\nManual security checks only. No device access. Chapters in Chinese.\n\n" + "\n".join("- ["+label+"]("+base+link+")" for label,link in [("English quick start","en.html"),("中文手册","guide.md"),("Guide JSON","guides.json"),("Advisories","news.json"),("RSS","feed.xml"),("Read-only capability","capability.json")]+[(p["title"],k+".html") for k,p in pages.items()])+"\n")
