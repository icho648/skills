# skills

14 个独立的中文 AI 工程技能。遇到问题时挑一个手动使用，简单任务可以直接实现和验证。

[在线工作流地图](https://icho648.github.io/skills/) · [安装与卸载](docs/installation.md) · [为什么这样选](docs/architecture.md) · [102 项上游选型](docs/skill-selection.md) · [维护](docs/maintenance.md)

选择场景后，主轴会高亮建议使用的技能。点开彩色卡片，先看如何提问和可能得到的回答，再对照阅读技能原文与译文。每个示例都附有上游用法或案例链接。回复为演示，网站不会运行技能或发送提示词。

两侧气泡按主要用途与中间三个阶段对齐，通用工具和原则单列为「跨阶段通用」。搜索会包含折叠项，[选型记录](https://icho648.github.io/skills/#selection)可按阶段和取舍组合筛选。点击卡片或气泡均可查看本仓库的取舍理由和使用建议。核心技能的示例下方直接展示理由，也可以点「取舍理由 ↓」跳转。星标表示优先推荐。手机上点仓库下方的「其余」按钮展开。需要离线使用时，下载仓库并双击 [`docs/index.html`](docs/index.html) 即可，无需启动服务器。

```mermaid
flowchart LR
  A["01 需求设计 · 6<br/>确认目标 · 讨论取舍 · 写规格"] --> B["02 计划实施 · 4<br/>验证 · TDD · 交接"]
  B --> C["03 复盘审核 · 4<br/>纠错 · 精简规则 · 深化模块"]
  B -. 需求偏差 .-> A
  C -. 改进后重验 .-> B
  B -. 验证失败 .-> B
  style A fill:#ffe182,color:#152132
  style B fill:#c4dcff,color:#152132
  style C fill:#fff7dd,color:#152132
```

## 快速安装

在仓库根目录用 Python 3.10+ 执行。仅安装技能无需额外依赖。

```bash
python3 scripts/install.py --target ~/.agents/skills --dry-run
python3 scripts/install.py --target ~/.agents/skills
```

只装一个或一个阶段，或卸载一个：

```bash
python3 scripts/install.py --target ~/.agents/skills --skill grilling
python3 scripts/install.py --target ~/.agents/skills --stage design
python3 scripts/uninstall.py --target ~/.agents/skills --skill grilling
```

按需把目标改为 `~/.claude/skills`、`~/.cursor/skills` 或 `~/.qoder/skills`。不要把同一技能重复安装到客户端同时扫描的多个目录。安装器只复制完整目录并记录摘要，不会改全局规则，也可手工复制 `skills/<名称>/`。每包的 `disable-model-invocation: true` 和 `allow_implicit_invocation: false` 分别供识别它们的客户端使用。版本兼容性和手动读取方案见[安装指南](docs/installation.md)。

## 三个阶段

| 阶段 | 技能 | 用途 | 作者 | 核心思想 |
|---|---|---|---|---|
| 需求设计 | [in-your-own-words](skills/in-your-own-words/SKILL.md) | 复述需求，确认目标 | Poteto | 让 AI 先说出它理解的目标，方便你在它动手前纠正误解。 |
| 需求设计 | [grilling](skills/grilling/SKILL.md) | 分轮追问关键决策 | Matt | 把互相牵制的设计问题分轮问清楚。每个问题都给出建议，等你决定后再往下问。 |
| 需求设计 | [reframe](skills/reframe/SKILL.md) | 给模糊问题找到准确叫法 | Poteto | 把日常描述换成能查资料、选技术方案的术语，再用这些词重写需求。 |
| 需求设计 | [sharpen](skills/sharpen/SKILL.md) | 把任务写到可以验收 | Poteto | 保留原来的任务范围，补上具体方法、对照实验和验收标准。 |
| 需求设计 | [to-spec](skills/to-spec/SKILL.md) | 把共识写成规格 | Matt | 把讨论中已确定的需求整理成用户故事、行为规则和测试方案。 |
| 需求设计 | [to-tickets](skills/to-tickets/SKILL.md) | 拆工单，标出先后顺序 | Matt | 把计划拆成可独立演示的任务，标清每项开始前必须完成的工作。 |
| 计划实施 | [create-verification-skill](skills/create-verification-skill/SKILL.md) | 写一套可重复的验证步骤 | Poteto | 从真实应用中找出启动、操作和检查方法，写成下次可复用的项目技能。 |
| 计划实施 | [tdd](skills/tdd/SKILL.md) | 先复现失败，再修复 | Matt | 从用户能观察到的错误出发，先写一条能失败的测试，再做让它通过的最小改动。 |
| 计划实施 | [handoff](skills/handoff/SKILL.md) | 给下个会话留交接单 | Matt | 提取已确认事实、证据位置和下一步，生成一份可在新会话中接着用的临时文档。 |
| 计划实施 | [bro](skills/bro/SKILL.md) | 把技术解释说成大白话 | Poteto | 把上一条解释改写得更短、更容易懂，方便直接转述给同事。 |
| 复盘审核 | [correct](skills/correct/SKILL.md) | 防止同类错误再发生 | Poteto | 找出反复出现的错误，优先改代码结构，让同一种错误更难再犯。 |
| 复盘审核 | [retro](skills/retro/SKILL.md) | 复盘这次开发为什么卡住 | Matt | 回看一次开发过程，指出哪些工具、文档或自动检查能让下次少走弯路。 |
| 复盘审核 | [no-prose](skills/no-prose/SKILL.md) | 把文字规则变成自动检查 | Poteto | 找出可以用工具强制执行的规则，标出哪些文字仍需保留或验证。 |
| 复盘审核 | [improve-codebase-architecture](skills/improve-codebase-architecture/SKILL.md) | 找出值得重构的模块 | Matt | 找出散落在多处的业务逻辑，用改造前后对比说明重构的收益。 |

## 选择和调用

- 只改按钮文案，直接修改并打开页面核对。
- 对目标没有把握，先试 `/in-your-own-words 用你的话复述导出失败的问题`。
- 目标清楚、决策未定，在 Codex 输入 `$grilling 讨论离线编辑冲突的处理方式`，答完一轮再继续。
- 缺少可重复的验收步骤，试 `/create-verification-skill 给这个项目建立导入与查询验证`。以后复用项目自己的验证技能。
- 修复回归时试 `$tdd 从重复提交的失败测试开始`。验证失败返回实现，发现重复错误再考虑 `/correct`。

在支持的界面用 `$名称` 或 `/名称` 选择技能。技能之间不会自动串联。每个包携带自己的参考文件，复制单一目录就可以使用。显式调用不等于授权提交、删除、发布或派发。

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
