# GLOSSARY.md 格式

## 结构

```md
# {上下文名称}

{用一两句话说明该上下文是什么、为何存在。}

## Language

**Order**:
{用一两句话定义术语}
_Avoid_: Purchase, transaction

**Invoice**:
针对一笔 **Order**，交付后发给其 **Customer** 的收款请求。
_Avoid_: Bill, payment request

**Customer**:
下 **Order** 的个人或组织。
_Avoid_: Client, buyer, account
```

## 规则

- **明确取舍。** 同义词中择优，其余放在 `_Avoid_` 下。
- **定义精炼。** 最多一两句，说清是什么，无需展开做什么。
- **定义中的其他术语加粗。** 例如 `**Order**`，用周围的句子说明关系。
- **只收录项目上下文特有的术语。** 超时、错误类型、工具模式等通用编程概念即使经常出现也不收。每次先问是上下文独有概念还是通用编程概念，只留前者。
- **自然形成分组时用小标题。** 同属一个紧密领域时可以平铺。

## 单上下文与多上下文仓库

**单上下文（多数仓库）** 根目录放一份 `GLOSSARY.md`。

**多上下文** 根目录的 `GLOSSARY-MAP.md` 列出上下文、位置及关系。

```md
# Glossary Map

## Contexts

- [Ordering](./src/ordering/GLOSSARY.md) 接收和跟踪客户订单
- [Billing](./src/billing/GLOSSARY.md) 生成发票、处理支付
- [Fulfillment](./src/fulfillment/GLOSSARY.md) 管理仓库拣货和发货

## Relationships

- **Ordering → Fulfillment** Ordering 发出 `OrderPlaced` 事件，Fulfillment 消费后开始拣货
- **Fulfillment → Billing** Fulfillment 发出 `ShipmentDispatched` 事件，Billing 消费后生成发票
- **Ordering ↔ Billing** 共享 `CustomerId` 和 `Money` 类型
```

按以下方式推断结构。

- 有 `GLOSSARY-MAP.md` 时读地图找各上下文。
- 只有根 `GLOSSARY.md` 时按单上下文处理。
- 两者都没有时，首个术语确定后再在根目录创建 `GLOSSARY.md`。

有多个上下文时推断当前话题归属，不清楚就问。
