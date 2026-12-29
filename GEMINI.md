# AIHelp Bridge

This extension connects an agent to AIHelp Bridge.

Skills (activate by task):

- `aihelp-guide`: environment names, platform relationships, MCP routing
- `aihelp-bug`: bug investigation, evidence, graded conclusion
- `aihelp-ship`: test release and publish-site lookup
- `aihelp-zentao-note`: production MR and ZenTao delivery note

When the user mentions AIHelp troubleshooting, logs, tickets, or environments, follow `aihelp-guide` then `aihelp-bug`.
When the user asks to build or ship to test, or which sites to publish, follow `aihelp-ship`.
When the user asks for a production MR or a ZenTao delivery note, follow `aihelp-zentao-note`.

MCP 须连公司内网或 VPN。Gemini CLI 不会读取本机环境变量，必须在安装时填写 extension settings，或事后执行 `gemini extensions config aihelp-bridge`。值不要带 Basic / Bearer / AccessKey 前缀。

- `AIHELP_MCP_HOST`：MCP 网关主机名或 IP，不要 `http://` 和端口；向同事或内部文档索取
- `AIHELP_MCP_BASIC`：account/apollo/db/elk/es/wiki/jenkins/zentao 的 HTTP Basic，`echo -n 'user:password' | base64`
- `AIHELP_GITLAB_MCP_TOKEN`：公司 GitLab → Preferences → Access Tokens，权限含 `api`，只填 token
- `JUMPSERVER_MCP_ACCESSKEY`：JumpServer 个人中心 API Key，填 `id:secret`
- `AIHELP_LANGFUSE_MCP_BASIC`：Langfuse MCP 的 Base64(user:password)
