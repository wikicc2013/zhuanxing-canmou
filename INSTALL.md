# 转型参谋通用安装指南

## 1. 所有人先注册自己的账号

打开 https://caseagent.cn/login.html 注册并登录，再打开 https://caseagent.cn/transformation-advisor.html 创建个人密钥。每个人使用自己的账号和密钥，不共用公共密钥。注册、登录、验证码由本人完成。不要把密码或密钥发送到聊天、提交到GitHub或写入工单。

免费用量按账号累计解锁150个不同案例，重复查询不重复扣量；具体生效状态以服务端账号页面为准。额度不足时前往 https://caseagent.cn/membership.html ，首版额度调整由管理员确认。付费不由安装脚本自动执行。

[AI蒲公英会员介绍](https://my.feishu.cn/wiki/M9Tyw5Kd8iIAmhknhN2cXC9hnVe)：AI蒲公英案例会员默认开启5000个不同案例调用额度，重复查询不重复扣量；额度不够，可点对点联系管理员申请增加。已有单独配置的额度以账号页面为准。

## 2. 所有平台共用的连接参数

| 参数 | 内容 |
| --- | --- |
| 名称 | 转型参谋 / caseagent |
| 类型 | 远程 MCP / Streamable HTTP |
| 地址 | https://caseagent.cn/api/transformation-advisor/mcp |
| 认证 | Bearer Token |
| 请求头 | Authorization: Bearer 你的个人密钥 |
| 协议版本 | 2025-06-18 |

如果界面已有“Bearer Token”专用输入框，只填密钥本身；如果填写请求头，则值为 `Bearer ` 加密钥。密钥不是模型API Key，服务地址也不是OpenAI模型接口。客户端模型继续使用用户自己的配置。

## 3. 千问办公

用户已确认接入验证通过。打开当前版本的连接器/MCP服务管理入口，选择新增自定义远程服务，填写上表地址和认证参数，保存并启用。若支持JSON配置，可参考仓库mcp.json，将占位符替换为自己的密钥；不同版本入口名称可能不同，以实际界面为准。不假定千问办公和千问开放平台拥有相同菜单或配置文件路径。

让助手“列出转型参谋可用工具，不查询案例”。看见 search_projects 和 detail_projects 后才开始正式检索；精选库工具按账号权限出现。

## WorkBuddy

用户已确认接入验证通过。在连接器/MCP管理中新增自定义远程MCP，填上表参数并启用；支持JSON的入口可参考mcp.json。官方连接器文档支持 streamableHttp 与 headers 中的环境变量引用，但不同客户端形态的配置路径可能不同，不把IDE路径直接用于桌面办公版。

有文件配置能力的Agent应先确认当前客户端真实配置位置和格式，再使用下方脚本。配置文件保存后，如界面要求信任或启用，用户需在界面完成。

## 5. 自定义 Agent

优先通过MCP SDK连接上表端点：initialize → notifications/initialized → tools/list → tools/call。先发现工具schema再传参数。自定义工具也可调用README中的HTTP API；该接口是否可用取决于服务端部署状态，HTTP 404不代表账号错误。

你可以把 SYSTEM_PROMPT.md 作为业务提示词。正式查询按需求优先取10-20个案例；安装检查不执行search/detail，避免消耗案例额度。

## 6. OpenClaw

此路径基于官方文档整理，尚未实机验证。让OpenClaw先读取本仓库AGENTS.md。当前环境如果已有原生远程MCP连接器，使用上表参数；否则按OpenClaw官方提供的mcporter技能接入。

1. 检查当前环境是否已有mcporter及对应技能；缺少时按官方技能与当前运行环境的安装方式安装。不要把其他客户端的mcp.json直接写进openclaw.json。
2. 执行 `mcporter config --help` 和 `mcporter config add --help`，依据本机版本支持的格式添加caseagent，地址和Bearer认证使用上表参数，密钥从本地安全配置读取。不要把带密钥的命令回显到聊天或日志。
3. 执行 `mcporter list caseagent --schema` 检查工具发现。失败时根据错误处理，不把文件已写入当成连接成功。
4. 将已配置工具提供给当前OpenClaw Agent，并按其当前版本要求刷新或新开会话。

通用配置脚本仅用于明确兼容mcpServers格式的客户端，不负责写OpenClaw或mcporter配置。官方资料：[OpenClaw mcporter技能](https://github.com/openclaw/openclaw/blob/main/skills/mcporter/SKILL.md)、[OpenClaw技能说明](https://docs.openclaw.ai/tools/skills)。

## 7. Agent可执行的配置与检查脚本

需要Python 3.9及以上，无第三方依赖。在已下载仓库目录执行：

```text
python install.py --config <已确认的客户端JSON配置路径>
```

默认仅预览。确认目标格式支持 `mcpServers`、`type: streamableHttp` 和 `${CASEAGENT_TOKEN}` 环境变量引用后执行：

```text
python install.py --config <已确认的客户端JSON配置路径> --apply
```

脚本保留其他服务，先备份已有文件，冲突时停止，不把真实密钥写入配置。用户需在客户端运行环境或密钥管理器设置CASEAGENT_TOKEN；终端环境变量不会自动传给已打开的桌面应用。不支持变量替换的客户端，请在其安全输入框填密钥，不直接使用脚本模板。

检查连接：

```text
python install.py --check
```

优先从CASEAGENT_TOKEN读取密钥，否则在本地终端隐藏输入。只执行初始化和工具发现，不查询案例，不发送密钥到其他域名，不自动跟随重定向。检查通过仅证明服务连接可用，仍需确认目标客户端本身启用并能发现工具。

## 8. 常见问题与验收

- 401：密钥缺失、过期或撤销；本人重新获取密钥。
- 403：账号/服务权限或来源不允许；查看账号状态并联系管理员，不关闭安全校验。
- 429：查看错误提示，区分调用频率与案例额度；额度不足时提示付费入口，不反复重试。
- 404：检查端点和服务端部署情况。
- 配置完成但工具不可见：检查环境变量是否传入、连接器是否启用、是否需要刷新会话。

验收报告应包含：客户端与版本（能识别时）、配置位置、连接检查结果、发现的工具名称、需要用户完成的步骤。不得展示密钥。千问办公、WorkBuddy、自定义Agent为用户确认验证；OpenClaw为文档接入路线，不能标成已实测。

官方参考：[WorkBuddy连接器](https://open.workbuddy.cn/docs/connector)、[WorkBuddy连接器管理](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Connector)。

GitHub接入不等于付费会员：普通注册账号仅增加MCP调用权限（150个不同案例试用），其他能力与普通注册账号相同。只有支付并开通相应套餐后，才享有对应高级会员权益；案例会员默认5000个不同案例。创建密钥、安装或申请增加调用额度不提升会员等级。HTTP工具接口与MCP共用权限，不额外解锁网站会员功能。

## 售后服务与案例群

部署或接入遇到问题，请联系响哥微信 **`Im202505`**，也可以申请加入 **转型有术案例群**。查看 [售后服务页面与微信二维码](SUPPORT.md)。
