(function () {
  const prompts = Array.isArray(window.PROMPTS) ? window.PROMPTS : [];
  const order = ["全部", "编程开发", "写作创作", "语言翻译", "学习教育", "职业商业", "生活健康", "娱乐角色", "其他"];
  const present = new Set(prompts.map((item) => item.category));
  const categories = order.filter((name) => name === "全部" || present.has(name));

  const qEl = document.getElementById("q");
  const filtersEl = document.getElementById("filters");
  const listEl = document.getElementById("list");
  const emptyEl = document.getElementById("empty");
  const countEl = document.getElementById("count");

  const state = {
    q: "",
    cat: "全部",
    open: location.hash.replace(/^#/, ""),
  };

  categories.forEach((name) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "filter";
    button.textContent = name;
    button.dataset.cat = name;
    button.setAttribute("role", "tab");
    button.addEventListener("click", () => {
      state.cat = name;
      render();
    });
    filtersEl.appendChild(button);
  });

  function matches(item) {
    if (state.cat !== "全部" && item.category !== state.cat) return false;
    const needle = state.q.trim().toLowerCase();
    if (!needle) return true;
    return (item.title + "\n" + item.note + "\n" + item.prompt + "\n" + item.category)
      .toLowerCase()
      .includes(needle);
  }

  function excerpt(text) {
    return text.replace(/\s+/g, " ").trim();
  }

  async function copyText(text, button) {
    try {
      await navigator.clipboard.writeText(text);
    } catch (err) {
      const area = document.createElement("textarea");
      area.value = text;
      area.setAttribute("readonly", "");
      area.style.position = "fixed";
      area.style.left = "-9999px";
      document.body.appendChild(area);
      area.select();
      document.execCommand("copy");
      area.remove();
    }
    const previous = button.textContent;
    button.textContent = "已复制";
    button.classList.add("copied");
    window.setTimeout(() => {
      button.textContent = previous;
      button.classList.remove("copied");
    }, 1400);
  }

  function render() {
    const shown = prompts.filter(matches);
    countEl.textContent = state.q || state.cat !== "全部"
      ? "显示 " + shown.length + " / " + prompts.length + " 条"
      : "共 " + prompts.length + " 条";

    filtersEl.querySelectorAll(".filter").forEach((button) => {
      const on = button.dataset.cat === state.cat;
      button.setAttribute("aria-selected", on ? "true" : "false");
    });

    listEl.replaceChildren();
    emptyEl.hidden = shown.length !== 0;

    shown.forEach((item) => {
      const card = document.createElement("article");
      card.className = "card" + (state.open === item.id ? " is-open" : "");
      card.id = item.id;

      const hit = document.createElement("button");
      hit.type = "button";
      hit.className = "card-hit";
      hit.setAttribute("aria-expanded", state.open === item.id ? "true" : "false");

      const cat = document.createElement("p");
      cat.className = "cat";
      cat.textContent = item.category;

      const title = document.createElement("h2");
      title.textContent = item.title;

      hit.append(cat, title);

      if (item.note) {
        const note = document.createElement("p");
        note.className = "note";
        note.textContent = item.note;
        hit.append(note);
      }

      const preview = document.createElement("p");
      preview.className = "excerpt";
      preview.textContent = excerpt(item.prompt);

      const full = document.createElement("p");
      full.className = "full";
      full.textContent = item.prompt;
      hit.append(preview, full);

      hit.addEventListener("click", () => {
        const selected = window.getSelection();
        if (selected && String(selected).trim()) return;
        state.open = state.open === item.id ? "" : item.id;
        if (state.open) history.replaceState(null, "", "#" + item.id);
        else history.replaceState(null, "", location.pathname + location.search);
        render();
        if (state.open) {
          const opened = document.getElementById(item.id);
          if (opened) opened.scrollIntoView({ block: "nearest" });
        }
      });

      const actions = document.createElement("div");
      actions.className = "actions";

      const copy = document.createElement("button");
      copy.type = "button";
      copy.textContent = "复制提示词";
      copy.addEventListener("click", () => copyText(item.prompt, copy));

      const toggle = document.createElement("button");
      toggle.type = "button";
      toggle.className = "ghost";
      toggle.textContent = state.open === item.id ? "收起" : "查看全文";
      toggle.addEventListener("click", () => hit.click());

      actions.append(copy, toggle);
      card.append(hit, actions);
      listEl.append(card);
    });
  }

  qEl.addEventListener("input", () => {
    state.q = qEl.value;
    render();
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "/" && document.activeElement !== qEl) {
      event.preventDefault();
      qEl.focus();
    }
  });

  if (!prompts.length) {
    countEl.textContent = "提示词没有加载";
    emptyEl.hidden = false;
    emptyEl.textContent = "没有读到提示词数据。请确认 prompts.js 与本页在同一目录。";
    return;
  }

  render();
  if (state.open) {
    const opened = document.getElementById(state.open);
    if (opened) opened.scrollIntoView({ block: "center" });
  }
})();
