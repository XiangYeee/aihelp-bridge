---
name: aihelp-zentao-note
description: AIHelp ZenTao delivery note generator. Pushes the current feature branch to origin, creates or reuses a GitLab MR targeting the mainline branch (e.g., develop, release_b) as the AI Review link, verifies publish sites via Wiki 12908998, details concrete per-environment pre-release preparations (Apollo config/DB/scripts, omitting unused items), and outputs concise QA test points.（AIHelp 禅道备注生成技能。自动推送当前开发分支并创建/复用指向目标主线（如 develop、release_b）的 GitLab MR 作为 AI Review 链接，查 Wiki 核对上线站点，按实际变更给出分环境的上线前准备（Apollo 配置/数据库/脚本，无则省略）及测试点。当用户要求写禅道备注、提测说明、上线备注，或提正式上线 MR 时触发。）
---

# AIHelp ZenTao Note

本技能用于在提测或上线前，自动推送当前开发分支并创建指向目标主线的 GitLab MR，生成可直接粘贴到禅道的简洁标准化备注。

## 固定约束

1. **必须基于真实 Git 状态与差异**：先检查 `git branch --show-current`、`git status --short` 与 `git diff <target_base>...HEAD`。若有未提交改动，先提醒或确认是否提交后再推送。
2. **目标主线分支解析规则**（用户明确指定时优先使用用户指定的目标分支）：
   - 先确定上线环境，再按 `aihelp-guide` 的 [env-policy.md](../aihelp-guide/references/env-policy.md)「代码对照分支」取该环境的分支，其中发布 tag 的规则不用于 MR 目标。
   - 仓库默认分支用 `gitlab_project_get` 的 `default_branch` 判断。
   - 同一需求涉及多个仓库或环境时，每个仓库与目标分支各建一个 MR。
3. **上线站点必须核对 Wiki**：给出上线站点前，必须按 `aihelp-ship` 的 [publish-sites.md](../aihelp-ship/references/publish-sites.md) 核对；「需要.net8环境」这类全站常态说明不再输出，仅在「更新须知」存在其他特殊注意事项时一并附上。
4. **AI Review 为 GitLab MR 链接**：
   - 将当前开发分支推送到同名远端分支（`git push -u origin <feature_branch>`，严禁误推主线基线分支）。
   - 通过 `aihelp-gitlab` MCP 先用 `gitlab_mr_list` 检查是否已存在 `source=<feature_branch>`、`target=<target_mainline>` 且状态为 `opened` 的 MR；已存在则直接复用其 URL，不存在则调用 `gitlab_mr_create` 创建 MR 并取返回链接。
   - 备注中的 `AI Review：` 直接填写该 MR 链接（GitLab 机器人会自动在该 MR 下产出 Review 结果）；多个 MR 时逐行填写，并注明仓库或环境。
   - 只创建或复用该 MR，合并由用户决定。
5. **上线前准备必须先实查、只写缺口，且必须可直接照抄执行**：
   - 生成前必须先通过 `aihelp-apollo` MCP 或测试库（如 `SHOW CREATE TABLE`）实查现状，确认代码、SQL 与测试环境实际结构一致。
   - **全环境都要执行的项不要罗列环境清单**，仅在存在特殊环境差异时简要注明（如「测试环境已执行/已配置」）。
   - **禁止**输出「数据库变更：无」「脚本：无」等占位项；只列出**确实需要新增、修改或人工执行**的准备项。若无需任何人工操作，则「上线前准备」直接写「无」或省略。
   - **数据库 / DDL**：必须直接粘贴完整可执行 SQL 到备注中（不要只写文件路径），并标明执行时机（上线前 / 上线后）与目标库名；若测试环境已建表，须核对测试库实际表结构确保一致。
   - **Apollo 配置**：写清 `AppId`、`Cluster`、`Namespace`、`Key` 及具体新增/修改的字段与值（有特殊环境差异或上线后调整动作才注明）。
   - **PMS 权限与路由**：写清菜单归属、默认权限配置以及全部需配置的接口路由（HTTP 方法 + Path）。
   - **上线后调用接口 / 脚本**：写清 HTTP 方法、完整路径、预期返回值与具体作用（如注册的定时任务名与 Cron）。
6. **测试点必须基于实际已执行的测试**：
   - `测试点：` 只列出本次实际执行并通过的自测点（如实区分「测试环境实测」与「单元测试覆盖」），禁止把未实际验证过的场景写成已测。
   - 若尚未执行测试，须先运行相关单测/环境验证，或明确标注待测项。
7. **输出风格**：简体中文、简洁紧凑、无表情符号、无复杂表格，可直接复制到禅道备注框。

## 标准流程

1. **检查分支与提交状态**：获取当前分支名、远端 GitLab 项目路径（`group/project`）与目标主线分支。
2. **推送远端并创建/复用 MR**：
   - 执行 `git push -u origin <feature_branch>`。
   - 调用 `gitlab_mr_list` 查询已打开的同源同目标 MR；未找到时调用 `gitlab_mr_create` 创建 MR，拿到 `web_url`。
3. **核对上线站点**：结合 `git diff --name-only origin/<target>...HEAD`，按 [publish-sites.md](../aihelp-ship/references/publish-sites.md) 确定准确上线站点。
4. **排查上线前准备**：从 diff 中识别 Apollo 配置、环境变量、SQL/DDL、数据迁移脚本、发版先后顺序等准备项，分环境写清；不涉及的项直接省略。
5. **整理实际已测测试点**：汇总本次实际执行通过的环境实测与单元测试覆盖项（不编造未测场景）。
6. **按标准模板输出禅道备注**。

## 标准输出模板

```text
开发分支：<feature_branch>
上线站点：<site_name>
AI Review：<gitlab_mr_url>

上线前准备：
1. 数据库（上线前执行，目标库：<db_name>；有特殊环境状态时注明，如测试环境已执行）
<完整可执行 SQL>
2. Apollo 配置（上线前配置并发布；有特殊环境状态时注明）
- AppId：<app_id>
- Cluster：<cluster>
- Namespace：<namespace>
- Key：<key>
- 修改：<具体新增/修改的字段与值>
3. PMS 权限与路由（涉及新增接口/菜单时填写，否则省略）
- 菜单：<菜单位置与默认角色权限>
- 路由（<site_name>）：<逐条列出 HTTP 方法 + Path>
4. 上线后调用接口 / 脚本（涉及定时任务注册、刷数脚本等时填写，否则省略）
- 接口：<HTTP 方法 + 完整路径 + 预期返回>
- 作用：<具体注册/执行内容>
（若无任何准备项，直接写「无」；以上子项按实际涉及输出，未涉及的直接省略）

测试点：
1. 【测试环境实测】<实际验证通过的核心功能/异常用例>
2. 【单元测试覆盖】<单测覆盖的关键逻辑>
3. 【待 QA 联调验证】<如有受限于环境未真机实测的项，如实标注>
```
