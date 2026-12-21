# 技能选型记录

以三阶段地图的 14 项为核心。其他入口仅评估，参考与别名不独立注册。优先、候选表示未来推荐顺序。原始文件链接均固定到本次评估提交。

| 取舍 | 入口 | 作者 | 价值及限制 |
|---|---|---|---|
| 核心 | [improve-codebase-architecture](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/improve-codebase-architecture/SKILL.md) | Matt Pocock | 找出散落在多处的业务逻辑，用改造前后对比说明重构的收益。 |
| 核心 | [retro](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/retro/SKILL.md) | Matt Pocock | 回看一次开发过程，指出哪些工具、文档或自动检查能让下次少走弯路。 |
| 核心 | [tdd](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/tdd/SKILL.md) | Matt Pocock | 从用户能观察到的错误出发，先写一条能失败的测试，再做让它通过的最小改动。 |
| 核心 | [to-spec](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/to-spec/SKILL.md) | Matt Pocock | 把讨论中已确定的需求整理成用户故事、行为规则和测试方案。 |
| 核心 | [to-tickets](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/to-tickets/SKILL.md) | Matt Pocock | 把计划拆成可独立演示的任务，标清每项开始前必须完成的工作。 |
| 核心 | [grilling](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/productivity/grilling/SKILL.md) | Matt Pocock | 把互相牵制的设计问题分轮问清楚。每个问题都给出建议，等你决定后再往下问。 |
| 核心 | [handoff](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/productivity/handoff/SKILL.md) | Matt Pocock | 提取已确认事实、证据位置和下一步，生成一份可在新会话中接着用的临时文档。 |
| 核心 | [bro](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/bro/SKILL.md) | Lauren Tan · Poteto | 把上一条解释改写得更短、更容易懂，方便直接转述给同事。 |
| 核心 | [correct](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/correct/SKILL.md) | Lauren Tan · Poteto | 找出反复出现的错误，优先改代码结构，让同一种错误更难再犯。 |
| 核心 | [create-verification-skill](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/create-verification-skill/SKILL.md) | Lauren Tan · Poteto | 从真实应用中找出启动、操作和检查方法，写成下次可复用的项目技能。 |
| 核心 | [in-your-own-words](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/in-your-own-words/SKILL.md) | Lauren Tan · Poteto | 让 AI 先说出它理解的目标，方便你在它动手前纠正误解。 |
| 核心 | [no-prose](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/no-prose/SKILL.md) | Lauren Tan · Poteto | 找出可以用工具强制执行的规则，标出哪些文字仍需保留或验证。 |
| 核心 | [reframe](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/reframe/SKILL.md) | Lauren Tan · Poteto | 把日常描述换成能查资料、选技术方案的术语，再用这些词重写需求。 |
| 核心 | [sharpen](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/sharpen/SKILL.md) | Lauren Tan · Poteto | 保留原来的任务范围，补上具体方法、对照实验和验收标准。 |
| 优先 | [code-review](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/code-review/SKILL.md) | Matt Pocock | 规范和规格双线独立审查，能发现达标却做错事的改动。完整模式依赖两个独立上下文、基线和规格。 |
| 优先 | [diagnosing-bugs](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/diagnosing-bugs/SKILL.md) | Matt Pocock | 为难复现 Bug 先建立可反复变红的反馈命令，再缩小范围、验证假设、加回归和清理。需能运行系统，人工兜底依赖 Bash 模板。 |
| 优先 | [prototype](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/prototype/SKILL.md) | Matt Pocock | 用一次性逻辑或 UI 原型解决可实验的分歧，弥补讨论无法给证据的空白。需保留两套模板并拆出临时分支提交权限。 |
| 优先 | [blast-radius](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/blast-radius/SKILL.md) | Lauren Tan · Poteto | 沿隐性依赖追查改动影响，运行代码证明最关键的安全假设。大改动另依赖 arena，输出引用 unslop。 |
| 优先 | [maintain-verification-skill](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/maintain-verification-skill/SKILL.md) | Lauren Tan · Poteto | 对现有验证地图逐项读源码并串行实测，区分文档漂移与产品缺陷。依赖项目验证入口及运行环境，开 PR 另需授权。 |
| 候选 | [research](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/research/SKILL.md) | Matt Pocock | 一手资料逐条引证，适合技术调研。原流程需要后台 Agent 和笔记落盘。 |
| 候选 | [to-questionnaire](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/productivity/to-questionnaire/SKILL.md) | Matt Pocock | 将决策缺口交给他人异步填写，适合跨团队澄清。个人场景直接访谈更短。 |
| 候选 | [benchmark-checklist](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/benchmark-checklist/SKILL.md) | Lauren Tan · Poteto | 逐项验证性能数字、瓶颈、误差和实际工作量。需有可重复基准和观测条件。 |
| 候选 | [how](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/how/SKILL.md) | Lauren Tan · Poteto | 面向接手者解释代码运行路径及归属，依赖只读子 Agent。 |
| 候选 | [why](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/why/SKILL.md) | Lauren Tan · Poteto | 从提交和讨论还原决策，区分作者说法和推断。历史缺失时须注明证据边界。 |
| 参考 | [codebase-design](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/codebase-design/SKILL.md) | Matt Pocock | 深模块词汇用于架构和 TDD，含依赖分类及替代接口设计，独立入口会重复。 |
| 参考 | [domain-modeling](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/domain-modeling/SKILL.md) | Matt Pocock | 领域词汇与 ADR 已纳入架构包，避免每次讨论都改文档。 |
| 参考 | [setup-matt-pocock-skills](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/setup-matt-pocock-skills/SKILL.md) | Matt Pocock | 三类跟踪器、标签及领域约定随规格与工单提供，避免自动改规则。 |
| 参考 | [writing-for-agents](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/productivity/writing-for-agents/SKILL.md) | Matt Pocock | 复盘用其指针、完成条件和精简方法，附技能机制指南。 |
| 参考 | [poteto-mode](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/poteto-mode/SKILL.md) | Lauren Tan · Poteto | 仅收录 no-prose 需要的 eval 手册，完整模式会路由多条工作流。 |
| 参考 | [principle-encode-lessons-in-structure](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-encode-lessons-in-structure/SKILL.md) | Lauren Tan · Poteto | 将重复教训落实为结构，已收进 no-prose。 |
| 别名 | [grill-with-docs](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/grill-with-docs/SKILL.md) | Matt Pocock | 原入口依次加载 grilling 和 domain-modeling。需记录术语时，显式选择访谈并参阅架构包领域指南。 |
| 别名 | [grill-me](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/productivity/grill-me/SKILL.md) | Matt Pocock | 原入口只调用 grilling，直接使用核心同名方法即可。 |
| 原则 | [principle-attack-the-premise](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-attack-the-premise/SKILL.md) | Lauren Tan · Poteto | 两次失败后质疑共同前提，适合排障而无需常驻。 |
| 原则 | [principle-boundary-discipline](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-boundary-discipline/SKILL.md) | Lauren Tan · Poteto | 入口集中校验，取决于项目边界和框架。 |
| 原则 | [principle-build-the-lever](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-build-the-lever/SKILL.md) | Lauren Tan · Poteto | 重复工作先造工具，成本回收应按任务判断。 |
| 原则 | [principle-exhaust-the-design-space](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-exhaust-the-design-space/SKILL.md) | Lauren Tan · Poteto | 并排试做多套方案，适合原型场景但成本较高。 |
| 原则 | [principle-experience-first](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-experience-first/SKILL.md) | Lauren Tan · Poteto | 从用户体验反推实现优先级，需产品判断。 |
| 原则 | [principle-explain-the-number](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-explain-the-number/SKILL.md) | Lauren Tan · Poteto | 解释量化指标的来源，适合并入性能检查阅读。 |
| 原则 | [principle-fix-root-causes](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-fix-root-causes/SKILL.md) | Lauren Tan · Poteto | 追到最早出错的位置，后续与排障技能一起评估。 |
| 原则 | [principle-foundational-thinking](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-foundational-thinking/SKILL.md) | Lauren Tan · Poteto | 先确定核心数据结构，适合作为设计检查项。 |
| 原则 | [principle-guard-the-context-window](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-guard-the-context-window/SKILL.md) | Lauren Tan · Poteto | 将大输出交由子 Agent 处理，受派发能力限制。 |
| 原则 | [principle-laziness-protocol](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-laziness-protocol/SKILL.md) | Lauren Tan · Poteto | 优先删减，和精简目标一致但无需单独命令。 |
| 原则 | [principle-make-operations-idempotent](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-make-operations-idempotent/SKILL.md) | Lauren Tan · Poteto | 重试收敛到同一状态，适合安装脚本等特定场景。 |
| 原则 | [principle-migrate-callers-then-delete-legacy-apis](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-migrate-callers-then-delete-legacy-apis/SKILL.md) | Lauren Tan · Poteto | 迁移调用方后删除旧 API，工单指南已有扩展与收缩策略。 |
| 原则 | [principle-minimize-reader-load](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-minimize-reader-load/SKILL.md) | Lauren Tan · Poteto | 减少阅读跳转，架构审查已关注局部性。 |
| 原则 | [principle-model-the-domain](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-model-the-domain/SKILL.md) | Lauren Tan · Poteto | 用结构表达领域状态，与领域建模资料互补。 |
| 原则 | [principle-outcome-oriented-execution](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-outcome-oriented-execution/SKILL.md) | Lauren Tan · Poteto | 按目标状态组织迁移，适用于大范围重写。 |
| 原则 | [principle-prove-it-works](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-prove-it-works/SKILL.md) | Lauren Tan · Poteto | 用真实产物验证，项目验证技能已覆盖主要行为。 |
| 原则 | [principle-redesign-from-first-principles](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-redesign-from-first-principles/SKILL.md) | Lauren Tan · Poteto | 设想从头设计再渐进交付，与架构深化部分重合。 |
| 原则 | [principle-separate-before-serializing-shared-state](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-separate-before-serializing-shared-state/SKILL.md) | Lauren Tan · Poteto | 并发写入先隔离共享状态，多执行者场景才需要。 |
| 原则 | [principle-sequence-verifiable-units](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-sequence-verifiable-units/SKILL.md) | Lauren Tan · Poteto | 分成可验证单元，工单切片已有对应入口。 |
| 原则 | [principle-subtract-before-you-add](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-subtract-before-you-add/SKILL.md) | Lauren Tan · Poteto | 先删除再新增，需要项目授权与具体上下文。 |
| 原则 | [principle-test-behavior-not-implementation](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-test-behavior-not-implementation/SKILL.md) | Lauren Tan · Poteto | 验证用户可观察行为，核心 TDD 已包含。 |
| 原则 | [principle-type-system-discipline](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-type-system-discipline/SKILL.md) | Lauren Tan · Poteto | 让非法状态无法表达，correct 已将类型列为防线。 |
| 暂缓 | [ask-matt](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/ask-matt/SKILL.md) | Matt Pocock | 技能路由由网站检索替代，减少常驻提示。 |
| 暂缓 | [implement-spec](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/implement-spec/SKILL.md) | Matt Pocock | 集成分支上按依赖图派发整份规格，涉及并行工作和远端写入。 |
| 暂缓 | [implement](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/implement/SKILL.md) | Matt Pocock | 承接工单、执行 TDD、提交和审查，自动串联与独立选择冲突。 |
| 暂缓 | [pr](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/pr/SKILL.md) | Matt Pocock | PR 正文模板实用，但范围窄，另有 Humanlayer 来源需审查。 |
| 暂缓 | [triage](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/triage/SKILL.md) | Matt Pocock | 工单及外部 PR 分诊依赖平台权限、角色标签和团队流程。 |
| 暂缓 | [wayfinder](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/wayfinder/SKILL.md) | Matt Pocock | 超长项目的决策地图需要长期维护工单状态，个人小项目负担大。 |
| 暂缓 | [wizard](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering/wizard/SKILL.md) | Matt Pocock | 为人工步骤生成 Bash 向导，跨平台成本高。 |
| 暂缓 | [claude-handoff](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/in-progress/claude-handoff/SKILL.md) | Matt Pocock | 实验性 Claude 后台接手会立即派发，保留可复核的 handoff。 |
| 暂缓 | [ea](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/in-progress/ea/SKILL.md) | Matt Pocock | 实验性助理长期记忆与通用工具箱隔离目标冲突。 |
| 暂缓 | [loop-me](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/in-progress/loop-me/SKILL.md) | Matt Pocock | 工作流访谈仍在实验区，与 grilling 重叠。 |
| 暂缓 | [perfect-docs](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/in-progress/perfect-docs/SKILL.md) | Matt Pocock | 实验性库文档结构指南，仅适合维护文档站。 |
| 暂缓 | [setup-ts-deep-modules](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/in-progress/setup-ts-deep-modules/SKILL.md) | Matt Pocock | 通过 dependency-cruiser 约束 TypeScript 模块，限定工具链。 |
| 暂缓 | [software-factory](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/in-progress/software-factory/SKILL.md) | Matt Pocock | 软件工厂设计词汇处于实验区，个人开发用不到整套服务模型。 |
| 暂缓 | [writing-beats](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/in-progress/writing-beats/SKILL.md) | Matt Pocock | 组织文章叙事节拍，属于创作实验。 |
| 暂缓 | [writing-fragments](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/in-progress/writing-fragments/SKILL.md) | Matt Pocock | 收集写作素材碎片，超出工程交付。 |
| 暂缓 | [writing-shape](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/in-progress/writing-shape/SKILL.md) | Matt Pocock | 按段塑造文章结构，未稳定且与工程任务关联弱。 |
| 暂缓 | [git-guardrails-claude-code](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/misc/git-guardrails-claude-code/SKILL.md) | Matt Pocock | Claude 专用 Git 钩子会改客户端配置。 |
| 暂缓 | [migrate-to-shoehorn](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/misc/migrate-to-shoehorn/SKILL.md) | Matt Pocock | 依赖 TypeScript 和 shoehorn，仅解决断言迁移。 |
| 暂缓 | [scaffold-exercises](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/misc/scaffold-exercises/SKILL.md) | Matt Pocock | 面向课程练习目录和特定 lint 约定。 |
| 暂缓 | [teach](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/productivity/teach/SKILL.md) | Matt Pocock | 教学需要学习记录和长期任务模板，按需单独评估。 |
| 暂缓 | [wait-what](https://github.com/mattpocock/skills/blob/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/productivity/wait-what/SKILL.md) | Matt Pocock | 对未被理解的回答重新表达，和 bro 意图接近。 |
| 暂缓 | [reproduce-and-fix-issues](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/automations/benny/skills/reproduce-and-fix-issues/SKILL.md) | Lauren Tan · Poteto | Benny 自动复现、修复和开 PR，依赖专用应用控制器。 |
| 暂缓 | [setup-benny](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/automations/benny/skills/setup-benny/SKILL.md) | Lauren Tan · Poteto | 配置 Benny 的团队自动化集成，安装范围过大。 |
| 暂缓 | [triage-issue-reports](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/automations/benny/skills/triage-issue-reports/SKILL.md) | Lauren Tan · Poteto | 依赖 Slack 工单来源和外部回复权限。 |
| 暂缓 | [architect](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/architect/SKILL.md) | Lauren Tan · Poteto | 先设计两组接口再选方案，架构包已含设计两次方法。 |
| 暂缓 | [arena](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/arena/SKILL.md) | Lauren Tan · Poteto | 多模型平行竞争与交叉评判依赖特定调度和模型配置。 |
| 暂缓 | [automate-me](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/automate-me/SKILL.md) | Lauren Tan · Poteto | 从个人工作习惯生成模式，需访问工作历史。 |
| 暂缓 | [create-formal-verification-skill](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/create-formal-verification-skill/SKILL.md) | Lauren Tan · Poteto | 为并发等关键行为建立形式化验证，需专业建模工具。 |
| 暂缓 | [figure-it-out](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/figure-it-out/SKILL.md) | Lauren Tan · Poteto | 为复杂任务自行设计长流程，增加编排和上下文。 |
| 暂缓 | [interrogate](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/interrogate/SKILL.md) | Lauren Tan · Poteto | 多模型对抗审查需 arena 和可执行证据，比双线审查更重。 |
| 暂缓 | [ketchup-video](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/ketchup-video/SKILL.md) | Lauren Tan · Poteto | 会话回顾视频依赖媒体工具和上下文素材。 |
| 暂缓 | [ketchup](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/ketchup/SKILL.md) | Lauren Tan · Poteto | 图文追赶会话进度，和 handoff、bro 部分重合。 |
| 暂缓 | [maintain-formal-verification-skill](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/maintain-formal-verification-skill/SKILL.md) | Lauren Tan · Poteto | 维护已有形式证明，先决条件是项目已具备证明体系。 |
| 暂缓 | [make-bot-ui](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/make-bot-ui/SKILL.md) | Lauren Tan · Poteto | 机器人交互设计针对特定产品表面。 |
| 暂缓 | [no-comments](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/no-comments/SKILL.md) | Lauren Tan · Poteto | 依赖专属审查者处理注释，需团队约定。 |
| 暂缓 | [poteto-help](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/poteto-help/SKILL.md) | Lauren Tan · Poteto | pstack 内部选型指南，网站已提供索引。 |
| 暂缓 | [principle-never-block-on-the-human](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/principle-never-block-on-the-human/SKILL.md) | Lauren Tan · Poteto | 自动推进偏好不能替用户决定权限和产品取舍。 |
| 暂缓 | [recall](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/recall/SKILL.md) | Lauren Tan · Poteto | 依赖历史聊天和工作记录，超出当前会话范围。 |
| 暂缓 | [reflect](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/reflect/SKILL.md) | Lauren Tan · Poteto | 从对话提取经验并改技能，与单向更新纪律不符。 |
| 暂缓 | [setup-pstack](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/setup-pstack/SKILL.md) | Lauren Tan · Poteto | 写入 pstack 专属模型规则，不做客户端配置。 |
| 暂缓 | [show-me-your-work](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/show-me-your-work/SKILL.md) | Lauren Tan · Poteto | 维护决策轨迹和转录审计，涉及个人记录。 |
| 暂缓 | [statechart](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/statechart/SKILL.md) | Lauren Tan · Poteto | TLA+ 或 Lean 证明与图表依赖独立工具链。 |
| 暂缓 | [swarm](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/swarm/SKILL.md) | Lauren Tan · Poteto | 多工作者分片调度需要并行运行及回收机制。 |
| 暂缓 | [tdd](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/tdd/SKILL.md) | Lauren Tan · Poteto | 同名技能专注廉价回归测试，避免与 Matt 的 TDD 重复注册。 |
| 暂缓 | [teach](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/teach/SKILL.md) | Lauren Tan · Poteto | 综合 how 和 why 自动教学，依赖多个入口。 |
| 暂缓 | [technical-writing](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/technical-writing/SKILL.md) | Lauren Tan · Poteto | 技术写作规范较重，复盘已含面向 Agent 的写作指南。 |
| 暂缓 | [typescript-best-practices](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/typescript-best-practices/SKILL.md) | Lauren Tan · Poteto | 限定 TypeScript，通用包保持语言无关。 |
| 暂缓 | [unslop](https://github.com/cursor/plugins/blob/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/unslop/SKILL.md) | Lauren Tan · Poteto | 行文润色与 no-prose 的工程约束审计目的不同，暂留外部。 |
