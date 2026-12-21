# 新建笔记

用户可以在浏览器或 CLI 保存有标题的笔记、取消未完成的草稿，并从另一个用户视图确认已保存内容。

## Sub-features

- `create-open` 从每个浏览器入口打开空编辑器。
- `create-save` 保存标题和正文。
- `create-cancel` 放弃浏览器里的未完成草稿。
- `create-cli` 从终端创建相同结构的笔记。

## How to get to it (user POV)

- 选择浏览器工具栏的 `New note` 按钮。
- 焦点在可编辑字段之外时按 `n`。
- 在终端运行 `notes create --title <title> --body <body>`。

## Driving it with control-notes

Preconditions:

- Notes 在 `http://127.0.0.1:4173` 健康运行。
- 没有标题为 `Release checklist` 的笔记。
- `control-notes doctor` 返回预期 URL 和一次性数据目录。

- **打开编辑器。** 选择 `New note`，执行 `control-notes browser click --role button --name "New note"`。出现 `Note editor` 表单，焦点位于 `Title` 文本框。
- **填写内容。** 输入标题和正文，执行 `control-notes browser fill --role textbox --name "Title" --value "Release checklist"` 和 `control-notes browser fill --role textbox --name "Body" --value "Tag and publish"`。`Save note` 按钮可用。
- **保存笔记。** 选择 `Save note`，执行 `control-notes browser click --role button --name "Save note"`。出现 `Note saved` 状态，标题为 `Release checklist`。
- **确认持久化。** 返回列表再打开笔记，执行 `control-notes browser click --role link --name "All notes"` 和 `control-notes browser click --role link --name "Release checklist"`。编辑器显示刚保存的两项值。
- **取消草稿。** 新建笔记，输入 `Discard me`，选择 `Cancel`。执行 `control-notes browser click --role button --name "New note"`、`control-notes browser fill --role textbox --name "Title" --value "Discard me"` 和 `control-notes browser click --role button --name "Cancel"`。返回列表，其中没有 `Discard me` 链接。
- **CLI 入口。** 创建第二条笔记，执行 `control-notes cli -- notes create --title "CLI note" --body "Created from terminal" --format json`。退出码 `0`，stdout 含新笔记 ID 和标题。
- **取证。** 从 `All notes` 重新打开两条笔记。执行 `control-notes browser snapshot --aria --path artifacts/create-note/list.aria.txt` 和 `control-notes browser screenshot --path artifacts/create-note/list.png`。产物显示 `Release checklist` 和 `CLI note`。

## Gotchas

- 文本框获得焦点时按 `n` 会输入字符，无法新建。
- 保存时会去除标题两端空白。断言渲染后的标题，别用草稿输入值。
- 仅有保存提示还不够，从列表重新打开。
- 清理夹具时移除 `Release checklist` 和 `CLI note`，保留证明产物。
