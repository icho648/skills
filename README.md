# skills

28 个独立的中文 AI 工程技能。全部可手动调用，其中 25 个允许按条件自动调用，research、arena 和 skills-help 仅手动。

[在线工作流地图](https://icho648.github.io/skills/) · [安装与卸载](docs/installation.md) · [为什么这样选](docs/architecture.md) · [102 项上游选型](docs/skill-selection.md) · [维护](docs/maintenance.md)

[自动工作流](https://icho648.github.io/skills/#flow)展示 7 个可随任务介入的技能和 4 个由本轮 verify 按需交接的技能。另有 14 个按明确意图匹配的技能，例如“把这份 PRD 拆成工单”。[3 个需要点名](https://icho648.github.io/skills/#manual-only)的技能保留显式调用。所有入口都能独立安装和手动使用。

[什么时候手动调用](https://icho648.github.io/skills/#intents)按澄清需求、调研与设计、开发与重构、审查与验收、交接与复盘、随时可用六个区域展示全部 28 项。每个技能标出适合点名的具体时机，点击可查看调用与回复示例。分区不改变安装目录、安装阶段或自动调用条件。

[手动技能库](https://icho648.github.io/skills/#map)可按工程保障、项目认知、专项能力和个人工作习惯筛选。每个技能都说明它解决的具体问题。主要价值与调用方式相互独立。

不确定用什么时，试试 [skills-help](https://icho648.github.io/skills/#skill/skills-help)。例如 `$skills-help 刚接手聊天模块，想读懂发送流程，先用哪个？` 支持斜杠命令的客户端可用 `/skills-help`。它只给建议，已明确要做什么时直接提出即可。

[工程模式](docs/engineering-mode.md)提供可选的交付约定。日常按需自动介入，要让同事复跑时可把约定附在需求后。

[开源评测](docs/evaluation.md) · [28 项评测分工](docs/findings.md) · [维护协议](evals/README.md) · [外部来源](evals/sources.yaml) · [固定基准](evals/baseline.yaml)

仅供本仓库维护的 [`$eval-skills`](.agents/skills/eval-skills/SKILL.md) 支持按维护意图自动调用，也能手动点名，不随安装器分发。例如“看看 tdd 能不能用一句话替代”先给去留建议、依据、最强反例和未知项，“为 tdd 选题”只准备清单。要求实测才在已授权条件下执行。

[模型升级时如何复审 28 个技能](docs/evolution.md)逐项区分通用能力、项目事实和个人约定，并给出正反例。评估不改变收录范围。

```mermaid
flowchart LR
  A["理解需求"] --> B["编码实施"] --> C["verify · 交付验收"] --> D["交付结果"]
  A -. 术语冲突 .-> M["domain-modeling"]
  A -. 关键交互分歧 .-> F["prototype"]
  B -. 重要结构取舍 .-> G["architect"]
  B -. 行为可测 .-> T["tdd"]
  B -. 同根因重复错误 .-> R["correct"]
  T -. 复用证据 .-> C
  C -. 实现疑点 .-> V["code-review"]
  C -. 兼容性风险 .-> X["blast-radius"]
  C -. 规则反例风险 .-> E["check-edge-cases"]
  C -. 验证缺口 .-> K["verification-kit"]
  C -- 需要修复 --> B
  D -. 明显返工 .-> P["retro"]
```

[手动技能库](https://icho648.github.io/skills/#map)按五种意图推荐入口。可以直接搜索名称、用途、正文或配套资料，按阶段和主要来源缩小范围。点击中间的技能查看调用示例、使用条件、随包资料、中文工作流及上游原文。两侧气泡展示其他上游方法的取舍，包括已经融合的部分。手机上点仓库下方的「其余」按钮展开。

[选型记录](https://icho648.github.io/skills/#selection)保留两方全部 102 个入口的评估。下载仓库后双击 [docs/index.html](docs/index.html) 即可离线使用。示例仅用于说明，网页不会运行技能或发送提示词。

### 验收怎样间接调用技能

| verify 发现的缺口 | 可交接给 | 返回内容 |
|---|---|---|
| 实现可能遗漏需求或违反项目约定 | code-review | 只读核对实现，说明证据和待核实风险 |
| 兼容性取决于旧数据、调用方或运行环境 | blast-radius | 受影响的路径和最小补验建议 |
| 已知时序或边界可能破坏关键规则，现有证据不足 | check-edge-cases | 低成本隔离重放，返回最小反例或实际覆盖边界 |
| 验证入口缺失、漏选或失效 | verification-kit | 每轮最多合并交接一次，返回诊断或获授权的维护结果 |

主 Agent 统一核对结果。四个分支都可以手动发起，自动介入时不得递归派发。已有证据充分时可全部跳过。tdd 的测试结果可供验收复用。查阅测量规则或使用已融合的方法也不等于启动专项技能。首页可展开「哪些方法会被一起用到？」查看这些参考。

## 快速安装

在仓库根目录用 Python 3.10+ 执行。仅安装技能无需额外依赖。

```bash
python3 scripts/install.py --target ~/.agents/skills --dry-run
python3 scripts/install.py --target ~/.agents/skills
```

也可只装一个技能或一个阶段，按名称卸载。

```bash
python3 scripts/install.py --target ~/.agents/skills --skill grilling
python3 scripts/install.py --target ~/.agents/skills --stage design
python3 scripts/uninstall.py --target ~/.agents/skills --skill grilling
```

按需把目标改为 `~/.claude/skills`、`~/.cursor/skills` 或 `~/.qoder/skills`。不要把同一技能重复安装到客户端同时扫描的多个目录。安装器只复制完整目录并记录摘要，不会改全局规则，也可手工复制 `skills/<名称>/`。安装前用 `--dry-run` 查看每项策略。由旧版升级时，先阅读[旧入口迁移](docs/installation.md)。安装器不会静默删除已合并的两个旧入口。

## 三个阶段与跨阶段帮助

| 阶段 | 入口 | 用途 | 调用 |
|---|---|---|---|
| 需求设计 | [in-your-own-words](skills/in-your-own-words/SKILL.md) | 复述需求，确认目标 | 意图匹配 · 先复述一下你理解的需求。 |
| 需求设计 | [reframe](skills/reframe/SKILL.md) | 给模糊问题找到准确叫法 | 意图匹配 · 这种保存行为专业上怎么描述？ |
| 需求设计 | [sharpen](skills/sharpen/SKILL.md) | 把任务写到可以验收 | 意图匹配 · 把这个提示词改得更容易验收。 |
| 需求设计 | [grilling](skills/grilling/SKILL.md) | 分轮追问关键决策 | 意图匹配 · 逐项追问我，把方案定下来。 |
| 需求设计 | [grill-with-docs](skills/grill-with-docs/SKILL.md) | 追问并记录设计决定 | 意图匹配 · 边讨论边把设计决定记下来。 |
| 需求设计 | [to-questionnaire](skills/to-questionnaire/SKILL.md) | 整理一份可转发的问卷 | 意图匹配 · 把待确认的事整理成给产品的问卷。 |
| 需求设计 | [research](skills/research/SKILL.md) | 带着出处调查技术问题 | 仅手动 |
| 需求设计 | [prototype](skills/prototype/SKILL.md) | 用原型比较交互方案 | 工作流介入 · 关键设计分歧能用低成本隔离演示验证 |
| 需求设计 | [architect](skills/architect/SKILL.md) | 比较模块边界和接口 | 工作流介入 · 跨模块边界、共享状态或并发协调需要重要取舍 |
| 需求设计 | [domain-modeling](skills/domain-modeling/SKILL.md) | 核对术语和业务状态 | 工作流介入 · 业务术语或状态规则可能冲突时只读核对 |
| 计划实施 | [to-tickets](skills/to-tickets/SKILL.md) | 拆工单，标出先后顺序 | 意图匹配 · 把这份 PRD 拆成可验收的工单。 |
| 计划实施 | [arena](skills/arena/SKILL.md) | 独立比较多套候选方案 | 仅手动 |
| 计划实施 | [tdd](skills/tdd/SKILL.md) | 测试先行，保护行为 | 工作流介入 · 授权开发且行为可测时，按成本小步回归 |
| 计划实施 | [teach](skills/teach/SKILL.md) | 带我读懂这个模块 | 意图匹配 · 带我读懂消息从发送到渲染的过程。 |
| 计划实施 | [bro](skills/bro/SKILL.md) | 把技术解释说成大白话 | 意图匹配 · 上一段说得太专业，换成大白话。 |
| 计划实施 | [handoff](skills/handoff/SKILL.md) | 给下个会话留交接单 | 意图匹配 · 整理一份给下个会话的交接单。 |
| 计划实施 | [ketchup](skills/ketchup/SKILL.md) | 快速了解进度和待决事项 | 意图匹配 · 我回来了，进展如何，哪些事等我定？ |
| 复盘审核 | [verify](skills/verify/SKILL.md) | 验收这次改动 | 工作流介入 · 授权开发收尾，纯文字无额外影响和必测项时直接核对 |
| 复盘审核 | [verification-kit](skills/verification-kit/SKILL.md) | 创建或维护模块验证流程 | 验收交接 · 仅由本轮 verify 交接具体验证缺口 |
| 复盘审核 | [check-edge-cases](skills/check-edge-cases/SKILL.md) | 用最短反例检验业务规则 | 验收交接 · 仅由本轮 verify 交接，关键规则有未覆盖的时序或边界风险 |
| 复盘审核 | [code-review](skills/code-review/SKILL.md) | 审查改动是否正确 | 验收交接 · 仅由本轮 verify 交接只读审查 |
| 复盘审核 | [blast-radius](skills/blast-radius/SKILL.md) | 追踪改动影响了谁 | 验收交接 · 仅由本轮 verify 交接影响分析 |
| 复盘审核 | [benchmark-checklist](skills/benchmark-checklist/SKILL.md) | 核实性能改善是否成立 | 意图匹配 · 这份数据能证明提速了 30% 吗？ |
| 复盘审核 | [improve-codebase-architecture](skills/improve-codebase-architecture/SKILL.md) | 找出值得重构的模块 | 意图匹配 · 这个模块经常改七处，值得重构吗？ |
| 复盘审核 | [retro](skills/retro/SKILL.md) | 复盘这次开发为什么卡住 | 工作流介入 · 收尾有明确受阻或返工信号时只读复盘 |
| 复盘审核 | [correct](skills/correct/SKILL.md) | 防止同类错误再发生 | 工作流介入 · 两个独立实例同根因，且有授权、能局部修复并验证 |
| 复盘审核 | [no-prose](skills/no-prose/SKILL.md) | 审计指令，判断哪些能删 | 意图匹配 · 审一下这些 Agent 指令哪些可以省。 |
| 跨阶段通用 | [skills-help](skills/skills-help/SKILL.md) | 推荐最小下一步，给出可直接使用的请求 | 仅手动 |

简短需求可以直接交给 Agent。复杂讨论可手动用 `grill-with-docs` 追踪决定和依赖。`tdd` 保护开发过程，`verify` 在收尾复用有效结果，按风险补缺口。视觉一致性只在有要求时对照可信基准。缺少实机结果就标明未验证。

支持的客户端可用 `$名称` 或 `/名称` 显式调用。允许隐式调用仅代表客户端可以选择技能，触发条件仍依赖模型判断。不会因此授予远端写入、发布、派发或读取私有历史的权限。

## 维护与验证

```bash
python3 scripts/check-updates.py
python3 scripts/update-upstream.py --source mattpocock --apply
python3 scripts/update-upstream.py --source poteto --apply
```

第一条只读。后两条分别显式更新英文快照。变更会标为待复核，不重写翻译。核对[翻译规则](docs/translation.md)和[更新流程](docs/maintenance.md)后才重新构建。更新只从两个官方上游读取，不从下游收集数据。

```bash
python3 -m pip install -r requirements-dev.txt
python3 scripts/validate.py
python3 scripts/build-docs.py
python3 -m unittest discover -s tests
python3 -m playwright install chromium --only-shell
python3 tests/browser.py
```

## 来源与致谢

感谢 [Matt Pocock](https://github.com/mattpocock/skills/tree/6634aff3416b6cd9cc6ac825ab68349096ff35eb) 与 [Lauren Tan（Poteto）](https://github.com/cursor/plugins/tree/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack) 公开他们的工程实践。14 项核心技能的阶段划分来自[视频](https://www.bilibili.com/video/BV1vfyczoE7U)对应的已确认清单。首版按此清单选择 14 项，未逐帧核验视频。评估范围包括 Matt 的实验性技能和 pstack 的 Benny 自动化入口。

[来源锁](upstream/sources.lock.json)记录每份原件及对应译文。[第三方声明](THIRD_PARTY_NOTICES.md)保留各自 MIT 许可与版权。仓库原创部分使用 [MIT](LICENSE)。
