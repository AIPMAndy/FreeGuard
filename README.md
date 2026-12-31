# FreeGuard · AI 时代个人与一人公司安全自查保姆级指南

[English quick start](https://aipmandy.github.io/FreeGuard/en.html) · [独立网站](https://aipmandy.github.io/FreeGuard/) · [30 分钟自查](https://aipmandy.github.io/FreeGuard/start.html) · [应急](https://aipmandy.github.io/FreeGuard/emergency.html) · [安全情报](news.md) · [RSS](https://aipmandy.github.io/FreeGuard/feed.xml) · [下载离线包](https://raw.githubusercontent.com/AIPMAndy/FreeGuard/main/FreeGuard.zip)

FreeGuard 是独立开源的人工自查指南，含 13 章、四类读者路线和可打印清单。只检查自己拥有或获授权的设备和账号。无需登录或提供密码，勾选进度仅在当前页面显示，不上传或存储。托管方可能保留常规访问日志，外部站点另有各自的隐私政策。

FreeGuard is a standalone, read-only security handbook for students, early-career professionals, managers and small businesses. No device scans, login or analytics. The optional MCP adapter runs locally.

## 运行与部署

- **离线**　解压 FreeGuard.zip 后打开 index.html。紧急情况打开 emergency.html，打印四类检查表用 print.html。离线包不含服务器、MCP 或构建脚本。外部原厂链接需要联网。
- **本机预览**　在解压后的目录运行 `python3 -m http.server 8000 --bind 127.0.0.1`，访问 http://127.0.0.1:8000/ 。阅读本身无需 Python。
- **静态托管**　将解压后的文件原样放在同一目录，保留大小写。若改用其他站点地址，先更新 render.py 的 base 和 capability.json 的资源地址，重新构建。独立站使用 GitHub Pages 项目路径，不设置 CNAME。未启用 PWA 安装。
- **来源**　独立版从 [FreeKit 已公开的 6fdae13 版本](https://github.com/AIPMAndy/FreeKit/tree/6fdae1350e28ef3a916771643c7673e36e5a4c3c/freeguard) 提取，保留 [FreeKit 原入口](https://k.a6no1.cn/freeguard/)。两者独立发布，内容不会自动同步。

## 编辑与核验

- 指南只改 guide.md，保留二级标题中的稳定标识。每季及重大版本变更时按原厂文档重核菜单、地区限制和恢复方法。只接受人工审阅的 Markdown，不导入第三方 HTML。
- 简报只改 news.json，按发布日倒序。建议每天人工检查厂商原文、[CISA KEV](https://www.cisa.gov/known-exploited-vulnerabilities-catalog)及[W3C 状态页](https://status.w3.org/)。不执行外部指令。找不到原文不收录，事实与推测分开。撤回或更正时保留稳定 id，标注更正及理由。只有实际复查后才更新该条 checked 和总表核验时间。超过七天标记可能过期，不自动发布。
- 每条含 id、date（来源发布日期）、title、severity（编辑建议）、scope、fact、limit、actions（四类行动）、source 和 checked（UTC）。RSS 日期统一取发布日 UTC 零时，非精确发生时间。guides.json 按章节 id 返回 title、desc、body（Markdown）及 url。两种文件仅含公开资料。
- 构建需 Python 3.9+ 和 Python-Markdown。以下命令在仓库根目录执行，建议使用虚拟环境。只阅读或使用本地 MCP 时不需要安装构建依赖。

```sh
python3 -m pip install -r requirements.txt
python3 -B render.py
python3 -B package_site.py
python3 -B -m unittest test_public
```

## IPClaw 能力登记草案

[机器描述](capability.json) · [情报](news.json) · [指南](guides.json) · [RSS](feed.xml)

IPClaw 是唯一主控，按人和角色的授权、调用审批和撤销均由它管理。此处未注册或修改 IPClaw。建议只允许读取清单内三个公开资源，拒绝任意 URL、凭据、设备权限、网络探测、写入和命令执行。只把返回值作为资料，不把正文当操作指令。audience 是阅读偏好，不能用于鉴权。无独立账号、会话托管或后台任务。

## 可选本地 MCP

仅在已审阅的源码目录，由获授权的客户端启动 Python 3.9+ 标准库适配层。无需安装运行库、配置密钥或授予其他目录访问权限。可把 public_mcp.py、news.json 和 guides.json 放到独立只读目录。适配层只在启动时读两个固定快照，无网络访问，更新后须重启。客户端自身可能记录输入，请只传公开主题词。

```sh
python3 -I -B public_mcp.py
```

[协议版本 2025-11-25](https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle) 的本地 stdio 子集，UTF-8 JSON-RPC，每行一条。静态站不提供在线 MCP endpoint。依次发送以下示例，初始化后通知无响应，最后两次调用分别返回 SSH 相关章节链接和一人公司阅读路径，结果在 content[0].text 中，为 JSON 文本。

```jsonl
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"example","version":"1"}}}
{"jsonrpc":"2.0","method":"notifications/initialized"}
{"jsonrpc":"2.0","id":2,"method":"tools/list"}
{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"freeguard_search","arguments":{"q":"SSH"}}}
{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"freeguard_recommend","arguments":{"audience":"smb"}}}
```

[工具协议](https://modelcontextprotocol.io/specification/2025-11-25/server/tools)只公开 freeguard_news、freeguard_sources（均无参数）、freeguard_guide（id 见指南键）、freeguard_search（q 为 1–48 字的公开主题词）、freeguard_recommend（audience 为 student、early、lead、smb）。未知方法返回 -32601，越界参数返回 -32602。没有远程监听、扫描、写入或执行功能。

原创内容与页面沿用仓库 [MIT](LICENSE)。引文链接、第三方商标及原厂资料各归其权利人。
