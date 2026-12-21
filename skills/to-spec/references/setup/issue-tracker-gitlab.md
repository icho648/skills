# 工单跟踪器 · GitLab

本仓库用 GitLab issue 存放工单和规格，所有操作使用 [`glab`](https://gitlab.com/gitlab-org/cli) CLI。

## 约定

- **创建** `glab issue create --title "..." --description "..."`。多行描述用 heredoc。传入 `--description -` 打开编辑器。
- **读取** `glab issue view <number> --comments`。机器可读输出用 `-F json`。
- **列出** `glab issue list -O json`，适当使用 `--label` 过滤。
- **评论** `glab issue note <number> --message "..."`。GitLab 称评论为 note。
- **增删标签** `glab issue update <number> --label "..."` / `--unlabel "..."`。多个标签可用逗号分隔或重复标志。
- **关闭** `glab issue close <number>`。`glab issue close` 不接受关闭评论，先用 `glab issue note <number> --message "..."` 贴出理由再关闭。
- **合并请求** GitLab 把 PR 称作 merge request。用 `glab mr create`、`glab mr view`、`glab mr note create` 等，相当于把 `gh pr ...` 中的 `mr` 用来替代 `pr`，把 `note create --message` 用来替代 `comment --body`。

从 `git remote -v` 推断仓库，在克隆目录内 `glab` 自动推断。

## 将合并请求纳入分诊

**MRs as a request surface: no.** 如把外部 MR 当功能请求，改为 `yes`。`/triage` 读取此标志。

设为 `yes` 时，MR 与 issue 采用相同标签和状态，使用 `glab mr` 的对应命令。

- **读取** `glab mr view <number> --comments`，用 `glab mr diff <number>` 获取差异。
- **列出待分诊的外部 MR** `glab mr list -O json`，仅保留作者不属于项目成员或所有者的 MR（贡献者提交的，排除维护者正在做的工作）。
- **评论、标签、关闭** `glab mr note create`、`glab mr update --label`/`--unlabel`、`glab mr close`。

GitLab 给 issue 和 MR 分别编号，知道维护者指哪一类后，`#42` 就没有歧义。

## 要求发布至跟踪器时

创建 GitLab issue。

## 要求取回有关工单时

执行 `glab issue view <number> --comments`。

## 路线探索操作

供 `/wayfinder` 使用。地图是一条 issue，下设子工单。

- **地图** 单个带 `wayfinder:map` 标签的 issue，含笔记、迄今决策、待探索事项。`glab issue create --label wayfinder:map`。支持原生 epic 的套餐也可用 epic，带标签的 issue 在所有版本可用。
- **子工单** 描述顶部写 `Part of #<map>`，链接到地图（`glab issue create --linked-issues <map> --link-type relates_to`），加标签 `wayfinder:<type>`（`research`/`prototype`/`grilling`/`task`）。认领后分配给负责推进的开发者。
- **阻塞** 使用 GitLab 原生阻塞链接作为 UI 可见的权威关系。将快捷操作 `/blocked_by #<n>` 作为 note 发布（`glab issue note <child> --message "/blocked_by #<blocker>"`）。原生阻塞链接属于 Premium/Ultimate，免费版或不可用时在描述顶部写 `Blocked by: #<n>, #<n>`。全部阻塞项关闭即解锁。
- **查询前沿** 用 `glab api projects/:id/issues/<map>/links` 列出地图的子项，保留带 `wayfinder:<type>` 标签的开放工单。排除有开放阻塞项的工单，包括指向开放工单的原生 `blocked_by` 链接（`glab api projects/:id/issues/<child-iid>/links`）和 `Blocked by` 行里的开放工单。也排除已指派的，按地图顺序取第一项。
- **认领** `glab issue update <n> --assignee @me`，本会话首次写操作。
- **解决** `glab issue note <n> --message "<answer>"`，再 `glab issue close <n>`，然后在地图的 `## Decisions so far` 标题下加上下文指针（摘要和链接）。
