# 工单跟踪器 · 本地 Markdown

本仓库的工单和规格均为 `.scratch/` 里的 Markdown 文件。

## 约定

- 每个功能一个目录 `.scratch/<feature-slug>/`。
- 规格放在 `.scratch/<feature-slug>/spec.md`。
- 实现工单每张一文件 `.scratch/<feature-slug>/issues/<NN>-<slug>.md`，从 `01` 开始编号，绝不合成一份工单文件。
- 在每个文件开头附近用 `Status:` 行记录分诊状态（角色字符串见 `triage-labels.md`）。
- 评论和对话历史追加到文件末尾 `## Comments` 标题下。

## 要求发布至跟踪器时

在 `.scratch/<feature-slug>/` 下新建文件，必要时建目录。

## 要求取回有关工单时

读取所引用路径的文件。用户通常会直接给出路径或编号。

## 路线探索操作

供上游 `/wayfinder` 使用。地图是一个文件，每张工单一个子文件。

- **地图** `.scratch/<effort>/map.md`（含笔记、迄今决策、待探索事项）。
- **子工单** `.scratch/<effort>/issues/NN-<slug>.md`，从 `01` 编号，正文写问题。`Type:` 行记录类型（`research`/`prototype`/`grilling`/`task`），`Status:` 行记录 `claimed`/ `resolved`。
- **阻塞** 开头附近写 `Blocked by: NN, NN`。列出的每个文件均为 `resolved` 时解除阻塞。
- **前沿** 扫描 `.scratch/<effort>/issues/`，选开放、未受阻、未认领的文件，编号最小者优先。
- **认领** 任何工作前设置 `Status: claimed` 并保存。
- **解决** 在 `## Answer` 下追加答案，设置 `Status: resolved`，再到 `## Decisions so far` 所在标题下补充上下文指针（摘要和链接），该标题位于 `map.md`。
