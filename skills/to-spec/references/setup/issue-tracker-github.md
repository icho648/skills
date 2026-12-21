# 工单跟踪器 · GitHub

本仓库用 GitHub issue 存放工单和规格，所有操作通过 `gh` CLI 执行。

## 约定

- **创建** `gh issue create --title "..." --body "..."`。多行正文用 heredoc。
- **读取** `gh issue view <number> --json number,title,body,labels,comments`。
- **列出** `gh issue list --state open --json number,title,body,labels,comments --jq '[.[] | {number, title, body, labels: [.labels[].name], comments: [.comments[].body]}]'`，按需用 `--label` 和 `--state` 过滤。
- **设为子工单** `gh issue create --parent <parent> ...`，或事后用 `gh issue edit <parent> --add-sub-issue <child>`（`gh` 2.94+）。旧版 `gh` 用 `gh api --method POST repos/<owner>/<repo>/issues/<parent>/sub_issues -F sub_issue_id=<child-db-id>`（数据库 ID 见下文阻塞说明）。不支持子工单时在子正文顶部写 `Part of #<parent>`。
- **阻塞** 用 GitHub 原生依赖作为 UI 可见的权威关系。用 `gh issue create --blocked-by <n>,<n> ...` 或 `gh issue edit <child> --add-blocked-by <blocker>` 添加关系（`gh` 2.94+）。旧版 `gh` 用 `gh api --method POST repos/<owner>/<repo>/issues/<child>/dependencies/blocked_by -F issue_id=<blocker-db-id>`，其中 `<blocker-db-id>` 是阻塞项的数字数据库 ID（`gh api repos/<owner>/<repo>/issues/<n> --jq .id`），勿用 `#number` 或 `node_id`。不支持依赖时，在子正文顶部写 `Blocked by: #<n>, #<n>`。全部阻塞项关闭即解锁。
- **统计未关闭的阻塞项** `gh api repos/<owner>/<repo>/issues/<n> --jq .issue_dependencies_summary.blocked_by`（仅统计未关闭项，0 表示可开始）。`gh issue view <n> --json blockedBy` 同时列出已关闭的，需要过滤 `--jq '[.blockedBy.nodes[] | select(.state == "OPEN")] | length'`。
- **评论** `gh issue comment <number> --body "..."`。
- **增删标签** `gh issue edit <number> --add-label "..."` / `--remove-label "..."`。
- **关闭** 先用 `gh issue comment <number> --body "..."` 说明理由，再用 `gh issue close <number>`。对已关闭工单，`gh issue close --comment` 会丢弃评论却仍返回 0。

从 `git remote -v` 推断仓库。在克隆目录中，`gh` 自动完成推断。

只向用户自己的仓库提单。除非用户是所有者，绝不向技能来源 `mattpocock/skills` 提单。fork 中 `gh` 可能默认指向上游，故每个会话首次 `gh issue create` 前用 `gh repo view --json nameWithOwner` 检查目标。如果不属于用户，找用户核实。

## 将 PR 纳入分诊

**PRs as a request surface: no.** 若将外部 PR 当作功能请求，改为 `yes`。`/triage` 读取此标志。

设为 `yes` 后，PR 使用与 issue 相同的标签和状态，通过 `gh pr` 的对应命令操作。

- **读取** `gh pr view <number>` 后用 `gh pr view <number> --comments`（非 TTY 下 `--comments` 只打印评论，省略正文），再用 `gh pr diff <number>` 看差异。
- **列出待分诊的外部 PR** `gh api --paginate 'repos/{owner}/{repo}/pulls?state=open' --jq '.[] | select(.author_association | IN("OWNER","MEMBER","COLLABORATOR") | not) | {number, title, author: .user.login, author_association, labels: [.labels[].name]}'`。
- **评论、标签、关闭** `gh pr comment`、`gh pr edit --add-label`/`--remove-label`、`gh pr close`。

GitHub 的 issue 与 PR 共用编号，单看 `#42` 两者皆有可能。先用 `gh pr view 42`，失败再用 `gh issue view 42`。

## 要求发布至跟踪器时

创建 GitHub issue。

## 要求取回有关工单时

按上面“读取”一项操作。

## 路线探索操作

供 `/wayfinder` 使用。地图是一条 issue，下设子工单。

- **地图** 一条带 `wayfinder:map` 标签的 issue，正文包含笔记、迄今决策、待探索事项。用 `gh issue create --label wayfinder:map`。
- **子工单** 作为 GitHub 子 issue 与地图关联（见上文）。未开启子工单时，加入地图正文任务列表，子正文顶部写 `Part of #<map>`。标签为 `wayfinder:<type>`（`research`/`prototype`/`grilling`/`task`）。认领后分配给负责推进的开发者。
- **阻塞** 见约定中的阻塞说明。
- **查询前沿** 按地图顺序列出开放、未指派且没有开放阻塞项的子工单，取第一个。`gh api --paginate repos/{owner}/{repo}/issues/<map>/sub_issues --jq '.[] | select(.state == "open" and (.assignees | length) == 0 and .issue_dependencies_summary.blocked_by == 0) | "#\(.number) \(.title)"'`。无子工单支持时读地图任务列表，排除已指派或 `Blocked by` 行仍有开放工单的项。
- **认领** `gh issue edit <n> --add-assignee @me`，这是本会话首次写操作。
- **解决** `gh issue comment <n> --body "<answer>"`，然后 `gh issue close <n>`，再向地图的 `## Decisions so far` 标题下添加上下文指针（摘要和链接）。
