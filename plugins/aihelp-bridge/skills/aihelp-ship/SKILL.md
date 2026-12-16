---
name: aihelp-ship
description: AIHelp 测试发版与发布站点判断。合并开发分支到 test 分支、提 MR、触发 Jenkins 构建，以及根据代码改动判断该发布哪些站点。触发如「合并本周四开发分支构建 elva」「用 test_0709 构建」「只提 test MR」「这次改动要发哪些站点」。
metadata:
  teams: [developer]
compatibility: |
  测试发版需要：git、python3，以及 aihelp-gitlab、aihelp-jenkins MCP。
  判断发布站点需要：aihelp-wiki MCP。
---

# aihelp-ship

## 按意图读取

| 用户意图 | 读取 |
|----------|------|
| 合并开发分支到 test、提 test MR、构建站点、用 test_MMDD 构建 | [references/test-release.md](references/test-release.md) |
| 判断改动要发哪些站点 | [references/publish-sites.md](references/publish-sites.md) |

提正式上线的 MR、写禅道备注或上线备注时，使用 `aihelp-zentao-note`。

## 参考

- Jenkins job 固化表：[references/jenkins-jobs.md](references/jenkins-jobs.md)
- `Server_DotNetCore` 站点准确拼写：[references/dotnetcore-sites.md](references/dotnetcore-sites.md)

## 执行原则

1. 本地合并与推送只用 `scripts/git_local.py`。
2. GitLab、Jenkins 操作只用 MCP，鉴权由宿主的 MCP 配置或环境变量提供。
3. 门禁、冲突处理和构建参数以 [references/test-release.md](references/test-release.md) 为准。
