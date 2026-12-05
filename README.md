# 转型参谋

转型参谋 支持远程 MCP 的 AI 客户端中查询，或从自己的 Agent 调用 HTTP API

## 售后服务

部署遇到问题，请联系响哥微信 **`im202505`**，也可以申请加入 **转型有术案例群**。

[打开售后服务页面（含微信二维码）](SUPPORT.md)

## 安装与自动接入

- **必须先注册个人账号**：[注册 / 登录](https://caseagent.cn/login.html)，再到 [个人密钥页面](https://caseagent.cn/transformation-advisor.html) 创建自己的密钥。
- 人工安装、千问办公、WorkBuddy、自定义 Agent、OpenClaw：阅读 [通用安装指南](INSTALL.md)。
- 让 Agent 自动读取并配置：从 [AGENTS.md](AGENTS.md) 开始；机器可读入口为 [llms.txt](llms.txt)。
- 本仓库配置的是远程服务，不需要下载案例库或启动本地案例服务器。读取这些文件不等于已经安装；需配置成功并通过连接检查。

复制这段文字给你的 AI：

> 请帮我接入转型参谋。读取 https://github.com/wikicc2013/zhuanxing-canmou 的 AGENTS.md 和 INSTALL.md，识别当前客户端与配置格式，保留已有配置并完成接入。必须先提醒我在 https://caseagent.cn/login.html 注册自己的账号，并在 https://caseagent.cn/transformation-advisor.html 创建个人密钥；不要替我注册或使用他人密钥。密钥通过客户端安全输入或本地环境变量填写，不要让我发到聊天里。先只做初始化与工具发现，不读取案例。完成后报告实际检查结果；需要人工启用连接器时指出具体步骤。

## 注册与密钥

1. 访问服务站 [http://caseagent.cn/](http://caseagent.cn/)，进入 [注册 / 登录页面](http://caseagent.cn/login.html) 注册自己的账号。
2. 登录后打开 `/transformation-advisor.html` 创建个人密钥。
3. 设置环境变量 `CASEAGENT_TOKEN`，不要提交密钥到 GitHub。

免费账号累计解锁150个不同项目案例，搜索返回的案例也计入解锁。详情、重复搜索、跨密钥查询同一稳定ID不重复计数。一次批量请求超额时整个批次不返回、不扣量，可减小limit。不同账号独立计数；精选库仍需要对应会员权益。账号封禁、密钥撤销和服务暂停仍会阻止访问。

## 账号与会员权益

通过GitHub接入转型参谋的用户，使用普通注册账号，新增的是MCP调用权限，**不自动成为付费会员**。其他功能与普通注册账号相同，不能因此解锁网站付费案例库、精选库或高级会员功能。

| 账号类型 | 案例调用额度 | 其他会员权益 |
| --- | --- | --- |
| 普通注册 / GitHub接入用户 | 免费试用150个不同案例 | 与普通注册账号相同 |
| 支付并开通相应案例会员 | 默认5000个不同案例 | 按实际购买套餐开通 |

只有支付并开通相应套餐后，才能获得对应的高级会员权益。注册、安装连接器、创建密钥或申请增加调用额度，都不等于购买会员，也不会自动提升会员等级。HTTP工具接口沿用同一账号和MCP工具权限，不额外授予网站会员权益。

## AI蒲公英会员

[AI蒲公英会员介绍](https://my.feishu.cn/wiki/M9Tyw5Kd8iIAmhknhN2cXC9hnVe)

支付并开通相应AI蒲公英案例会员后，默认开启 **5000 个不同案例的调用额度**；同一案例重复查询不重复扣量。额度不够，可点对点联系管理员申请增加。免费注册账号仍享有150个不同案例的试用额度。已有单独配置额度的账号以账号页面为准。

## MCP

地址：`https://caseagent.cn/api/transformation-advisor/mcp`

传输：Streamable HTTP，POST，JSON响应。请求头 `Authorization: Bearer <个人密钥>`。支持 initialize、tools/list、tools/call。协议版本2025-06-18。工具 search_projects、detail_projects，以及有权限时的 search_selected、detail_selected。客户端配置格式见 mcp.json，TOKEN_PLACEHOLDER 必须替换，环境变量替换规则由客户端决定。

已验证接入：千问办公、WorkBuddy、自定义 Agent（用户于2026-12-06确认）。可使用个人密钥接入案例参谋。

## HTTP API

POST `/api/caseagent/v1/call`，请求头同上并设置 Content-Type: application/json。

请求：`{"tool":"search_projects","arguments":{"query":"质检","limit":3}}`

详情：`{"tool":"detail_projects","arguments":{"id":"从搜索结果获取的ID"}}`

成功返回 `{ok,data,usage}`。额度不足返回HTTP429，提示前往 `/membership.html`；首版付款后的MCP额度由管理员确认并配置，不承诺自动充值。已购配置额度保留，响哥账号不限量。

运行 `python caseagent.py 质检` 获得案例证据包。将证据包交给你自己的模型，使用 SYSTEM_PROMPT.md 生成带来源的建议；本仓库不附带模型密钥或托管模型推理。

## 发布状态

本目录是可单独发布的开发者接入包，不含案例数据库、服务端源码及凭证。新增HTTP接口与免费额度需要服务端部署后才生效；GitHub提供接入代码和文档；
