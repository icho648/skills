# 安装指南

需要 Python 3.10 或更新版。安装和卸载只用标准库。在仓库根目录执行。先选一个客户端实际扫描的目录，预览后再安装。

```bash
python3 scripts/install.py --target ~/.agents/skills --dry-run
python3 scripts/install.py --target ~/.agents/skills
python3 scripts/install.py --target ~/.agents/skills --skill grilling
python3 scripts/install.py --target ~/.agents/skills --skill skills-help
python3 scripts/install.py --target ~/.agents/skills --stage design
python3 scripts/uninstall.py --target ~/.agents/skills --skill grilling --dry-run
python3 scripts/uninstall.py --target ~/.agents/skills --skill grilling
```

省略选择器表示全部。`--skill` 可重复，与 `--stage` 互斥。阶段名为 `design`、`implementation`、`review` 和 `shared`（跨阶段，目前仅 skills-help）。路径中有空格时加引号，Windows PowerShell 例如：

```powershell
py -3 scripts/install.py --target "$HOME\.agents\skills" --skill tdd
```

## 旧入口迁移

v2.5 包含 7 个工作流入口、4 个验收交接入口、14 个按明确意图匹配的入口。只有 research、arena 和 skills-help 仅手动。旧版已安装的副本不会随网页更新，请从新版仓库重新运行安装命令，先预览再升级。安装预览显示每项策略。`to-spec` 已成为 `to-tickets` 的内置参考，`create-verification-skill` 已和维护方法合入 `verification-kit`。先安装新包并核对所需材料，再按需卸载旧入口。完整升级不会自动删除旧目录。

```bash
python3 scripts/uninstall.py --target ~/.agents/skills --skill to-spec --skill create-verification-skill --dry-run
python3 scripts/uninstall.py --target ~/.agents/skills --skill to-spec --skill create-verification-skill
```

只装过其中一项时只指定该项。手工安装或已修改的目录需要单独保留和比对。全量卸载也会核对受管的旧入口。

## 目录与手动调用

下表以仅手动的 research 为例。允许条件式自动调用的包使用相反的两个布尔值。客户端能否遵守语义边界仍需结合实际调用观察。

| 客户端与官方说明 | 常见个人目录 | 示例 | 控制方式 |
|---|---|---|---|
| [Codex](https://developers.openai.com/codex/skills/) | `~/.agents/skills` | `$research` | agents/openai.yaml 中 allow_implicit_invocation 为 false |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills` | `/research` | disable-model-invocation 为 true |
| [Cursor](https://cursor.com/docs/skills) | `~/.cursor/skills` | `/research` | disable-model-invocation 为 true |
| [Qoder CLI](https://docs.qoder.com/cli/Skills) | `~/.qoder/skills` | `/research` | disable-model-invocation 为 true |

上表依据官方文档。验证范围是包结构、声明与复制行为。未在四款真实客户端逐一验证。Cursor 文档入口可能重定向至后续产品文档。Qoder CLI 与 IDE 支持情况分开判断，不能把 CLI 结论直接用于 IDE。部分客户端会扫描其他客户端目录，先检查实际技能列表，避免一台机器重复安装。工具仅检查指定目标，不扫描其他客户端或修改规则。

客户端若忽略限制，先把技能放在不受扫描的普通资料目录，明确要求“读取指定目录中的 research/SKILL.md 并按其中方法调研”。不支持子 Agent 时自行查证并披露限制。无法满足独立盲评等条件时，只报告缺口。显式调用不会授予发布、派发、删除、提交、读取历史私聊或更改全局规则的权限。

## 更新与卸载

同一命令重复执行即可升级。每个受管目录内的 `.skills-managed.json` 记录名称及文件摘要。已有同名目录、额外文件、修改或链接会触发保护。先自行保留或迁走冲突内容，再重新预览。卸载全部时仅处理目录清单中本工具管理的技能，不删除其他文件。手工复制整个技能文件夹也能使用，但不归脚本管理。
