# 领域文档

工程技能探索代码库时如何使用本仓库的领域文档。

## 探索前阅读

- 根 `GLOSSARY.md`，或
- 若有根 `GLOSSARY-MAP.md`，按它指向的各上下文 `GLOSSARY.md` 阅读主题相关的每份文件。
- `docs/adr/` 中涉及目标区域的 ADR。多上下文仓库还要查 `src/<context>/docs/adr/` 的局部决策。

任何一项不存在都**安静继续**。不报告缺失，不提议预先创建。上游 `/domain-modeling`（经 `/grill-with-docs` 和 `/improve-codebase-architecture` 使用）只在术语或决策真正明确时按需创建。

## 文件结构

单上下文（多数仓库）：

```
/
├── GLOSSARY.md
├── docs/adr/
│   ├── 0001-event-sourced-orders.md
│   └── 0002-postgres-for-write-model.md
└── src/
```

多上下文（根目录有 `GLOSSARY-MAP.md`，分别存放全局决策和局部决策）：

```
/
├── GLOSSARY-MAP.md
├── docs/adr/                          ← system-wide decisions
└── src/
    ├── ordering/
    │   ├── GLOSSARY.md
    │   └── docs/adr/                  ← context-specific decisions
    └── billing/
        ├── GLOSSARY.md
        └── docs/adr/
```

## 使用词汇表用语

在工单标题、重构建议、假设、测试名称等任何输出中提及领域概念时，用 `GLOSSARY.md` 的定义，避开词汇表明确排除的近义词。

若词汇表没有所需概念，可能是你自创了项目没用的术语（请重新考虑），也可能确实存在缺口（记下来供领域建模时处理）。

## 明示 ADR 冲突

输出与已有 ADR 冲突时明确指出，切勿默默覆盖。

> 与 ADR-0007（事件溯源订单）矛盾，但值得重议，因为……
