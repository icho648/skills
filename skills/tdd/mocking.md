# 什么时候用 Mock

仅在**系统边界**模拟。用真实响应样本、接口契约或类型核对模拟返回值和错误，避免模拟出生产中不可能出现的行为。

- 外部 API（支付、邮件等）
- 数据库（偶尔，优先用测试数据库）
- 时间及随机数
- 文件系统（偶尔）

以下内容不要模拟。

- 自己的类和模块
- 内部协作者
- 自己能控制的任何东西

## 设计便于模拟的接口

在系统边界设计易于模拟的接口。

**1. 使用依赖注入**

从外部传入依赖，避免在内部创建。

```typescript
// Easy to mock
function processPayment(order, paymentClient) {
  return paymentClient.charge(order.total);
}

// Hard to mock
function processPayment(order) {
  const client = new StripeClient(process.env.STRIPE_KEY);
  return client.charge(order.total);
}
```

**2. 优先采用 SDK 风格接口**

每个外部操作各有专用函数，避免把条件逻辑塞进通用请求函数。

```typescript
// GOOD: Each function is independently mockable
const api = {
  getUser: (id) => fetch(`/users/${id}`),
  getOrders: (userId) => fetch(`/users/${userId}/orders`),
  createOrder: (data) => fetch('/orders', { method: 'POST', body: data }),
};

// BAD: Mocking requires conditional logic inside the mock
const api = {
  fetch: (endpoint, options) => fetch(endpoint, options),
};
```

采用 SDK 的效果如下。

- 每个 mock 返回一种确定的结构
- 测试准备阶段没有条件逻辑
- 更容易看出测试调用哪些端点
- 各端点分别保证类型安全
