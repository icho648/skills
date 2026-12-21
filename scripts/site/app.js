"use strict";
const $ = (id) => document.getElementById(id);
const { skills, choices, docs } = JSON.parse($("data").textContent);
const all = Object.entries(skills);
const stages = {
  design: "需求设计",
  implementation: "计划实施",
  review: "复盘审核",
};
const chapters = {
  installation: "安装指南",
  architecture: "作者与方法",
  translation: "翻译说明",
  maintenance: "上游管理",
  changes: "版本与致谢",
};
const scenarios = [
  [
    "全景",
    "自由选择",
    "任何阶段都能开始。点击场景查看建议路径，选择技能后再手动调用。",
    null,
  ],
  [
    "清楚 · 简单",
    "直接实现 → 验证 → 完成",
    "无需额外技能。验证未通过就回到实现。",
    [],
  ],
  [
    "清楚 · 复杂",
    "确认验收 → 按需成稿 → 拆分工单 → 实现与验证 → 交付",
    "验收标准有歧义时回到设计。已有项目验证能力就直接复用。",
    ["to-spec", "to-tickets", "tdd"],
  ],
  [
    "不清楚 · 简单",
    "复述目标 → 补充必要信息 → 实现 → 验证",
    "理解有误时先修正复述，无需展开完整访谈。",
    ["in-your-own-words"],
  ],
  [
    "不清楚 · 复杂",
    "重新定义 → 分轮决策 → 必要时实验 → 规格 → 工单 → 实现与验证",
    "实验若推翻假设，回到决策。原型是可选活动，首版未安装 prototype。",
    ["reframe", "grilling", "to-spec", "to-tickets", "tdd"],
  ],
  [
    "Bug 修复",
    "复现 → 确认失败路径 → 修复 → 回归",
    "复现不稳定就先改进反馈手段。回归失败返回实现，重复错误再考虑工程约束。",
    ["tdd", "correct"],
  ],
  [
    "架构重构",
    "寻找问题 → 对比候选项 → 深入讨论 → 验证设计",
    "方案成本超过收益时重新选择候选项，行为验证失败时返回实现。",
    ["improve-codebase-architecture", "grilling", "tdd"],
  ],
  [
    "跨会话交接",
    "整理上下文 → 生成交接 → 新会话复核 → 继续",
    "状态变化时重读原始证据，需求理解错误时回到设计。",
    ["handoff"],
  ],
  [
    "复盘改进",
    "实际错误 → 复盘或纠错 → 工程约束 → 再次验证",
    "问题重复出现就回到结构和类型。规则精简后重新验证，证据不足时保留护栏。",
    ["retro", "correct", "no-prose"],
  ],
];
const esc = (s) =>
  String(s)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
const paint = (n) => (skills[n].source === "poteto" ? "yellow" : "blue");
const tag = (n, on = null) =>
  `<a class="tag ${paint(n)} ${on ? (on.includes(n) ? "hot" : "dim") : ""}" href="#skill/${n}"><strong>${n}</strong><em>${esc(skills[n].title)}</em><i aria-hidden="true">↗</i></a>`;
const select = (target, items) =>
  Object.entries(items).forEach(([k, v]) => $(target).add(new Option(v, k)));
select("stage", stages);
select("grade", Object.fromEntries(choices.map((r) => [r[0], r[0]])));
document.documentElement.classList.toggle(
  "dark",
  matchMedia("(prefers-color-scheme: dark)").matches,
);
$("theme").onclick = () => document.documentElement.classList.toggle("dark");

function showMap(idx) {
  const [, path, help, on] = scenarios[idx];
  if (idx) document.querySelector(".scenario").after($("path"));
  else $("stages").after($("path"));
  $("options").innerHTML = scenarios
    .map(
      ([label], i) =>
        `<button aria-pressed="${i === idx}" class="${i === idx ? "active" : ""}">${label}</button>`,
    )
    .join("");
  [...$("options").children].forEach(
    (btn, i) =>
      (btn.onclick = () => {
        showMap(i);
        $("options").children[i].focus({ preventScroll: true });
      }),
  );
  $("stages").innerHTML = Object.entries(stages)
    .map(
      ([id, title], i) =>
        `<div class="stage"><h3><span>0${i + 1}</span>${title}<small>${["DESIGN", "BUILD", "REVIEW"][i]}</small></h3>${all
          .filter(([, s]) => s.stage === id)
          .map(([n]) => tag(n, on))
          .join("")}</div>`,
    )
    .join("");
  $("path").innerHTML =
    `<b>${idx ? "建议路径" : "使用提示"}</b>${path}<p>${help}</p>`;
}
showMap(0);

function search() {
  const q = $("search").value.trim().toLowerCase();
  $("results").innerHTML =
    all
      .filter(
        ([n, s]) =>
          (!$("stage").value || $("stage").value === s.stage) &&
          (!$("source").value || $("source").value === s.source) &&
          [
            n,
            s.title,
            s.author,
            s.summary,
            s.use,
            s.files["SKILL.md"].zh.raw,
            s.files["SKILL.md"].en.raw,
          ]
            .join(" ")
            .toLowerCase()
            .includes(q),
      )
      .map(
        ([n, s]) => `<div class="card">${tag(n)}<p>${esc(s.summary)}</p></div>`,
      )
      .join("") || "<p>没有匹配的技能，试试清空条件。</p>";
}
["search", "stage", "source"].forEach((k) => ($(k).oninput = search));
function list() {
  const q = $("find").value.trim().toLowerCase();
  $("choices").innerHTML =
    choices
      .filter(
        (r) =>
          (!$("grade").value || r[0] === $("grade").value) &&
          r.join(" ").toLowerCase().includes(q),
      )
      .map(
        ([g, n, a, r, url]) =>
          `<div class="choice"><span class="${g === "优先" ? "priority" : g === "核心" ? "core" : ""}">${esc(g)}</span><div><a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(n)} ↗</a><small>${esc(a)}</small></div><p>${esc(r)}</p></div>`,
      )
      .join("") || "<p>没有匹配的记录。</p>";
}
$("find").oninput = $("grade").oninput = list;
const link = (n, p) => "#skill/" + n + "/" + encodeURIComponent(p);
function graph() {
  $("edges").innerHTML = all
    .map(
      ([n, s]) =>
        `<div class="edge">${tag(n)}<div><b>随包资料与前提</b><p>${esc(s.required)}</p>${Object.keys(
          s.files,
        )
          .filter((p) => p !== "SKILL.md")
          .map((p) => `<a href="${link(n, p)}">${esc(p)}</a>`)
          .join(
            "",
          )}</div><div><b>可选</b><p>${esc(s.optional)}</p></div></div>`,
    )
    .join("");
}
let mode = "zh",
  back = "#map";
function detail(n, file) {
  const s = skills[n],
    pair = s.files[file];
  const fields = {
    适用: s.use,
    不适用: s.avoid,
    输入: s.input,
    输出: s.output,
    停止条件: s.stop,
    依赖: s.required,
    可选: s.optional,
    调用示例: "/" + n + " " + s.example,
    Codex: "$" + n + " " + s.example,
    本地适配:
      s.files["SKILL.md"].zh.raw.match(/^> 本地适配 · (.+)$/m)?.[1] ||
      "中文翻译，统一手动调用。",
  };
  $("detail").innerHTML =
    `<div class="detailnav"><a href="${esc(back)}">← 返回</a><small>${esc(s.author)}　/　${stages[s.stage]}</small></div>
 <div class="intro"><h2>${n} · ${esc(s.title)}</h2><p>${esc(s.summary)}</p><dl>${Object.entries(
   fields,
 )
   .map(([k, v]) => `<dt>${k}</dt><dd>${esc(v)}</dd>`)
   .join("")}</dl></div>
 <div class="controls"><select id="file" aria-label="技能文件"></select>${["中文", "English", "左右对照"].map((label, i) => `<button data-mode="${["zh", "en", "both"][i]}">${label}</button>`).join("")}</div>
 <div id="reader" class="columns"></div>
 <div class="prose"><a class="out" href="${esc(pair.url)}" rel="noopener noreferrer" target="_blank">GitHub 原件 ↗　${esc(pair.path)}</a><br><small>${s.commit}　·　MIT</small></div>`;
  select(
    "file",
    Object.fromEntries(
      ["SKILL.md", ...Object.keys(s.files).filter((p) => p !== "SKILL.md")].map(
        (p) => [p, p],
      ),
    ),
  );
  $("file").value = file;
  $("file").onchange = () => (location.hash = link(n, $("file").value));
  function render() {
    document.querySelectorAll("[data-mode]").forEach((b) => {
      b.classList.toggle("active", mode === b.dataset.mode);
      b.setAttribute("aria-pressed", mode === b.dataset.mode);
      b.onclick = () => {
        mode = b.dataset.mode;
        render();
      };
    });
    $("reader").innerHTML = (mode === "both" ? ["zh", "en"] : [mode])
      .map(
        (l) =>
          `<article class="prose" lang="${l}"><small>${l === "zh" ? "中文译本" : "ENGLISH ORIGINAL"}</small>${pair[l].html}<details><summary>${l === "zh" ? "完整源文件（含文件头）" : "Full source"}</summary><pre class="raw">${esc(pair[l].raw)}</pre></details></article>`,
      )
      .join("");
    $("reader")
      .querySelectorAll("a")
      .forEach((a) => {
        const ref = a.getAttribute("href");
        if (/^https?:/i.test(ref)) return;
        const full = new URL(ref, "https://local/" + file).pathname.slice(1);
        const original = new URL(ref, "https://local/" + pair.path).pathname.slice(1);
        let dest = Object.keys(s.files).find(
          (p) =>
            p === full ||
            s.files[p].path === original ||
            s.files[p].path.endsWith("/" + full) ||
            p === full + "README.md",
        );
        if (
          ref === "SKILL.md" &&
          file.includes("/") &&
          s.files[file.replace(/[^/]+$/, "guide.md")]
        )
          dest = file.replace(/[^/]+$/, "guide.md");
        if (ref.endsWith("/eval.md")) dest = "references/eval.md";
        if (dest && s.files[dest]) a.href = link(n, dest);
        else a.replaceWith(a.textContent);
      });
  }
  render();
}
function route() {
  let [id = "map", name, encoded] = location.hash.slice(1).split("/");
  let file = "SKILL.md";
  try {
    if (encoded) file = decodeURIComponent(encoded);
  } catch {
    file = "SKILL.md";
  }
  if (id === "skill" && Object.hasOwn(skills, name)) {
    id = "detail";
    detail(name, Object.hasOwn(skills[name].files, file) ? file : "SKILL.md");
  } else {
    if (!["map", "catalog", "graph", "selection", "guide"].includes(id))
      id = "map";
    if (id === "guide") {
      if (!Object.hasOwn(chapters, name)) name = "installation";
      $("chapters").innerHTML = Object.entries(chapters)
        .map(
          ([k, l]) =>
            `<button class="${name === k ? "active" : ""}" data-page="${k}">${l}</button>`,
        )
        .join("");
      $("chapters")
        .querySelectorAll("button")
        .forEach(
          (b) =>
            (b.onclick = () => (location.hash = "#guide/" + b.dataset.page)),
        );
      $("manual").innerHTML = docs[name];
    }
    if (id === "graph") graph();
    if (id === "catalog") search();
    if (id === "selection") list();
    back = "#" + id;
  }
  document
    .querySelectorAll("main>section")
    .forEach((el) => (el.hidden = el.id !== id));
  document
    .querySelectorAll("nav a")
    .forEach((el) => el.classList.toggle("active", el.hash === "#" + id));
  document.title = (id === "detail" ? name : "AI 工程工作流地图") + " · skills";
  window.scrollTo(0, 0);
}
window.addEventListener("hashchange", route);
route();
