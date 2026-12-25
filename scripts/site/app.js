"use strict";
const $ = (id) => document.getElementById(id);
const { skills, choices, docs, repos, reposAt, stageNames, evaluationRoutes } = JSON.parse(
  $("data").textContent,
);
const all = Object.entries(skills);
const stages = stageNames;
const chapters = {
  installation: "安装指南",
  architecture: "作者与方法",
  translation: "翻译说明",
  maintenance: "上游管理",
  evolution: "技能复审",
  evaluation: "开源评测",
  findings: "评测分工",
  "engineering-mode": "工程模式",
  changes: "版本与致谢",
};
// These areas describe when to ask. Installation stages and invocation stay independent.
const scenarios = [
  ["全部", "按需选择", "点击中间的技能查看示例和正文，点击两侧的气泡了解取舍。", null],
  ["澄清需求", "从模糊想法到明确约定", "先对齐目标，再决定是否需要追问、记录决定或整理问卷。"],
  ["调研与设计", "查依据，试方案", "调研和多方案比选需要点名。技术结构与业务概念可以分开讨论。"],
  ["开发与重构", "拆任务，保护已有行为", "开发前可以拆工单、写回归测试。反复手测时可为模块建立验证入口。"],
  ["审查与验收", "核对交付结果", "verify 汇总本次证据。也可直接点名，只查实现、影响、反例或测量结论。"],
  ["交接与复盘", "留下现场，减少返工", "换会话前用 handoff。针对开发过程、重复错误和指令质量分别复核。"],
  ["随时可用", "接上进度，读懂项目", "刚回来用 ketchup，学习模块用 teach，简化回答用 bro。拿不准时点名 skills-help。"],
];
for (const area of scenarios.slice(1)) {
  area.push(all.filter(([, s]) => s.manualPhase === area[0]).map(([n]) => n));
}
let intent = 0;
const esc = (s) =>
  String(s)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
const paint = (n) => (skills[n].source === "poteto" ? "yellow" : "blue");
const tag = (n, on = null) =>
  `<a class="tag ${paint(n)} ${on ? (on.includes(n) ? "hot" : "dim") : ""}" href="#skill/${n}"><strong>${skills[n].invocation === "manual" ? "" : '<span class="auto" title="${esc(skills[n].trigger)}">●</span> '}${esc(skills[n].title)}</strong><em>${n}</em><i aria-hidden="true">↗</i></a>`;
const policies = {workflow: "随任务介入", handoff: "验收时交接", intent: "按意图匹配", manual: "仅手动"};
const manual = all.filter(([, s]) => s.invocation === "manual");
$("manualCount").textContent = manual.length;
$("intentCount").textContent = all.filter(([, s]) => s.invocation === "intent").length;
$("manualShortcuts").innerHTML = manual.map(([n, s]) =>
  `<a href="#skill/${n}">${esc(s.title)} ↗</a>`).join("");
$("areaJumps").innerHTML = scenarios.slice(1).map(([label], i) =>
  `<a href="#phase-${i}">${esc(label)} ↓</a>`).join("");
$("phaseAreas").innerHTML = scenarios.slice(1).map(([label, , , names], i) => `
  <section class="phaseArea" aria-labelledby="phase-${i}">
    <h3 id="phase-${i}" tabindex="-1"><span>${label === "随时可用" ? "∞" : String(i + 1).padStart(2, "0")}</span>${esc(label)}<small>${names.length} 项</small></h3>
    <ul>${names.map(n => {
      const skill = skills[n];
      return `<li><a href="#skill/${n}">
        <strong>${esc(skill.when)}</strong>
        <code>/${esc(n)}</code>
        <small class="${skill.invocation}">${policies[skill.invocation]}</small>
        <span aria-hidden="true">↗</span>
      </a></li>`;
    }).join("")}</ul>
  </section>`).join("");
function timing(s) {
  return `<div class="when"><b>手动 · ${esc(s.manualPhase)}</b>　${esc(s.when)}</div>`;
}
$("autoCount").textContent = all.filter(([, s]) => s.invocation !== "manual").length;
$("libraryCount").textContent = all.length;

const select = (target, items) =>
  Object.entries(items).forEach(([k, v]) => $(target).add(new Option(v, k)));
select("stage", stages);
const filters = ["search", "stage", "source", "value"];
for (const value of ["工程保障", "项目认知", "专项能力", "个人工作习惯"]) {
  const count = all.filter(([, s]) => s.value === value).length;
  $("value").add(new Option(`${value} · ${count}`, value));
}
function valueNote(s) {
  return `<div class="valueNote"><b>${esc(s.value)}</b> ${esc(s.valueReason)}</div>`;
}
select("choiceStage", stageNames);
select("grade", Object.fromEntries(choices.map(({ grade }) => [grade, grade])));
document.documentElement.classList.toggle(
  "dark",
  matchMedia("(prefers-color-scheme: dark)").matches,
);
$("theme").onclick = () => document.documentElement.classList.toggle("dark");

const reviewed = choices.filter(({ grade }) => grade !== "核心");
const reviewLink = (source, name) => "#review/" + source + "/" + name;
const repoLink = (source) => "https://github.com/" + repos[source];
const tones = { mattpocock: "blue", poteto: "yellow" };
$("total").textContent = choices.length;
$("count").textContent = $("selectedCount").textContent = all.length;

function sourceCloud(source) {
  const box = $(source);
  const picked = choices.filter(row => row.grade === "核心" && row.source === source).length;
  // Group pstack principles below the standalone skills.
  const rest = reviewed
    .filter((row) => row.source === source)
    .sort((a, b) => Number(a.grade === "原则") - Number(b.grade === "原则"));
  const author = source === "poteto" ? "Poteto · pstack" : "Matt Pocock";
  const clusters = Object.entries(stageNames)
    .map(([stage, label]) => {
      const items = rest.filter((row) => row.stage === stage);
      const limit = stage === "design" ? 5 : stage === "shared" ? 0 : 3;
      const id = source + "-" + stage;
      return `<section class="cluster" data-stage="${stage}">
      <h3>${label} <span>${items.length}</span></h3>
      <div class="groupList" id="${id}">
        ${items
          .map(
            ({ grade, name }, i) => `
          <a href="${reviewLink(source, name)}" title="${esc(grade)} · ${esc(name)}" class="bubble${grade === "优先" ? " priority" : ""}" ${i >= limit ? "hidden" : ""}>${grade === "优先" ? '<span aria-label="优先推荐">★</span>' : ""}${esc(name)}</a>`,
          )
          .join("")}
      </div>
      ${items.length > limit ? `<button type="button" class="more" aria-controls="${id}" aria-expanded="false">${limit ? "展开其余" : "展开全部"} ${items.length - limit} 项</button>` : ""}
    </section>`;
    })
    .join("");
  box.innerHTML = `
    <div class="originTitle">
      <a href="${repoLink(source)}" target="_blank" rel="noopener noreferrer">
        <span class="author"><i></i>${author}</span>
        <strong>${esc(repos[source])}
          <svg aria-hidden="true" width="13" height="13" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.75"><path d="M3 13 13 3M3 3h10v10"/></svg>
        </strong>
      </a>
      <p>共 ${picked + rest.length} 项 <span>·</span> 同名收录 ${picked} 项</p>
    </div>
    <button class="expand" aria-controls="cloud-${source}" aria-expanded="false">其余 ${rest.length} 项</button>
    <div class="pool" id="cloud-${source}">
      <label>
        <svg width="17" height="17" viewBox="0 0 20 20" stroke="currentColor" fill="none" stroke-width="1.6" aria-hidden="true"><circle cx="8" cy="8" r="6"/><path d="m12.5 12.5 5 5"/></svg>
        <input type="search" placeholder="搜索其余 ${rest.length} 项" aria-label="搜索 ${author} 的其余技能">
      </label>
      <div class="bubbles">${clusters}<p hidden>没有匹配项，试试其他关键词。</p></div>
      <small role="status" class="srOnly"></small>
    </div>`;
  const toggle = box.querySelector(".expand");
  const input = box.querySelector("input");
  const cloud = box.querySelector(".bubbles");
  const status = box.querySelector("small");
  const groups = [...cloud.querySelectorAll(".cluster")].map((group) => {
    const stage = group.dataset.stage;
    const items = rest.filter((row) => row.stage === stage);
    const links = [...group.querySelectorAll(".bubble")];
    const more = group.querySelector(".more");
    const preview = links.filter((a) => !a.hidden).length;
    const counter = group.querySelector("h3 span");
    if (more) {
      const original = more.textContent;
      more.onclick = () => {
        const expand = more.getAttribute("aria-expanded") !== "true";
        more.setAttribute("aria-expanded", expand);
        more.textContent = expand ? "收起" : original;
        links.slice(preview).forEach((link) => (link.hidden = !expand));
        if (!expand) group.scrollIntoView({ block: "nearest" });
      };
    }
    return (q) => {
      let matches = 0;
      const open = more?.getAttribute("aria-expanded") === "true";
      links.forEach((link, i) => {
        const { name, grade, reason, tradeoff, advice } = items[i];
        const matched = [
          name,
          grade,
          reason,
          tradeoff,
          advice,
          stageNames[stage],
        ]
          .join(" ")
          .toLowerCase()
          .includes(q);
        link.hidden = q ? !matched : !open && i >= preview;
        if (matched) matches++;
      });
      if (more) more.hidden = !!q;
      group.hidden = !matches;
      counter.textContent = matches;
      return matches;
    };
  });
  input.oninput = () => {
    const q = input.value.trim().toLowerCase();
    const matches = groups.reduce((sum, filter) => sum + filter(q), 0);
    cloud.classList.toggle("searching", !!q);
    cloud.querySelector("p").hidden = matches > 0;
    status.textContent = q ? `匹配 ${matches} / ${rest.length} 项` : "";
  };
  toggle.onclick = () => {
    const open = box.classList.toggle("expanded");
    toggle.setAttribute("aria-expanded", open);
    if (open)
      document
        .querySelector(".origin.expanded:not(#" + source + ") .expand")
        ?.click();
  };
}
Object.keys(repos).forEach(sourceCloud);

function showMap(idx) {
  intent = idx;
  const [, path, help, on] = scenarios[idx];
  if (idx) document.querySelector(".scenario").after($("path"));
  else $("atlas").after($("path"));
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
        `<div class="stage" data-stage="${id}"><h3><span>0${i + 1}</span>${title}<small>${["DESIGN", "BUILD", "REVIEW", "SHARED"][i]}</small></h3><div class="nodes">${all
          .filter(([, s]) => s.stage === id)
          .map(([n]) => tag(n, on))
          .join("")}</div></div>`,
    )
    .join("");
  $("path").innerHTML =
    `<b>${idx ? "推荐用法" : "使用提示"}</b>${path}<p>${help}</p>`;
  search();
}
showMap(0);

function search() {
  const q = $("search").value.trim().toLowerCase();
  const active = filters.some(id => $(id).value.trim());
  const on = scenarios[intent][3];
  $("atlas").hidden = active;
  $("results").hidden = !active;
  $("clearFilters").hidden = !active && !intent;
  if (!active) {
    $("results").replaceChildren();
    return;
  }
  $("results").innerHTML =
    all
      .filter(
        ([n, s]) =>
          (!on || on.includes(n)) &&
          (!$("value").value || $("value").value === s.value) &&
          (!$("stage").value || $("stage").value === s.stage) &&
          (!$("source").value || $("source").value === s.source) &&
          [
            n,
            s.title,
            s.author,
            s.summary,
            s.value,
            s.valueReason,
            s.manualPhase,
            s.when,
            s.trigger,
            ...Object.values(s.files).map(f => f.zh.raw),
            s.example,
            s.response,
            s.tradeoff,
            s.advice,
            ...Object.keys(s.files),
            s.files["SKILL.md"].en.raw,
          ]
            .join(" ")
            .toLowerCase()
            .includes(q),
      )
      .sort(([a], [b]) => Number(b === q) - Number(a === q))
      .map(
        ([n, s]) => `<div class="card">${tag(n)}<small class="trigger">${esc(s.trigger)}</small><p>${esc(s.summary)}</p>${timing(s)}${valueNote(s)}</div>`,
      )
      .join("") || "<p>没有匹配的技能，试试清空条件。</p>";
}
filters.forEach((k) => ($(k).oninput = search));
$("clearFilters").onclick = () => {
  for (const id of filters) $(id).value = "";
  showMap(0);
  $("search").focus();
};
function list() {
  const q = $("find").value.trim().toLowerCase();
  $("choices").innerHTML =
    choices
      .filter(
        (r) =>
          (!$("choiceStage").value || r.stage === $("choiceStage").value) &&
          (!$("grade").value || r.grade === $("grade").value) &&
          [
            ...Object.values(r),
            stageNames[r.stage],
            ...(r.grade === "核心"
              ? [skills[r.name].tradeoff, skills[r.name].advice]
              : []),
          ]
            .join(" ")
            .toLowerCase()
            .includes(q),
      )
      .sort((a, b) => Number(b.name === q) - Number(a.name === q))
      .map(
        ({ grade: g, name: n, author: a, reason: r, url, source, stage }) =>
          `<div class="choice"><span class="${g === "优先" ? "priority" : g === "核心" ? "core" : ""}">${esc(g)}</span><div><a href="${g === "核心" ? "#skill/" + n : reviewLink(source, n)}">${esc(n)}</a> <a href="${esc(url)}" target="_blank" rel="noopener noreferrer" aria-label="上游原文 ${esc(n)}">↗</a><small>${esc(a)} · ${stageNames[stage]}</small></div><p>${esc(r)}</p></div>`,
      )
      .join("") || "<p>没有匹配的记录。</p>";
}
$("find").oninput = $("grade").oninput = $("choiceStage").oninput = list;
const link = (n, p) => "#skill/" + n + "/" + encodeURIComponent(p);
const decisionLabels = {
  融合: "已融合 · 不单独安装",
  核心: "核心 · 已收录",
  优先: "优先推荐 · 未收录",
  候选: "候选 · 未收录",
  暂缓: "暂缓收录",
  参考: "资料参考 · 非独立入口",
  别名: "别名 · 合并使用",
  原则: "工程原则 · 按需参考",
};
function decision({ source, grade = "核心", tradeoff, advice }) {
  return `<section id="decision" tabindex="-1" aria-labelledby="decisionTitle">
    <h3 id="decisionTitle">取舍理由 <span class="${tones[source]}">${decisionLabels[grade]}</span></h3>
    <p class="tradeoff">${esc(tradeoff)}</p>
    <h4>使用建议</h4>
    <p class="advice">${esc(advice)}</p>
  </section>`;
}

// A relationship explains how evidence moves. Only verify can dispatch its branches.
const handoffs = [...document.querySelectorAll(".delegated .branches a")].map(
  (link) => link.hash.slice("#skill/".length),
);
function related(n) {
  const skillLink = (name) => `<a href="#skill/${name}">${name}</a>`;
  if (n === "verify") return `复用 ${skillLink("tdd")} 的有效结果。可按需间接调用 ${handoffs.map(skillLink).join("、")}，已有证据足够时跳过。`;
  if (handoffs.includes(n)) return `可手动点名。自动流程中仅由本轮 ${skillLink("verify")} 间接调用，结果交回主 Agent，不再派发。`;
  if (n === "tdd") return `开发结果可供 ${skillLink("verify")} 验收时复用，无需重复运行同一检查。`;
  return "";
}
let mode = "zh";
let prefix = "/";
function detail(n, file) {
  const s = skills[n],
    pair = s.files[file];
  const fields = {
    调用方式: s.trigger,
    使用建议: s.optional,
  };
  const relation = related(n);
  const sourceURL = repoLink(s.source) + "/blob/" + s.commit + "/" + s.demoRef;
  $("detail").innerHTML = `
    <div class="intro example">
      <h2 id="detailTitle">${esc(s.title)}<small>${esc(n)}</small></h2>
      <small class="trigger">${esc(s.trigger)}</small><p>${esc(s.summary)} <button id="why" type="button" aria-controls="decision">取舍理由 ↓</button></p>
      ${timing(s)}
      ${valueNote(s)}
      <div class="exchange">
        <div class="prompt">
          <div class="speaker">
            <b>手动调用示例</b>
            <button id="prefix" type="button" title="切换调用格式"></button>
            <button id="copy" type="button" aria-live="polite">复制</button>
          </div>
          <div id="message"><code id="command"></code> ${esc(s.example)}</div>
        </div>
        <div class="reply">
          <div class="speaker"><b>AI 回复示例</b>
            <a href="${esc(sourceURL)}" target="_blank" rel="noopener noreferrer">${esc(s.credit)} ↗</a>
          </div>
          <div id="response">${esc(s.response)}</div>
        </div>
      </div>
      ${decision(s)}
      <details class="notes">
        <summary>调用条件、依赖与来源</summary>
        ${relation ? `<p class="relation">${relation}</p>` : ""}
        <div id="references"><strong>随包资料</strong>
          ${Object.keys(s.files).length === 1 ? "入口可独立阅读" : Object.keys(s.files)
            .filter(path => path !== "SKILL.md")
            .map(path => `<a href="${link(n, path)}">${esc(path)} ↗</a>`).join("")}
        </div>

        <dl>${Object.entries(fields)
          .map(([k, v]) => `<dt>${k}</dt><dd>${esc(v)}</dd>`)
          .join("")}</dl>
        <div class="origins">${s.origins.map(origin => {
          const [key, ...path] = origin.split("/");
          const ref = repoLink(key) + "/blob/" + reposAt[key] + "/" + path.join("/");
          return `<a href="${esc(ref)}" target="_blank" rel="noopener noreferrer">${esc(key)} · ${esc(path.at(-1) === "SKILL.md" ? path.at(-2) : path.at(-1))} ↗</a>`;
        }).join("")}</div>
      </details>
    </div>
    <div class="controls">
      <h3>技能正文</h3>
      <select id="file" aria-label="技能文件"></select>
      <div class="languages">${["中文", "English", "双语对照"].map((label, i) => `<button data-mode="${["zh", "en", "both"][i]}">${label}</button>`).join("")}</div>
    </div>
    <div id="reader" class="columns"></div>
    <div class="prose"><a class="out" href="${esc(pair.url)}" rel="noopener noreferrer" target="_blank">GitHub 原件 ↗　${esc(pair.path)}</a><br><small>${pair.url.split("/blob/")[1].split("/")[0]}　·　MIT</small></div>`;
  $("why").onclick = () => {
    $("decision").scrollIntoView({ block: "start" });
    $("decision").focus({ preventScroll: true });
  };
  function formatPrompt() {
    $("command").textContent = prefix + n;
    $("prefix").textContent = prefix === "/" ? "切换到 Codex $" : "切换到 /";
    $("copy").textContent = "复制";
  }
  formatPrompt();
  $("prefix").onclick = () => {
    prefix = prefix === "/" ? "$" : "/";
    formatPrompt();
  };
  $("copy").onclick = async (event) => {
    const button = event.currentTarget;
    const message = $("message");
    try {
      await navigator.clipboard.writeText(message.textContent);
      button.textContent = "已复制";
    } catch {
      if (!message.isConnected) return;
      window.getSelection().selectAllChildren(message);
      button.textContent = "已选中，请复制";
    }
  };
  select(
    "file",
    Object.fromEntries(
      ["SKILL.md", ...Object.keys(s.files).filter((p) => p !== "SKILL.md")].map(
        (p) => [p, p],
      ),
    ),
  );
  $("file").value = file;
  $("file").onchange = () => navigateDetail(link(n, $("file").value));
  function render() {
    drawer.classList.toggle("wide", mode === "both");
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
          `<article class="prose" lang="${l}"><small>${l === "zh" ? "中文适配" : "PRIMARY SOURCE"}</small>${pair[l].html}<details><summary>${l === "zh" ? "完整源文件（含文件头）" : "Full source"}</summary><pre class="raw">${esc(pair[l].raw)}</pre></details></article>`,
      )
      .join("");
    $("reader")
      .querySelectorAll("a")
      .forEach((a) => {
        const ref = a.getAttribute("href");
        if (/^https?:/i.test(ref)) return;
        const full = new URL(ref, "https://local/" + file).pathname.slice(1);
        const original = new URL(
          ref,
          "https://local/" + pair.path,
        ).pathname.slice(1);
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
const drawer = $("drawer");
$("jump").onclick = () => {
  const tools = $("file").parentElement;
  drawer.scrollTop =
    $("reader").offsetTop -
    document.querySelector(".detailnav").offsetHeight -
    tools.offsetHeight;
  $("file").focus({ preventScroll: true });
};
let originHash = "#flow";
let scrollYBeforeOpen = 0;
let trigger;
function openDrawer(title, source) {
  if (!drawer.open) {
    scrollYBeforeOpen = window.scrollY;
    drawer.showModal();
  }
  $("context").innerHTML = `<i class="${tones[source]}"></i>${esc(title)}`;
  $("close").focus({ preventScroll: true });
  drawer.scrollTop = 0;
}
function review(record) {
  const { name, author, reason, url, source, stage } = record;
  drawer.classList.remove("wide");
  $("jump").hidden = true;
  $("detail").innerHTML = `
    <div class="intro review">
      <small>${esc(author)} · ${esc(repos[source])}</small>
      <h2 id="detailTitle">${esc(name)}</h2>
      <p>${esc(reason)}</p>
      ${decision(record)}
      ${(record.usedBy || []).map(n => tag(n)).join("")}
      <a class="out" href="${esc(url)}" target="_blank" rel="noopener noreferrer">在 GitHub 查看上游原文 ↗</a>
    </div>`;
  openDrawer("选型记录 · " + stageNames[stage], source);
}
function dismiss() {
  if (history.state?.drawer) history.back();
  else {
    history.replaceState(null, "", originHash);
    route();
  }
}
$("close").onclick = dismiss;
drawer.oncancel = (event) => {
  event.preventDefault();
  dismiss();
};
drawer.onclick = (event) => {
  if (event.target !== drawer) return;
  const rect = drawer.getBoundingClientRect();
  if (
    event.clientX < rect.left ||
    event.clientX > rect.right ||
    event.clientY < rect.top ||
    event.clientY > rect.bottom
  )
    dismiss();
};

// One history entry per drawer. Switching files keeps the original return location.
function navigateDetail(hash, opener) {
  if (drawer.open) history.replaceState(history.state, "", hash);
  else {
    trigger = opener;
    history.pushState({ drawer: true }, "", hash);
  }
  route();
}
document.addEventListener("click", (event) => {
  if (
    event.defaultPrevented ||
    event.button !== 0 ||
    event.metaKey ||
    event.ctrlKey ||
    event.altKey ||
    event.shiftKey
  )
    return;
  const anchor = event.target.closest(
    'a[href^="#skill/"], a[href^="#review/"]',
  );
  if (!anchor) return;
  event.preventDefault();
  navigateDetail(anchor.hash, anchor);
});

function route() {
  let [id, name, encoded] = location.hash.slice(1).split("/");
  // Preserve links shared before the v2 merges.
  if (id === "skill" && name === "to-spec") {
    name = "to-tickets";
    encoded = "references%2Fto-spec.md";
  } else if (id === "skill" && name === "create-verification-skill") {
    name = "verification-kit";
    encoded = "references%2Fcreate-verification-skill.md";
  } else if (id === "review" && Object.hasOwn(skills, encoded) && skills[encoded].source === name) {
    id = "skill";
    name = encoded;
    encoded = "";
  }
  if (id === "skill" && Object.hasOwn(skills, name)) {
    let file = "SKILL.md";
    try {
      if (encoded) file = decodeURIComponent(encoded);
    } catch {
      /* Fall back to SKILL.md on malformed links. */
    }
    detail(name, Object.hasOwn(skills[name].files, file) ? file : "SKILL.md");
    openDrawer(
      skills[name].author + " · " + stages[skills[name].stage],
      skills[name].source,
    );
    $("jump").hidden = false;
    if ($("file").value !== "SKILL.md") $("jump").click();
    document.title = name + " · skills";
    return;
  }
  if (id === "review") {
    const entry = reviewed.find(
      (row) => row.source === name && row.name === encoded,
    );
    if (entry) {
      review(entry);
      document.title = encoded + " · 选型记录 · skills";
      return;
    }
  }

  document.title = "AI 工程工作流地图 · skills";
  if (drawer.open) {
    drawer.close();
    $("detail").replaceChildren();
    if ((location.hash || "#flow") === originHash) {
      window.scrollTo(0, scrollYBeforeOpen);
      trigger?.focus({ preventScroll: true });
      return;
    }
  }
  if (id === "catalog" || id === "graph") id = "map";
  if (!["flow", "map", "selection", "guide"].includes(id)) id = "flow";
  originHash = location.hash || "#flow";
  if (id === "guide") {
    if (name === "acceptance") name = "evaluation";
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
        (b) => (b.onclick = () => (location.hash = "#guide/" + b.dataset.page)),
      );
    $("manual").innerHTML = docs[name];
    if (name === "evaluation") evaluationPicker();
  }
  if (id === "map") search();
  if (id === "selection") list();
  document
    .querySelectorAll("main>section")
    .forEach((el) => (el.hidden = el.id !== id));
  document
    .querySelectorAll("nav a")
    .forEach((el) => el.classList.toggle("active", el.hash === "#" + id));
  const target = $(location.hash.slice(1));
  if (target?.matches("#intents, #manual-only, .phaseArea h3")) {
    target.focus({ preventScroll: true });
    target.scrollIntoView();
  } else {
    window.scrollTo(0, 0);
  }
}
window.addEventListener("hashchange", route);
route();

function evaluationPicker() {
  const box = document.createElement("div");
  box.className = "evaluation-picker";
  box.innerHTML = `<label for="evalTarget">选择要评估的技能</label>
    <select id="evalTarget">${all.map(([key, s]) =>
      `<option value="${esc(key)}">${esc(key)} · ${esc(s.title)}</option>`
    ).join("")}</select><div id="evalRoute" aria-live="polite"></div>`;
  $("manual").querySelector("h2").before(box);
  const methods = { A: "单项对照", B: "整套对照", C: "协作回放", D: "下游复用" };
  const names = {poly:"SWE-PolyBench",multi:"Multimodal",review:"ReviewBench",
    sb:"SkillsBench",together:"SWE-Together",handoff:"Handoff Debt"};
  const select = $("evalTarget");
  select.value = "verify";
  function update() {
    const r = evaluationRoutes[select.value];
    const sources = r.sources.map(k => names[k]).join(" / ") || "无直接适用的公开题库";
    $("evalRoute").innerHTML = `<strong>${r.method} · ${methods[r.method]}</strong>
      ${valueNote(skills[select.value])}<p>${esc(r.goal)}</p><p><b>反例　</b>${esc(r.guard)}</p>
      <p><b>材料　</b>${esc(sources)}</p><p>${esc(r.evidence)}</p>`;
  }
  select.onchange = update;
  update();
}
