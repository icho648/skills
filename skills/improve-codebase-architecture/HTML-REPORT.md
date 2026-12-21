# HTML 报告格式

架构审查输出到系统临时目录的单个 HTML 文件。上游从 CDN 加载 Tailwind 和 Mermaid。图状结构适合 Mermaid，体量图和剖面图等更强调表达的内容用手绘 div 与内联 SVG。混用两者，避免清一色 Mermaid 模板。

> 本地适配 · 下列代码保留上游原貌。不得把不可信内容直接插入模板，离线或敏感场景改用静态 CSS/SVG，避免加载外部脚本。

## 骨架

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <title>Architecture review for {{repo name}}</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script type="module">
      import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs";
      mermaid.initialize({ startOnLoad: true, theme: "neutral", securityLevel: "loose" });
    </script>
    <style>
      /* small custom layer for things Tailwind doesn't cover cleanly:
         dashed seam lines, hand-drawn-feeling arrow heads, etc. */
      .seam { stroke-dasharray: 4 4; }
      .leak { stroke: #dc2626; }
      .deep { background: linear-gradient(135deg, #0f172a, #1e293b); }
    </style>
  </head>
  <body class="bg-stone-50 text-slate-900 font-sans">
    <main class="max-w-5xl mx-auto px-6 py-12 space-y-12">
      <header>...</header>
      <section id="candidates" class="space-y-10">...</section>
      <section id="top-recommendation">...</section>
    </main>
  </body>
</html>
```

## 页眉

仓库名、日期、紧凑图例。实框代表模块，虚线代表接缝，红箭头表示泄漏，深色粗框代表深模块。省略引言，直接展示候选项。

## 候选卡片

以图为主，文字稀疏、直白，自然使用 codebase-design 术语。

每个候选项用一个 `<article>`。

- **标题** 简短点出深化内容，如“合并 Order 接收流水线”。
- **徽标行** 推荐力度（`Strong` 翠绿、`Worth exploring` 琥珀、`Speculative` 石板灰），再加依赖类别（`in-process`、`local-substitutable`、`ports & adapters`、`mock`）。
- **文件** 等宽列表，`font-mono text-sm`。
- **前后图** 两列并排，整张卡的核心。参见下方模式。
- **问题** 一句话点明痛点。
- **方案** 一句话点明变化。
- **收益** 每条最多六个词，如“测试对准一个接口”“定价逻辑不再泄漏”“删除四个浅包装”。
- **ADR 提示** 如有，用浅琥珀色框写一行。

不写长段解释。一张图若要一段话才能读懂，就重画。

## 绘图模式

按候选项选择并混用，避免每张图长得一样。

### Mermaid 图（依赖和调用流的主力）

突出“X 调 Y，Y 调 Z，看看有多乱”时用 Mermaid 的 `flowchart` 或 `graph`。用 Tailwind 卡片包住使风格协调。用 classDef 将泄漏边标红、深模块标为深色。展示“以前往返 6 次，之后 1 次”适合用时序图。

```html
<div class="rounded-lg border border-slate-200 bg-white p-4">
  <pre class="mermaid">
    flowchart LR
      A[OrderHandler] --> B[OrderValidator]
      B --> C[OrderRepo]
      C -.leak.-> D[PricingClient]
      classDef leak stroke:#dc2626,stroke-width:2px;
      class C,D leak
  </pre>
</div>
```

### 手工方框和箭头（Mermaid 排版不合适时）

用带边框和标签的 `<div>` 表示模块。在相对定位容器上绝对定位内联 SVG `<line>` 或 `<path>` 箭头。希望改造后呈现一个粗边深模块、内部灰显时，Mermaid 很难表现出足够分量，适合手绘。

### 剖面（多层都过浅）

堆叠横带（`h-12 border-l-4`）表示调用经过的层。原来是 6 层无所作为的薄带，改后是一条标着合并职责的厚带。

### 体量图（接口几乎和实现一样宽）

每个模块两个矩形，分别表示接口面积和实现。改前两者几乎等高（浅），改后接口矮、实现高（深）。

### 折叠调用图

改前用嵌套框绘制函数调用树。改后折成一个框，内部调用在框内淡化显示。

## 样式建议

- 偏出版物排版，留足空白。标题可用衬线字体（`font-serif` 适合 stone/slate）。
- 克制用色。一个强调色（翠绿或靛蓝），泄漏用红，警示用琥珀。
- 图高约 320px，前后并排无需滚动。
- 模块标签用 `text-xs uppercase tracking-wider`，呈现原理图效果。
- 脚本只允许 Tailwind CDN 和 Mermaid ESM 导入。其余静态，无应用代码及 Mermaid 渲染之外的交互。

## 首选建议

一张较大的卡片。只放候选名、一句理由和指向对应卡片的锚点。

## 语气

简短直白，严格用 codebase-design 的架构名词和动词。不能为了简短偷换概念。

**准确使用** module、interface、implementation、depth、deep、shallow、seam、adapter、leverage、locality。

**不得替换** 不用 component、service、unit 代替 module，不用 API、signature 代替 interface，不用 boundary 代替 seam，确指模块时别写成 layer、wrapper。

**示例措辞**

- “Order 接收模块很浅，接口几乎与实现相当。”
- “定价逻辑跨接缝泄漏。”
- “深化后，一个接口，一处测试。”
- “两个适配器证明接缝合理，生产用 HTTP，测试用内存。”

**收益列表** 用术语指明收益，例如“局部性提高，缺陷集中于一个模块”“杠杆提升，一个接口支持 N 处调用”“接口缩小，实现吸收包装逻辑”。别写“更易维护”“代码更清爽”等没有具体依据的空话。

不含糊、不铺垫、不写“值得注意的是……”。能列成要点就列，能删就删。词汇表没有的词，先找已有术语，别急着发明。
