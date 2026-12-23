# AIHelp 工具使用方法

## 需要工作流指导时，读取对应技能

- `aihelp-bug`：用于 bug 排查、根因分析、异常链路核查、证据闭环与排障结论输出。
- `aihelp-ship`：用于测试发版（test 分支 + localjenkins），以及判断改动要发布哪些站点。
- `aihelp-zentao-note`：用于提正式上线的 MR，以及写禅道备注、提测说明和上线备注。

## MCP使用方法
- `aihelp-guide` 先做业务环境标准化，再按目标 MCP 工具要求映射成工具环境参数。
- 禁止把业务环境字符串直接原样传给 MCP；必须先完成工具环境映射。
- 同一个业务环境在不同 MCP 中，`env`、`group` 可能不同，必须分别确认。

### aihelp-elk MCP
- 查询运行日志时，使用 `aihelp-elk` MCP。
- 使用`aihelp-elk` MCP 必须确认好问题时间，按照时间区间搜索，避免返回大量噪音日志。

> #### Service -> Index 对应表
>
> 此表用于生产环境；查询前先用 `elk_plan` 取当前环境的实际索引，表中没有的服务以 `elk_plan` 返回为准。
>
> `customer`, `customer_crm` -> `logstash-dotnet_customer`
> 
> `automatic` -> `logstash-dotnet_automatic`
> 
> `vk`, `mailapi`, `mform`, `aihelp_ticket_webserver`, `internalapi`, `applets`, `facebook`, `facebookfeed`, `twitter`, `wechatopen`, `instagram`, `lineapi`, `whatsapp`, `thirdpartycommon`, `thirdpartyinternal`, `openapi` -> `logstash-dotnet_web_ticket`
> 
> `chat_refresh`, `elvaapi_chat`, `elvaapi_default`, `taskcenter`, `taskcenteropenapi`, `app_api` -> `logstash-dotnet_web_console`
> 
> `dataflow`, `refresh`, `dialogflow`, `fileservice`, `operation`, `crm`, `portal`, `stripewebhook` -> `logstash-dotnet_web_other`
> 
> `consumer`, `consumer_chatedit`, `consumerredistickettomongo`, `consumer_wxwork`, `consumer_ai`, `consumer_thirdparty` -> `logstash-dotnet_consumer`
> 
> `autonotification`, `jobcenter`, `etlclickhouse_other`, `etlclickhouse`, `taskcenter_consumer` -> `logstash-dotnet_consumer_other`
> 
> `logstash_consumer`, `webhookpush`, `discord_webhook`, `discord_client` -> `logstash-dotnet_consumer_edge`

### aihelp-es MCP
- 查询业务 Elasticsearch（Cerebro / Kibana console / 直连 ES）时，使用 `aihelp-es` MCP。
- 应用运行日志仍走 `aihelp-elk`，不要用 `aihelp-es` 查日志。

### aihelp-db MCP
- 做数据库查询时，使用 `aihelp-db` MCP；
- 使用 `test` 配置的环境，如果任务依赖数据库连接信息，直接通过项目`test`环境配置调用`aihelp-apollo mcp`获取配置。
- 非 `test` 配置的环境中的数据库 Apollo 值通常是环境内 DNS 或内网地址，默认当前机器不可连通，需要按 `aihelp-account` 条目连接：
  1. 用 `aihelp-account` MCP 找到对应环境的数据库条目，从备注取地址和端口。
  2. `connection` 传 `env`（环境名）、`account`（条目名）、`host`、`port`、`database`，账号密码由服务端读取。
- `test` 环境的数据库已在 `aihelp-account` 登记时，也按条目连接；未登记的，`connection` 传 `env`、`host`、`port`、`user`、`password`、`database`。
- 返回 `status=needs_rewrite` 时，按 `hint` 修改查询后重新提交；返回 `warning` 时，优先缩小查询范围。
- 非 `test` 环境的密码、密钥字段脱敏显示，这些字段直接按字段名查询；查配置表时，配置名和配置值两个字段一起查。

> `aihelp_ticket_stats_sharding`分表在`mariadb_slave`库。
>
> `bs_ticket`分表在`mysql_rpa_slave`/`mysql`库

### aihelp-account MCP
- 查询环境的条目名、地址、端口和用户名时，使用 `aihelp-account` MCP；`test` 环境同时返回密码。
- 登录需要密码而条目没有返回时，请用户自己登录。
- 如果读取出来的账号是`姓名全拼`，密码（`password` 或 `password_note`）是`同wiki密码`，表示使用个人账号登录；需要自行登录平台时，读取环境变量`AGENT_AIHELP_BASIC_USER`和`AGENT_AIHELP_BASIC_PASS`。

> `test` -> group: `local_account`
> `aihelp` -> group: `aihelp_account`
> `intl_prerelease` -> group: `aihelp_account`
> `aihelpcn` -> group: `aihelpcn_account`
> `cn_prerelease` -> group: `aihelpcn_account`
> `aviagame` -> group: `new_aviagame_account`
> `bilibili` -> group: `blibili_account`
> `aosu` -> group: `aosu_account`

#### ilocalize / go2global 账号规则

- ilocalize 是独立于 AIHelp 的项目体系，不使用上面的 AIHelp 环境账号组映射。
- ilocalize 国际环境相关的项目信息在 `ilocalize_account` 账号组下，不在 `aihelp_account`。
- ilocalize 只有 `local` 和 `国际` 两个环境；查询 ilocalize/go2global 的账号、项目、数据库、MongoDB、Consul 或其他环境信息时，优先从 `ilocalize_account` 查对应项，不要套用 AIHelp 国际环境账号组。

### aihelp-apollo MCP
- 查询 Apollo 配置时，使用 `aihelp-apollo` MCP。

- `env` 直接传标准化后的环境名：`test`、`aihelp`、`intl_prerelease`、`aihelpcn`、`cn_prerelease`、`aviagame`、`bilibili`、`aosu`，地址和登录由服务端处理。
- 非 `test` 环境的密码、密钥脱敏显示；核对不同环境的配置是否一致时，使用 `apollo_compare_key_between_envs`。

### aihelp-zentao MCP

- 拉取禅道信息（需求/Bug 的标题、字段、正文、评论、时间线）和正文配图时，优先使用 `aihelp-zentao` MCP，不要先打开禅道网页或用浏览器截图。
- 禅道需求有钉钉文档时，使用 `dws` CLI 获取文档内容。

### aihelp-gitlab MCP

- 查询 GitLab 仓库、分支、MR 或流水线时，使用 `aihelp-gitlab` MCP。
- 查服务器发布记录用 `gitlab_tags_list`。正式环境按 `message` 含「正式」、不含「B站」，再按 `message` 日期取最新 tag；B 站按 `message` 含「B站」。代码对照规则见 [env-policy.md](env-policy.md)。

### aihelp-jenkins MCP

- 测试发版、触发 localjenkins 构建时，转到 `aihelp-ship`，不要在 guide 里直接拼 job 名。
- 测试发版使用的 Jenkins 由 `aihelp-jenkins` MCP 对接（公司内网 Jenkins）。
- 排查 `test` 环境代码时，用该仓库对应 job **最近一次成功构建**的 `branch` 参数（见 [env-policy.md](env-policy.md)），不要用当前工作区分支。

### aihelp-wiki MCP

- 查询 wiki 时，使用 `aihelp-wiki` MCP。
- 给出要发布的站点时，按 `aihelp-ship` 的 [publish-sites.md](../../aihelp-ship/references/publish-sites.md) 先读「后端所有服务列表」。

### jumpserver MCP

- 跳板机资产、执行或文件操作时，使用 `jumpserver` MCP。

### aihelp-langfuse MCP

- 查询 LLM 链路、trace 或 score 时，使用 `aihelp-langfuse` MCP。

### zabbix-mcp

- 查询监控主机、item、trigger、history 时，使用 `zabbix-mcp` MCP。

## 钉钉

- 钉钉的操作都使用本机 `dws` CLI。

## Apifox

- Apifox 的操作都使用本机 `apifox` CLI。
