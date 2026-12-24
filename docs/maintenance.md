# 上游管理

技能更新器只允许读取 [Matt Pocock](https://github.com/mattpocock/skills) 的 skills、LICENSE 和 [pstack](https://github.com/cursor/plugins/tree/main/pstack) 的技能、自动化清单与许可证。依赖 Python 3.10+ 和 Git。安装和阅读网站不联网。

```bash
python3 scripts/check-updates.py
python3 scripts/check-updates.py --source poteto
python3 scripts/update-upstream.py --source mattpocock --apply
python3 scripts/update-upstream.py --source poteto --apply
```

在干净的工作分支操作。默认只读，在临时裸仓库拉取公开快照，不检出或执行上游脚本。仅比较指定范围。M、A、D、R 分别为改、新增、删除、改名，随后显示正文和模板差异。Git 启发式识别重命名，重写幅度大时可能显示为删除和新增。逐项看触发、步骤、依赖、停止条件及模板，不把 diff 当成自动语义审计。

## 复核流程

1. 查看差异再显式传入 --apply。脚本在暂存目录验证快照后替换 upstream。已引入路径缺失、类型异常、新增配套文件或许可变化会停止，需人工核对并调整映射。新技能不会自动安装。若入口清单变化，在 catalog/selection.json 中按上游文件路径记录未收录入口的阶段（stage）、取舍（grade）和理由（reason）。同名技能和重组入口在 catalog/skills.json、其他入口在 catalog/selection.json 逐项维护取舍分析（tradeoff）和使用建议（advice）。核对上游文件后说明具体场景、选择依据和限制，将本仓库的判断与上游原文分开。每项按主要用途归入 design、implementation 或 review，多阶段通用的工具与原则归入 shared。
2. 查找 sources.lock.json 中的 needs-review，按英文原件逐一核对 translation 列出的全部副本，保留个人改动。basis 是上次对照的提交。未完成时验证、安装对应来源和重建网站都会失败，已安装目录和之前构建的 HTML 不变。
3. 确认行为、术语、资源及权限之后，手工将对应条目的 basis 改为 commit，status 改为 checked（只归档的原件用 original-only），用下列命令取新摘要填入 local_sha256，更新 origins、documents、版本和变更记录。没有自动批准命令。同步更新致谢中的版本链接。
4. 运行校验、构建、单元测试和浏览器测试，检查生成的选型表及站点差异，再提交审查。

```bash
python3 -c "import hashlib,pathlib,sys; print(hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest())" skills/grilling/SKILL.md
python3 -m pip install -r requirements-dev.txt
python3 -m playwright install chromium
python3 scripts/validate.py
python3 scripts/build-docs.py
python3 -m unittest discover -s tests
python3 tests/browser.py
```

编辑前核对 28 项清单及 scripts/common.py 中 四组调用策略及 25 项允许条件式自动调用的名单。新增来源要保留每份适用许可证。融合来源的上游入口以 usedBy 关联本地入口。原件可被多份本地文档参考，多个来源也可指向同一中文文件。修改本地文件时复核所有相关摘要，检查主要对照的英文与中文主题是否一致。

## 单向边界

技能包只接收上述上游，用户只从本仓库安装。更新器不读取安装目录、项目、对话或日志，不发送诊断、凭据或本机配置。不含后台进程。仓库 CI 只读，定期检查仅输出差异。技能文字中涉及工单和日志的步骤由用户在自己的项目明确选择，维护脚本绝不执行这些步骤。

维护入口 `$eval-skills` 位于 .agents/skills/eval-skills，仅本仓库的技能评估意图可自动匹配，也可点名。去留问题先给建议、依据、最强反例与未知项，明确要求选题或实测才进入对应步骤。按 evals/README.md 区分准备与执行。evals/prepare.py 查询公开版本，并把基准材料缓存到仓库外。evals/sample.py 仅按元数据抽题。安装、技能同步、网站生成和 CI 均不启动外部评测。
