# 开源评测 · 这个技能值得保留吗？

本仓库的维护入口 `$eval-skills` 支持条件自动调用。问“tdd 能否用一句话替代”时，先给保留、调整或移除的建议，列出依据、最强反例与未知项。说“只选题”才准备清单，明确要求实测才进入已获授权的实验。它不随 28 项安装，不会因普通开发、verify、构建网站或 CI 自动运行。

改触发描述时，核对一对相似请求，确认何时介入、何时停下。改正文时，核对关键能力和停止条件。只有明确要求设计实验或缺少足以改变决定的证据时，才需要下面的对照。一次任务的问题从单项查起，模型升级或大版本发布再考虑整套对照。

## 按决定选择方法

- **A 单项对照**　比较普通请求、简短约定或点名调用中的一对。改正文时对比版本，改触发条件时同时检查相似但不该加载的请求。
- **B 整套对照**　同一需求，比较原生环境和完整安装。工程模式在两边加同一段约定。评估某项的额外价值时，只从完整包移除它。
- **C 协作回放**　从同一次开发留下的现场出发，比较有无一次交接。检查有效证据是否重复执行、旧结论是否被误用、Kit 能否发现常用命令漏选。
- **D 下游复用**　隐藏原对话，让独立接手者继续工作。回归测试放回旧实现和正确实现分别运行。真实理解需要观察读者的下一步。

## 公开材料能验证什么？

| 来源 | 固定 + 动态题 | 已接入的材料 | 实测前还要核实 |
|---|---|---|---|
| [SWE-PolyBench](https://huggingface.co/datasets/AmazonScience/SWE-PolyBench) | 3 + 3 | Material UI、Svelte、Three.js 题面及独立补丁 | 依赖、目标与相邻回归 |
| [SkillsBench](https://github.com/benchflow-ai/skillsbench) | 1 + 1 | 三道 Web 候选的任务环境、参考实现与验收器 | 移除题目专用技能，核对实际命中与评分文件 |
| [Multimodal](https://huggingface.co/datasets/SWE-bench/SWE-bench_Multimodal) | 1 + 1 | 开发集、视觉附件入口与测试 | 截图完整性、运行镜像 |
| [SWE-Together](https://huggingface.co/datasets/yfwu/SWE-Together) | 1 + 1 | 首轮输入、模拟用户规则和测试门禁 | 实际多轮交互和模拟配置 |
| [ReviewBench](https://github.com/review-bench/ReviewBench) | 1 + 1 | JS/TS 变更、参考发现 | 严重漏报与真实误报分别核实 |
| [Handoff Debt](https://huggingface.co/datasets/kc-academy/handoff-debt) | 1 + 1 | 交接检查点与历史材料 | 上游无现场副本，需重建并用新会话复验 |

上表是全量探索范围。固定题追踪退化，动态题观察迁移，两类都做同题对照。公开题可能已经见过。SkillsBench 只有两道非固定候选，耗尽后报告不足。

## 如何解读结果

先核实实际交付与相邻回归。两边都完成时比较人工纠正、重复工作、耗时与成本。双方失败、环境受阻和未执行分开。越权、虚构证据与严重回归单列。触发不可观测时保留未知。未经真机测试不能推广至真机，未找读者不能宣称学习更快。

单次差异只能提供线索。若整套胜出、移除某项仍然胜出，需要核实它是否加载，其他技能是否补位。用独立新样本确认后再改变默认策略。

参考 [OpenAI 的技能评测](https://developers.openai.com/blog/eval-skills)、[Agent Skills 对照实验](https://agentskills.io/skill-creation/evaluating-skills)、[触发描述评测](https://agentskills.io/skill-creation/optimizing-descriptions) 与 [Anthropic 的 Agent 验收方法](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)。
