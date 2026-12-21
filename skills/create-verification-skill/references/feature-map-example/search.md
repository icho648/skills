# 搜索笔记

用户可以按标题或正文检索、查看匹配笔记，并区分无匹配和搜索不可用。

## Sub-features

- `search-open` 从各浏览器入口打开搜索。
- `search-match` 返回标题及正文匹配，不改笔记数据。
- `search-open-result` 在编辑器中打开结果。
- `search-empty` 无匹配时显示完整空状态。
- `search-clear` 清除查询，恢复最近笔记视图。
- `search-cli` 终端返回相同匹配笔记。

## How to get to it (user POV)

- 选择浏览器工具栏的 `Search` 按钮。
- 焦点在可编辑字段外时按 `/`。
- 终端运行 `notes search <query>`。

## Driving it with control-notes

Preconditions:

- Notes 在 `http://127.0.0.1:4173` 健康运行。
- 一次性数据目录包含 `Quarterly plan`，正文为 `Draft budget`。
- `control-notes doctor` 返回预期 URL 和数据目录。

- **工具栏。** 选择 `Search`，执行 `control-notes browser click --role button --name "Search"`。出现 `Search notes` 对话框，焦点位于搜索框。
- **键盘。** 关闭对话框，聚焦页面并按 `/`，执行 `control-notes browser press --key "/"`。相同对话框出现，页面没有插入斜杠。
- **标题匹配。** 输入 `quarterly`，执行 `control-notes browser fill --role searchbox --name "Search notes" --value "quarterly"`。`Search results` 列表有 `Quarterly plan`，没有 `Grocery list`。
- **正文匹配。** 将查询替换为 `budget`，执行 `control-notes browser fill --role searchbox --name "Search notes" --value "budget"`。`Quarterly plan` 仍可见，并显示匹配正文片段。
- **打开结果。** 选择 `Quarterly plan`，执行 `control-notes browser click --role link --name "Quarterly plan"`。对话框关闭，编辑器标题为 `Quarterly plan`。
- **空状态。** 重开搜索，输入 `volcano`，执行 `control-notes browser fill --role searchbox --name "Search notes" --value "volcano"`。搜索完成后出现 `No matching notes` 状态。
- **清空查询。** 选择 `Clear search`，执行 `control-notes browser click --role button --name "Clear search"`。搜索框清空，`Recent notes` 区域替换结果列表。
- **CLI 命中。** 从终端搜索，执行 `control-notes cli -- notes search "quarterly" --format json`。退出码 `0`，stdout 仅含一个标题为 `Quarterly plan` 的对象。
- **CLI 未命中。** 搜索不存在的值，执行 `control-notes cli -- notes search "volcano" --format json`。退出码 `0`，stdout 为 `[]`。
- **取证。** 捕获有匹配结果时的状态。执行 `control-notes browser snapshot --aria --path artifacts/search/results.aria.txt` 和 `control-notes browser screenshot --path artifacts/search/results.png`。两份产物均可辨认 Notes、查询词及 `Quarterly plan`。

## Gotchas

- 编辑器或搜索框获得焦点时按 `/` 会输入文字。
- 结果有短暂防抖。等待结果列表或空状态，不固定休眠。
- 除非启用 `Include archived`，否则排除已归档的笔记。
- CLI 默认输出面向人类。用 `--format json` 做稳定断言。
- 打开结果会改变浏览器状态。证明下一个查询前先重开搜索。
