# AIHelp 工具使用方法

## 需要工作流指导时，读取对应技能

- `aihelp-bug`：用于 bug 排查、根因分析、异常链路核查、证据闭环与排障结论输出。
- `aihelp-ship`：用于测试发版（test 分支 + localjenkins）与正式上线通知（禅道 + develop MR + 群文案）。本包不含 `aihelp-commit`；发版与构建走 ship，不要找 commit。

## MCP使用方法
- `aihelp-guide` 先做业务环境标准化，再按目标 MCP 工具要求映射成工具环境参数。
- 禁止把业务环境字符串直接原样传给 MCP；必须先完成工具环境映射。
- 同一个业务环境在不同 MCP 中，`env`、`group`、`apollo_url` 可能不同，必须分别确认。

### aihelp-elk MCP
- 查询运行日志时，使用 `aihelp-elk` MCP。
- 使用`aihelp-elk` MCP 必须确认好问题时间，按照时间区间搜索，避免返回大量噪音日志。

### aihelp-es MCP
- 查询业务 Elasticsearch（Cerebro / Kibana console / 直连 ES）时，使用 `aihelp-es` MCP。
- 应用运行日志仍走 `aihelp-elk`，不要用 `aihelp-es` 查日志。

> #### Service -> Index 对应表
>
> 找不到对应索引时自行推断。
>
> `customer`, `customer_crm` -> `logstash_dotnet_customer`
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

### aihelp-db MCP
- 做数据库查询时，使用 `aihelp-db` MCP；
- 使用 `test` 配置的环境，如果任务依赖数据库连接信息，直接通过项目`test`环境配置调用`aihelp-apollo mcp`获取配置。
- 非 `test` 配置的环境中的数据库 Apollo 值通常是环境内 DNS 或内网地址，默认当前机器不可连通，需要使用`aihelp-account mcp`获取数据库连接地址。

> `aihelp_ticket_stats_sharding`分表在`mariadb_slave`库。
>
> `bs_ticket`分表在`mysql_rpa_slave`/`mysql`库

### aihelp-account MCP
- 查询环境账号或凭据时，使用 `aihelp-account` MCP。
- 如果读取出来的账号是`姓名全拼`，密码是` 同wiki密码`，就读取环境变量`AGENT_AIHELP_BASIC_USER`和`AGENT_AIHELP_BASIC_PASS`。

> `test` -> group: `local_account`
> `aihelp` -> group: `aihelp_account`
> `intl_prerelease` -> group: `aihelp_account`
> `aihelpcn` -> group: `aihelpcn_account`
> `cn_prerelease` -> group: `aihelpcn_account`
> `aviagame` -> group: `new_aviagame_account`
> `bilibili` -> group: `blibili_account`
> `ml` -> group: `ml_aliyun_account`
> `aosu` -> group: `aosu_account`

#### ilocalize / go2global 账号规则

- ilocalize 是独立于 AIHelp 的项目体系，不使用上面的 AIHelp 环境账号组映射。
- ilocalize 国际环境相关的项目信息在 `ilocalize_account` 账号组下，不在 `aihelp_account`。
- ilocalize 只有 `local` 和 `国际` 两个环境；查询 ilocalize/go2global 的账号、项目、数据库、MongoDB、Consul 或其他环境信息时，优先从 `ilocalize_account` 查对应项，不要套用 AIHelp 国际环境账号组。

### aihelp-apollo MCP
- 查询 Apollo 配置时，使用 `aihelp-apollo` MCP。

> `test` -> `apollo_url`: 项目 `test` 配置中的 Apollo Portal；`env`: `test`
> `aihelp` -> `apollo_url`: `https://config.aihelp.net`；`env`: `pro`
> `intl_prerelease` -> `apollo_url`: `https://config.aihelp.net`；`env`: `uat`
> `aihelpcn` -> `apollo_url`: `https://config.aihelpcn.net`；`env`: `pro`
> `cn_prerelease` -> `apollo_url`: `https://config.aihelpcn.net`；`env`: `uat`
> `aviagame` ->`apollo_url`: `aihelp-account`MCP获取； `env`: `pro` 
> `bilibili` -> `apollo_url`: `aihelp-account`MCP获取；`env`: `pro`
> `ml` -> `apollo_url`: `aihelp-account`MCP获取；`env`: `pro`
> `aosu` -> `apollo_url`: `aihelp-account`MCP获取；`env`: `pro`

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
- 给出要发布的站点时，按 [publish-sites.md](publish-sites.md) 先读「后端所有服务列表」。

### jumpserver MCP

- 跳板机资产、执行或文件操作时，使用 `jumpserver` MCP。

### aihelp-langfuse MCP

- 查询 LLM 链路、trace 或 score 时，使用 `aihelp-langfuse` MCP。

### zabbix-mcp

- 查询监控主机、item、trigger、history 时，使用 `zabbix-mcp` MCP。

## 后台登录态

- 测试后台接口时，按 [env-policy.md](env-policy.md) 的后台地址打开对应环境，使用浏览器已有的登录态；未登录时请用户在浏览器登录。
- 操作前必须先从 `homeLoad` 返回中确认 `accountId`。确认前只打开页面，不调用其他接口，不点击任何操作。
- `accountId` 为 `98`：`test`、`aihelp`、`aihelpcn`、`intl_prerelease`、`cn_prerelease` 都可以直接操作。
- `accountId` 不是 `98` 或读不到：视为客户租户，立即停止，查询和修改都不执行。告诉用户当前环境、租户名、租户 ID 和要做的操作，得到明确同意后才能继续；同意只对这一次操作有效。
- `aviagame`、`bilibili`、`aosu` 是独立部署，任何租户（包括 `98`）都按上一条先确认。
- 每次操作前重新确认 `accountId`；不同环境的登录态互相独立，要分别确认。
- 单独调用接口时，请求头带 `appkey`（固定为 `aihelp`）、`nonce`、`timestamp`（毫秒）、`sign`。签名方法：请求参数（GET 取 query，其他取 JSON body）与前三项合并，按 key 排序拼成 `k=v&k=v`，对象和数组的值用紧凑 JSON，末尾直接接上 `md5(appkey + timestamp)`，再取一次小写 md5。
- 返回 `90023` 表示没有权限，不是登录失效。

## 钉钉

- 钉钉的操作都使用本机 `dws` CLI。

## Apifox

- Apifox 的操作都使用本机 `apifox` CLI。
