# 领域建模

设计时主动建立并精炼领域模型。质疑术语、构造边缘情景，概念一清晰就写下词汇和决策。仅阅读 `GLOSSARY.md` 获取词汇是任何技能都能遵循的一条简单习惯，这里的方法用于主动改变模型。

## 文件结构

多数仓库只有一个领域驱动设计意义上的[限界上下文](https://martinfowler.com/bliki/BoundedContext.html)。

```
/
├── GLOSSARY.md
├── docs/
│   └── adr/
│       ├── 0001-event-sourced-orders.md
│       └── 0002-postgres-for-write-model.md
└── src/
```

若根目录有 `GLOSSARY-MAP.md`，则有多个上下文。地图指明各自位置，根目录存全局决策，各子目录存本上下文的决策。

```
/
├── GLOSSARY-MAP.md
├── docs/
│   └── adr/                          ← system-wide decisions
├── src/
│   ├── ordering/
│   │   ├── GLOSSARY.md
│   │   └── docs/adr/                 ← context-specific decisions
│   └── billing/
│       ├── GLOSSARY.md
│       └── docs/adr/
```

有内容再建文件。第一个术语确定时才创建缺失的 `GLOSSARY.md`，第一份 ADR 需要落盘时才创建 `docs/adr/`。

## 会话中

### 依据词汇表质疑

用户的用词和 `GLOSSARY.md` 冲突时，立即指出。“词汇表把取消定义为 X，你似乎指 Y，到底是哪一个？”

### 澄清模糊用语

遇到含糊或一词多义时，提出准确的规范术语。“你说的账户指 Customer 还是 User？这是两个概念。”

### 讨论具体情景

讨论领域关系时，用具体情景检验，主动构造边缘案例，迫使用户说清概念间的界限。

### 与代码交叉核对

用户陈述工作方式时对照代码。若有矛盾就指出。“代码会取消整个 Order，你刚说可以部分取消，哪个才对？”

### 当场更新 GLOSSARY.md

术语确定后立即按[词汇表格式](GLOSSARY-FORMAT.md)更新 `GLOSSARY.md`，不要积攒到最后批量处理。

`GLOSSARY.md` 不应有任何实现细节。它仅是词汇表，勿用作规格、草稿纸或实现决策仓库。

### 谨慎提议 ADR

仅在三个条件全部满足时提议记录 ADR。

1. **难以逆转** 将来改变决定的代价显著。
2. **没有背景会让人意外** 后来者会问“为什么这么做？”
3. **确有取舍** 有真实备选方案，因特定理由选择其一。

缺一就跳过。采用 [ADR 格式](ADR-FORMAT.md)。
