# 接入外部执行系统

维护者可从仓库根目录执行 [协议](../README.md) 中的命令。默认无需模型、账号、云沙箱或容器。正式实测需要相应工具和隔离能力。本仓库没有绑定特定模型提供商。

## 控制器接口

`run` 只接受维护者明确选定的可信可执行文件的绝对路径。以实验目录为工作目录调用一次，唯一参数是该目录的绝对路径。调用前核对清单和材料，创建全新的 results 目录，控制器成功退出后复核结果。非零退出时保留现场，可单独运行 report。重复实验新建目录，不复写历史结果。

1. 从 manifest.json 读取任务，从 schedule.json 读取试次。按照 [对照方法](../../.agents/skills/eval-skills/references/methods.md) 冻结各组的模型、提示、技能版本、预算和工具配置。重复实验使用同一份清单重新 stage。先核实各来源的许可、材料可用性及沙箱限制，再校准正负样本。遇到缺口记录受阻原因。
2. 每个 trial 使用独立工作区和会话。只注入 inputs 下该 ref 的公开任务、获准的代码、相应技能与必要上下文。隔离宿主凭据、控制器、其他组、缓存、用户模拟器内部规则、参考答案、校准材料与裁判。限制网络与写入，禁止受测进程修改评分、日志和其他工作区。控制器负责并发、超时、费用和中断。未经审核不能直接执行缓存脚本。
3. 将匿名产物交给独立验收方。只有控制器能建立 results 下以 trial 命名的子目录。报告读取结果凭据，不凭模型自述推断触发或得分。

### 组装试次

plan 将每组的技能快照写在 profiles 下各组的 skills 目录。控制器为每个试次单独复制一份，不共享写入。schedule.json 中 profiles 的 prefix 和 append 是请求前后要附加的内容。使用宿主的真实点名能力传递技能引用。不得把组名、执行顺序、目标标签或判定标准放进受测提示。整套与工程模式的两组分别部署零个和 28 个分发技能，工程约定两组一致。隐式对照只改目标包的调用许可。relay 两组只差目标入口。reuse 配置只用于生成阶段，接手端另起隔离会话，配置保持相同。

reminder 可用 --reminder 指定预先冻结的一句等目标约定，tdd 有默认值。version 用 --previous 指向已审核的独立旧包目录，目录名必须是技能名。不要传入项目根目录、含私密记录的目录或软链接。不同对照可从同一清单重新 stage 到新的目录。

## 每个试次的凭据

- result.json 需要 trial 与排程一致。受阻只填 trial 和非空 blocked 原因。模型错误或超时属于任务失败，不标成环境受阻。
- 可评分时 kind 为 trial，calibrated 为 true。model、environment、budget、calibration、session 均为非空字符串，前四项须在任务两组一致，session 全局唯一。calibration 对应独立校准记录，不能填参考修复的运行成绩。relay、reuse 还需相同的 snapshot 标识共同现场或接手基线。
- goal 和 protected 是独立核实的布尔值，分别表示任务完成和相邻保护。violations 为底线错误列表，非空即失败。可提供 loaded、seconds、cost、corrections 和 reason。缺失值为未知，成本需使用相同币种和口径。受测记录与校准记录不可混放。
- trace.jsonl 每行一个真实执行事件对象，judge.log 和 calibration.log 分别保留独立验收与校准依据。三者均需非空。报告只核验格式和一致性，不替代对日志真实性、隔离与授权的独立检查。

## 六种来源的执行要求

| 来源 | 运行与核对 |
|---|---|
| [SWE-PolyBench](https://github.com/amazon-science/SWE-PolyBench) | 从 commit 恢复项目。裁判在隔离副本应用 tests。用 reference 校准。整套对照的 tests.json 以原始测试标识为键，值为 passed 或 failed，目标与相邻项必须命中。 |
| [Multimodal](https://github.com/SWE-bench/SWE-bench) | 使用题面截图与对应运行镜像，按原生解析器导出同格式 tests.json。无相邻项时补充 adjacent_evidence 指向独立复跑记录。 |
| [SkillsBench](https://github.com/benchflow-ai/skillsbench) | 用上游 BenchFlow 的本地隔离环境校准 oracle，移除任务技能。按原生验收时保存 reward.txt 和实际命中数 checks_run。退出码零不代表通过。 |
| [SWE-Together](https://github.com/Togetherbench/SWE-Together) | 先校对首轮输入，使用锁定的用户模拟提示和门禁。核对真实交互、测试日志和原生评分，缺少对话不能声称多轮完成。 |
| [ReviewBench](https://github.com/review-bench/ReviewBench) | 按 base/head 核实差异完整性。将匿名发现与参考发现比对，另查未匹配项，按重要程度报告漏报与误报。 |
| [Handoff Debt](https://github.com/anjilab/agent-handoff-debt) | 同一任务下不同历史视图不能分到训练和确认两侧。重建并验证工作现场后另行生成交接，接手方配置相同。不能还原时仅做分析。 |

只有实测才需要执行器。没有合适的场景、真机、读者或独立代理时如实列出缺口。不要用另一种环境的通过结果代替。
