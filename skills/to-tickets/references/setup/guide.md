# 配置 Matt Pocock 的技能

> 本地适配 · 这是上游配置过程的参考，供明确要求设置项目时阅读。安装不会运行它。以下涉及写入、联网、标签、远端及文件移动的操作必须在授权范围内。默认只给本地草稿。

工程技能假定项目具备以下配置。

- **工单跟踪器** 存放工单的位置（上游默认 GitHub，也内置本地 Markdown 支持）。
- **分诊标签** 五个规范角色的实际字符串。
- **领域文档** `GLOSSARY.md` 和 ADR 的位置与阅读约定。

由提示驱动，不能当作确定性脚本执行。先探索、展示发现、与用户确认，再写入。

## 流程

### 1. 探索

阅读现有内容，查明仓库起点，不能凭空假设。

- `git remote -v` 和 `.git/config`，是否为 GitHub 仓库？具体是哪一个？
- 根目录 `AGENTS.md` 和 `CLAUDE.md` 是否存在？里面是否有 `## Agent skills`？
- 根目录的 `GLOSSARY.md`、`GLOSSARY-MAP.md` 以及旧版 `CONTEXT.md` / `CONTEXT-MAP.md`。若旧文件确实是领域词汇表，排除了 `CLAUDE.md` 引用的 Agent 上下文文件之类的情况，提议用 `git mv` 改为对应的 `GLOSSARY` 名称，同步改写 `docs/agents/domain.md` 中的引用。
- `docs/adr/` 及各 `src/*/docs/adr/`。
- `docs/agents/` 中有没有上次的产物？
- `.scratch/` 可能说明已采用本地 Markdown 工单。
- 是否安装了 `triage`（同级技能文件夹或可用技能清单中有此名）？这决定是否执行 B 节。
- 识别 DDD 的[限界上下文](https://martinfowler.com/bliki/BoundedContext.html)，几乎所有仓库都只有一个。

### 2. 展示发现并询问

概括已有和缺少的内容。按节依次处理，每节等一个回答再继续。

每节先给推荐答案，让用户能用一个词接受。只有真正存在分歧才用一行解释。探索中已确定就跳过该节（没有 triage 的 B 节，只有一个上下文的 C 节）。

**A. 跟踪器**

> 工单跟踪器是项目管理工单的地方。to-tickets、triage 和 to-spec 需要知道是用 `gh issue create`、在 `.scratch/` 写 Markdown 还是走你描述的其他流程。请选择实际跟踪工作的地方。

上游起初为 GitHub 设计。远端指向 GitHub 时推荐 GitHub，指向 GitLab（含自托管）时推荐 GitLab。其余情况或用户另有偏好时，列出下列选择。

- **GitHub** 仓库的 GitHub Issues，用 `gh`。
- **GitLab** 仓库的 GitLab Issues，用 [glab](https://gitlab.com/gitlab-org/cli)。
- **本地 Markdown** 文件放在 `.scratch/<feature>/`，适合个人或无远端项目。
- **其他** 如 Jira、Linear，请用户用一段话描述流程，原样记录为自由文本。

把选择记入 `docs/agents/issue-tracker.md`。GitHub、GitLab 模板中的外部 PR 需求入口默认关闭，保持关闭。想把外部 PR 纳入分诊队列时，用户可自行修改标志。

GitHub 或 GitLab 必须能访问对应仓库。若远端未指向所选平台，请用户提供仓库 URL，接好远端（必要时 `git init`，再 `git remote add origin <url>`）。从本目录运行 `gh repo view` / `glab repo view` 能打印正确项目才算完成。否则停止并告知缺什么。

**B. 分诊标签词汇**

没安装 `triage` 时整节跳过，不需要配置它的标签。

已安装时只问一个问题：

> 保留默认分诊标签吗？（推荐保留）

五个规范角色默认同名，分别为 `needs-triage`、`needs-info`、`ready-for-agent`、`ready-for-human`、`wontfix`。同意就原样写入。仅在拒绝时收集覆盖项，通常因为跟踪器已有其他名称（如用 `bug:triage` 表示 `needs-triage`），避免 triage 重复建标签。

**C. 领域文档**

默认单上下文（根目录一份 `GLOSSARY.md` 和 `docs/adr/`），适合几乎所有仓库，无需单独提问。

仅在发现多个限界上下文时提供多上下文选项（根 `GLOSSARY-MAP.md` 指向各上下文的 `GLOSSARY.md`），确认所选布局。

### 3. 确认并修改

展示以下草稿，允许用户在写入前修改。

- 要加到 `CLAUDE.md` 或 `AGENTS.md` 的 `## Agent skills` 块（选择规则见步骤 4）。
- `docs/agents/issue-tracker.md`、`docs/agents/domain.md` 和 `docs/agents/triage-labels.md` 的内容（最后一份仅在安装 triage 时需要）。

### 4. 写入

**选择要改的文件**

- 有 `CLAUDE.md` 就编辑它。
- 否则若有 `AGENTS.md` 就编辑它。
- 都没有时请用户选择创建哪一个，不能代选。

其中一个存在时绝不新建另一个，直接编辑已有文件。

已有 `## Agent skills` 块时就地更新，不重复追加。保留周围章节的用户改动。

```markdown
## Agent skills

### Issue tracker

[用一行概述工单位置]。见 `docs/agents/issue-tracker.md`。

### Triage labels

[用一行概述标签词汇]。见 `docs/agents/triage-labels.md`。

### Domain docs

[用一行说明 single-context 或 multi-context]。见 `docs/agents/domain.md`。
```

GitLab 项目在 `### Issue tracker` 摘要末尾加上“用 `pr` 技能撰写合并请求（MR）描述”。

仅当已安装 triage 且执行过 B 节时，才包含 `### Triage labels` 并写 `docs/agents/triage-labels.md`，否则两者都省略。

在 GitHub 或 GitLab 执行了 B 节时，创建跟踪器缺少的配置标签（`gh label create` / `glab label create`）。

用以下初始模板写文档。

- [GitHub 跟踪器](issue-tracker-github.md)
- [GitLab 跟踪器](issue-tracker-gitlab.md)
- [本地 Markdown 跟踪器](issue-tracker-local.md)
- [分诊标签映射](triage-labels.md)（仅安装 triage 时）
- [领域文档布局及使用规则](domain.md)

选择其他跟踪器时，依据用户描述从头编写 `docs/agents/issue-tracker.md`。

### 5. 完成

告知用户配置完成，日后可以直接编辑 `docs/agents/*.md`，只有切换跟踪器或从头开始才需重走此流程。
