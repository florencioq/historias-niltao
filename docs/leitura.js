"use strict";

const panel = document.querySelector("dialog");
const field = panel.querySelector("input");
const results = panel.querySelector(".results");
const statusLine = panel.querySelector(".status");
const cards = document.querySelector(".cards");
const reader = document.querySelector(".story .reader");
const local = new Map();

// Os links antigos da gravação de 2015 apontavam para uma única página.
function redirectMovedPassage() {
  const match = location.hash.match(/^#t(\d+)$/);
  if (location.pathname.endsWith("/19-o-burrinho-do-leiteiro.html") &&
      match && +match[1] >= 721 && +match[1] <= 994) {
    location.replace("05-o-fim-do-noivado.html" + location.hash);
  }
}
redirectMovedPassage();
window.addEventListener("hashchange", redirectMovedPassage);

for (const account of document.querySelectorAll(".account")) {
  const recording = account.querySelector(".recording");
  const prose = account.querySelector(".prose");
  const video = recording.querySelector("video");
  const watch = recording.querySelector(".watch");
  const scene = recording.querySelector(".scene");
  const restore = recording.querySelector(".restore");
  const cues = Array.from(prose.querySelectorAll(".cue"));
  watch.hidden = false;
  const timestamps = account.querySelector(".timestamps");
  if (timestamps) {
    timestamps.hidden = false;
    timestamps.addEventListener("click", () => {
      const visible = prose.classList.toggle("timed");
      timestamps.setAttribute("aria-pressed", visible);
      timestamps.querySelector("span").textContent = visible ? "Ocultar horários" : "Mostrar horários";
    });
  }
  function switchPlayer(enabled) {
    scene.hidden = watch.hidden = enabled;
    restore.hidden = video.hidden = !enabled;
  }

  function playAt(seconds) {
    switchPlayer(true);
    if (seconds !== undefined) {
      video.currentTime = seconds;
      video.scrollIntoView({ block: "center" });
    }
    video.play().catch(() => video.focus({preventScroll: true}));
  }

  watch.addEventListener("click", () => playAt());
  video.addEventListener("play", () => {
    for (const other of document.querySelectorAll(".recording video")) {
      if (other !== video) other.pause();
    }
  });
  for (const cue of cues) {
    cue.addEventListener("click", () => playAt(+cue.dataset.pos));
  }
  video.addEventListener("timeupdate", () => {
    const current = cues.findLast(cue => +cue.dataset.pos <= video.currentTime);
    for (const cue of cues) cue.classList.toggle("playing", cue === current && !video.paused);
  });
  restore.addEventListener("click", () => {
    video.pause();
    switchPlayer(false);
    watch.focus({preventScroll: true});
  });
}

function getPreference(key, fallback) {
  try {
    return JSON.parse(localStorage.getItem("niltao." + key)) ?? fallback;
  } catch {
    return local.get(key) ?? fallback;
  }
}

function remember(key, value) {
  local.set(key, value);
  try {
    localStorage.setItem("niltao." + key, JSON.stringify(value));
  } catch {
    // Navegação privada pode limitar o armazenamento à página atual.
  }
}

function syncBookmarks() {
  const ids = getPreference("salvas", []);
  document.querySelectorAll(".save").forEach(button => {
    const saved = ids.includes(button.dataset.id);
    button.setAttribute("aria-pressed", saved);
    button.title = saved ? "Remover das salvas" : "Salvar história";
  });
}

function setLayout(view) {
  if (!cards) return;
  cards.classList.toggle("list-mode", view === "list");
  document.querySelectorAll("[data-view]").forEach(button =>
    button.setAttribute("aria-pressed", button.dataset.view === view)
  );
}

function setSize(level) {
  if (!reader) return;
  const size = matchMedia("(max-width: 680px)").matches ? 1.18 : 1.34;
  reader.style.setProperty("--reading-size", (size + level * 0.13) + "rem");
  document.querySelector('[data-size="-1"]').disabled = level <= -2;
  document.querySelector('[data-size="1"]').disabled = level >= 5;
}

function updatePage() {
  syncBookmarks();
  setLayout(getPreference("layout", "grid"));
  setSize(getPreference("tamanho", 0));
  if (panel.open) showResults();
}

function updateNav() {
  if (!cards) return;
  const inLibrary = location.hash === "#historias";
  document.querySelector(".mast nav [aria-current]")?.removeAttribute("aria-current");
  document.querySelector(inLibrary ? "#nav-historias" : "#nav-inicio").setAttribute("aria-current", "page");
}

function normalize(text) {
  return text.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/\s+/g, " ");
}

function showResults() {
  if (!window.acervo) return;
  const query = normalize(field.value.trim());
  const saved = getPreference("salvas", []);
  const onlySaved = panel.dataset.mode === "saved";
  const matches = window.acervo.filter(story => onlySaved ? saved.includes(story.id)
    : normalize(story.title).includes(query) || story.passages.some(([,text]) => normalize(text).includes(query)));
  let message = matches.length === 1 ? "1 história" : matches.length + " histórias";
  if (!matches.length) {
    message = onlySaved ? "Use o marcador ao lado de uma história para salvá-la neste navegador."
      : "Nenhuma história encontrada. Tente outra palavra.";
  }
  statusLine.textContent = message;
  results.replaceChildren();
  results.scrollTop = 0;
  for (const story of matches) {
    const link = document.createElement("a");
    link.href = story.url;
    const image = new Image();
    image.alt = "";
    image.loading = "lazy";
    image.src = story.thumb;
    const label = document.createElement("span");
    const number = document.createElement("small");
    number.textContent = "História " + story.number;
    label.append(number, story.title);
    if (query && !onlySaved) {
      const hit = story.passages.find(([,text]) => normalize(text).includes(query));
      if (hit) {
        link.href += "#" + (story.anchor || "t") + hit[0];
        const sub = document.createElement("span");
        sub.className = "excerpt";
        const raw = hit[1].replace(/\s+/g," ");
        const at = normalize(raw).indexOf(query);
        const start = Math.max(0,at-32);
        sub.textContent = (start ? "…" : "") + raw.slice(start,at+query.length+55) + (raw.length>at+query.length+55?"…":"");
        label.append(sub);
      }
    }
    link.append(image, label);
    results.append(link);
  }
}

function openPanel(mode) {
  panel.dataset.mode = mode;
  const search = mode === "search";
  panel.querySelector("h2").textContent = search ? "Buscar histórias" : "Histórias salvas";
  field.parentElement.hidden = !search;
  field.value = "";
  panel.showModal();
  if (search) field.focus();
  if (window.acervo) return showResults();
  statusLine.textContent = "Carregando histórias…";
  if (document.querySelector("script[data-acervo]")) return;
  const script = document.createElement("script");
  script.dataset.acervo = "";
  script.src = "acervo.js?v=5";
  script.onload = showResults;
  script.onerror = () => {
    statusLine.textContent = "Não foi possível carregar o acervo. Feche e tente novamente.";
    script.remove();
  };
  document.head.append(script);
}

document.addEventListener("click", event => {
  const button = event.target.closest("button");
  if (!button) return;
  const {view, size, id, open} = button.dataset;
  if (view) {
    remember("layout", view);
    setLayout(view);
  } else if (size) {
    const level = getPreference("tamanho", 0) + Number(size);
    remember("tamanho", level);
    setSize(level);
  } else if (id) {
    const saved = new Set(getPreference("salvas", []));
    if (saved.has(id)) saved.delete(id);
    else saved.add(id);
    remember("salvas", [...saved]);
    syncBookmarks();
  } else if (open) openPanel(open);
  else if (button.classList.contains("close-panel")) panel.close();
});

panel.addEventListener("click", event => {
  if (event.target !== panel) return;
  const box = panel.getBoundingClientRect();
  if (event.clientX < box.left || event.clientX > box.right ||
      event.clientY < box.top || event.clientY > box.bottom) panel.close();
});
field.addEventListener("input", showResults);
window.addEventListener("pageshow", updatePage);
window.addEventListener("storage", updatePage);
window.addEventListener("hashchange", updateNav);
updatePage();
updateNav();
