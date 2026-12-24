# 本仓库维护说明

仅适用于本仓库。不要把这份文件复制到安装环境。

- 维护中文包前阅读 docs/translation.md。通过 scripts/check-updates.py 查上游，按 docs/maintenance.md 复核，保留英文原件。
- 技能元数据在 catalog/skills.json，清单外取舍在 catalog/selection.json。网站模板位于 scripts/site，使用 scripts/build-docs.py 生成网站和选型表。
- 修改后执行 README 中的校验和测试。安装测试只用临时目标和模拟 HOME。保持数据单向流动。
- 所有入口可手动调用。按 scripts/common.py 明确区分工作流介入、验收交接、意图匹配和仅手动。research、arena 仅手动，保持元数据和正文边界一致。维护脚本不得读取下游项目、工作记录或私有配置。
