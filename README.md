# skills

27 个独立的中文 AI 工程技能。全部可手动调用，其中 9 个允许在特定条件下自动介入。

[在线工作流地图](https://icho648.github.io/skills/) · [安装与卸载](docs/installation.md) · [为什么这样选](docs/architecture.md) · [102 项上游选型](docs/skill-selection.md) · [维护](docs/maintenance.md)

[自动工作流](https://icho648.github.io/skills/#flow)展示从需求到交付的主线。虚线表示任务可直接触发的技能，金色分支表示只有 verify 能在本轮按需间接调用的三个入口。直接触发共 6 项，包含以学习为目标的 teach。图中展示设计规则，实际调用由客户端、模型和授权决定。

[首页的仅手动技能](https://icho648.github.io/skills/#manual-only)按五种使用意图列出其余 18 个入口。点击中文用途或技能名即可查看调用示例与正文。

```mermaid
flowchart LR
  A["理解需求"] --> B["编码实施"] --> C["verify · 交付验收"] --> D["交付结果"]
  A -. 术语冲突 .-> M["domain-modeling"]
  B -. 行为可测 .-> T["tdd"]
  B -. 同根因重复错误 .-> R["correct"]
  T -. 复用证据 .-> C
  C -. 实现疑点 .-> V["code-review"]
  C -. 兼容性风险 .-> X["blast-radius"]
  C -. 验证缺口 .-> K["verification-kit"]
  C -- 需要修复 --> B
  D -. 明显返工 .-> P["retro"]
  Q["明确以学习为目标"] --> U["teach"]
```

[手动技能库](https://icho648.github.io/skills/#map)按五种意图推荐入口。可以直接搜索名称、用途、正文或配套资料，按阶段和主要来源缩小范围。点击中间的技能查看调用示例、使用条件、随包资料、中文工作流及上游原文。两侧气泡展示其他上游方法的取舍，包括已经融合的部分。手机上点仓库下方的「其余」按钮展开。

[选型记录](https://icho648.github.io/skills/#selection)保留两方全部 102 个入口的评估。下载仓库后双击 [docs/index.html](docs/index.html) 即可离线使用。示例仅用于说明，网页不会运行技能或发送提示词。

### 验收怎样间接调用技能

| verify 发现的缺口 | 可交接给 | 返回内容 |
|---|---|---|
| 实现可能遗漏需求或违反项目约定 | code-review | 只读核对实现，说明证据和待核实风险 |
| 兼容性取决于旧数据、调用方或运行环境 | blast-radius | 受影响的路径和最小补验建议 |
| 验证入口缺失、漏选或失效 | verification-kit | 每轮最多合并交接一次，返回诊断或获授权的维护结果 |

主 Agent 统一核对结果。三个分支都可以手动发起，自动介入时不得递归派发。已有证据充分时可全部跳过。tdd 的测试结果可供验收复用。查阅测量规则或使用已融合的方法也不等于启动专项技能。首页可展开「哪些方法会被一起用到？」查看这些参考。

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

## 三个阶段

| 阶段 | 入口 | 用途 | 调用 |
|---|---|---|---|
| 需求设计 | [in-your-own-words](skills/in-your-own-words/SKILL.md) | 复述需求，确认目标 | 仅手动 |
| 需求设计 | [reframe](skills/reframe/SKILL.md) | 给模糊问题找到准确叫法 | 仅手动 |
| 需求设计 | [sharpen](skills/sharpen/SKILL.md) | 把任务写到可以验收 | 仅手动 |
| 需求设计 | [grilling](skills/grilling/SKILL.md) | 分轮追问关键决策 | 仅手动 |
| 需求设计 | [grill-with-docs](skills/grill-with-docs/SKILL.md) | 追问并记录设计决定 | 仅手动 |
| 需求设计 | [to-questionnaire](skills/to-questionnaire/SKILL.md) | 整理一份可转发的问卷 | 仅手动 |
| 需求设计 | [research](skills/research/SKILL.md) | 带着出处调查技术问题 | 仅手动 |
| 需求设计 | [prototype](skills/prototype/SKILL.md) | 用原型比较交互方案 | 仅手动 |
| 需求设计 | [architect](skills/architect/SKILL.md) | 比较模块边界和接口 | 仅手动 |
| 需求设计 | [domain-modeling](skills/domain-modeling/SKILL.md) | 核对术语和业务状态 | 条件式自动 · 业务术语或状态规则可能冲突时只读核对 |
| 计划实施 | [to-tickets](skills/to-tickets/SKILL.md) | 拆工单，标出先后顺序 | 仅手动 |
| 计划实施 | [arena](skills/arena/SKILL.md) | 独立比较多套候选方案 | 仅手动 |
| 计划实施 | [tdd](skills/tdd/SKILL.md) | 测试先行，保护行为 | 条件式自动 · 授权开发且行为可测时，按成本小步回归 |
| 计划实施 | [teach](skills/teach/SKILL.md) | 带我读懂这个模块 | 条件式自动 · 明确以学习为最终目标时只读讲解 |
| 计划实施 | [bro](skills/bro/SKILL.md) | 把技术解释说成大白话 | 仅手动 |
| 计划实施 | [handoff](skills/handoff/SKILL.md) | 给下个会话留交接单 | 仅手动 |
| 计划实施 | [ketchup](skills/ketchup/SKILL.md) | 快速了解进度和待决事项 | 仅手动 |
| 复盘审核 | [verify](skills/verify/SKILL.md) | 验收这次改动 | 条件式自动 · 授权开发收尾，按风险补低成本检查 |
| 复盘审核 | [verification-kit](skills/verification-kit/SKILL.md) | 创建或维护模块验证流程 | 条件式自动 · 仅由本轮 verify 交接具体验证缺口 |
| 复盘审核 | [check-edge-cases](skills/check-edge-cases/SKILL.md) | 用最短反例检验业务规则 | 仅手动 |
| 复盘审核 | [code-review](skills/code-review/SKILL.md) | 审查改动是否正确 | 条件式自动 · 仅由本轮 verify 交接只读审查 |
| 复盘审核 | [blast-radius](skills/blast-radius/SKILL.md) | 追踪改动影响了谁 | 条件式自动 · 仅由本轮 verify 交接影响分析 |
| 复盘审核 | [benchmark-checklist](skills/benchmark-checklist/SKILL.md) | 核实性能改善是否成立 | 仅手动 |
| 复盘审核 | [improve-codebase-architecture](skills/improve-codebase-architecture/SKILL.md) | 找出值得重构的模块 | 仅手动 |
| 复盘审核 | [retro](skills/retro/SKILL.md) | 复盘这次开发为什么卡住 | 条件式自动 · 收尾有明确受阻或返工信号时只读复盘 |
| 复盘审核 | [correct](skills/correct/SKILL.md) | 防止同类错误再发生 | 条件式自动 · 两个独立实例同根因，且有授权、能局部修复并验证 |
| 复盘审核 | [no-prose](skills/no-prose/SKILL.md) | 审计指令，判断哪些能删 | 仅手动 |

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
