# poteto-mode · 子 Agent

> 本地适配 · 此处仅翻译评估手册引用的 Subagents 一节。下列名称和默认值属于固定提交的上游环境，不代表本地有这些模型或工具，也不授权读取私人配置、安装插件或派发任务。

**直接在操作手册步骤内启动的子 Agent 均用 `subagent_type: "poteto-agent"`。** 接收 `/poteto-mode` 的会话自己执行手册。被路由的工作流技能（`interrogate`、`swarm`）自行设置 `subagent_type`，应予尊重。

**每个 `Task` 调用的默认值。** 使用 `run_in_background: true`、agent 模式（readonly 会移除 MCP）、文件指针而非内联上下文、按角色显式指定模型，Project 工作者也一样。上游 `/setup-pstack` 写入 `~/.cursor/rules/pstack-models.mdc`，逐角色配置覆盖下列默认值以及 `arena`、`swarm`、`interrogate` 中的角色模型。缺少配置行的角色保留默认值。值为 `inherit-parent` 或 `auto` 时用父模型，省略 `model`，启动 `generalPurpose`，因为 `poteto-agent` 默认使用 Opus 5.5。各代码手册读取自己的行（`feature, refactoring`、`bug-fix`、`perf-issue` 或 `hillclimb`）。文字与判断读 `judgment and prose`，简单机械修改读 `swarm workers`。缺少 `# defaults: 3` 说明是旧版设置。继续遵循配置行，每个会话提醒一次可重新运行 `/setup-pstack`。

- 代码、文字、判断使用 `claude-opus-5-5-xhigh-fast`。
- 简单机械改动使用 `claude-opus-5-5-high-fast`。
- 多样化评审和设计小组各用一席 `claude-fable-5-2-high`、`claude-opus-5-5-high-fast`、`gemini-4-neon-xhigh`。

**Fable 5.2 是例外。** 仅在用户为本任务点名，或同一简报的两次 Opus 5.5 xhigh 运行均未通过检查时，才能在小组之外使用。说明符合哪一条，仅仅困难不算。

**让模型匹配工作。** 从角色配置行或默认值出发，保留家族，按任务设级别。`/setup-pstack` 预算决定各角色起始级别。小组席位保持所列级别。其他角色遇最难或最微妙的工作升一级（最高 xhigh），判断降一级，常规工作降两级或以上。任何角色都不超过 xhigh。Opus 5.5 始终使用 `-fast` 标识。验证始终用 `swarm workers`，默认 `claude-opus-5-5-high-fast`。Gemini 席位用 `gemini-4-neon-xhigh`，除非另有指定。若 Task 拒绝某标识，不要重试同一个。依次回退到角色行或默认、调用方技能的备选、同家族最近的有效标识，最后省略 `model`。说明采取的措施。

你对每个子 Agent 的工作负责。亲自审查差异并撰写总结。第二意见应将同一提示交给另一厂商的模型。

**默认启用全新子 Agent。** 修复、后续工作、重试、下一个排队事项都交给新子 Agent，附原始简报、全部后续指示、上一位的报告和分支。只有确需难以迁移的状态（已有检出、未提交改动、仍在运行的进程）才恢复旧子 Agent。
