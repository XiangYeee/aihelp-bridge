---
name: aihelp-zentao-note
description: AIHelp ZenTao delivery note generator. Pushes the current feature branch to origin, creates or reuses a GitLab MR targeting the mainline branch (e.g., develop, release_b) as the AI Review link, verifies publish sites via Wiki 12908998, details concrete per-environment pre-release preparations (Apollo config/DB/scripts, omitting unused items), and outputs concise QA test points.（AIHelp 禅道备注生成技能。自动推送当前开发分支并创建/复用指向目标主线（如 develop、release_b）的 GitLab MR 作为 AI Review 链接，查 Wiki 核对上线站点，按实际变更给出分环境的上线前准备（Apollo 配置/数据库/脚本，无则省略）及测试点。当用户要求写禅道备注、提测说明或上线备注时触发。）
---

# AIHelp ZenTao Note

本技能用于在提测或上线前，自动推送当前开发分支并创建指向目标主线的 GitLab MR，生成可直接粘贴到禅道的简洁标准化备注。

## 固定约束

1. **必须基于真实 Git 状态与差异**：先检查 `git branch --show-current`、`git status --short` 与 `git diff <target_base>...HEAD`。若有未提交改动，先提醒或确认是否提交后再推送。
2. **目标主线分支解析规则**（用户明确指定时优先使用用户指定的目标分支）：
   - 国际 / 国内常规迭代：`develop`（仓库无 `develop` 时取默认分支）。
   - B 站私有化：`release_B站`（无则 `release_b`）。
   - ML 私有化：`release_ml_cn`。
   - 欢忻私有化：`release_aviagame`。
   - 七人科技私有化：`release_aosu`。
3. **上线站点必须核对 Wiki**：给出上线站点前，必须用 `aihelp-wiki` 读取 page_id `12908998`（「后端所有服务列表」），按实际改动命中的工程列出准确站点名；该行「更新须知」非空时一并附上。
4. **AI Review 为 GitLab MR 链接**：
   - 将当前开发分支推送到同名远端分支（`git push -u origin <feature_branch>`，严禁误推主线基线分支）。
   - 通过 `aihelp-gitlab` MCP 先用 `gitlab_mr_list` 检查是否已存在 `source=<feature_branch>`、`target=<target_mainline>` 且状态为 `opened` 的 MR；已存在则直接复用其 URL，不存在则调用 `gitlab_mr_create` 创建 MR 并取返回链接。
   - 备注中的 `AI Review：` 直接填写该 MR 链接（GitLab 机器人会自动在该 MR 下产出 Review 结果）。
5. **上线前准备必须先实查、只写缺口（已配好且无需改动的不要写）**：
   - 生成前必须先通过 `aihelp-apollo` MCP（或对应 DB/环境检查工具）实查目标发布环境（如测试、国际正式/预发、国内正式/预发等）的配置与表结构现状。
   - **已存在且符合本次代码要求的配置/表，不要写进「上线前准备」**，避免冗余噪音。
   - **禁止**输出「数据库变更：无」「脚本：无」等占位项；只列出**确实需要新增、修改或人工执行**的准备项。若所有目标环境均已就绪、无需任何人工操作，则「上线前准备」直接写「无」或省略。
   - 对确实需要操作的 **Apollo 配置**：写清缺失/待改的环境、`AppId`、`Cluster`、`Namespace`、`Key` 及具体配置值或修改动作（含上线后是否需调整）。
   - 对确实需要执行的 **数据库 / DDL / 脚本**：写清环境、库名、SQL 或脚本路径及执行时机（上线前 / 上线后）。
6. **测试点必须基于实际已执行的测试**：
   - `测试点：` 只列出本次实际执行并通过的自测点（如实区分「测试环境实测」与「单元测试覆盖」），禁止把未实际验证过的场景写成已测。
   - 若尚未执行测试，须先运行相关单测/环境验证，或明确标注待测项。
7. **输出风格**：简体中文、简洁紧凑、无表情符号、无复杂表格，可直接复制到禅道备注框。

## 标准流程

1. **检查分支与提交状态**：获取当前分支名、远端 GitLab 项目路径（`group/project`）与目标主线分支。
2. **推送远端并创建/复用 MR**：
   - 执行 `git push -u origin <feature_branch>`。
   - 调用 `gitlab_mr_list` 查询已打开的同源同目标 MR；未找到时调用 `gitlab_mr_create` 创建 MR，拿到 `web_url`。
3. **核对上线站点**：结合 `git diff --name-only origin/<target>...HEAD` 与 Wiki `12908998` 确定准确上线站点。
4. **排查上线前准备**：从 diff 中识别 Apollo 配置、环境变量、SQL/DDL、数据迁移脚本、发版先后顺序等准备项，分环境写清；不涉及的项直接省略。
5. **整理实际已测测试点**：汇总本次实际执行通过的环境实测与单元测试覆盖项（不编造未测场景）。
6. **按标准模板输出禅道备注**。

## 标准输出模板

```text
开发分支：<feature_branch>
上线站点：<site_name>
AI Review：<gitlab_mr_url>
上线前准备：
- <仅列实际存在的项；例如 Apollo 配置需写清 环境 / AppId / Cluster / Namespace / Key / 各环境配置要求与上线后动作；数据库与脚本需写清 环境 / 库名 / 内容与执行时机；若无任何准备项可写「无」>
测试点：
1. <核心功能测试点>
2. <边界/异常/回归测试点>
```
