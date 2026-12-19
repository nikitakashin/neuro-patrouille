const $ = (s) => document.querySelector(s);
const grid = $("#grid");
const dialog = $("#song");
const player = $("#player");
const audio = $("audio");
const filter = $("#filter");
const progress = $("#progress");
const toast = $("#toast");

const tests = [
  "Тихие куплеты и высокий припев. Слышен ли переход к шёпоту в финале?",
  "Быстрые рифмы, разговорные паузы и шутка про фотографию с роднёй.",
  "Смена солистов между куплетами и короткие реплики в бридже.",
  "Обратный отсчёт и детский хор, который отвечает солистке.",
  "Ударения в названии магазина и в имени Татьяны Викторовны.",
  "Низкий хриплый голос и пауза после слов «Я с тобой, сынок».",
  "Смена трёх голосов, быстрые окончания и ритм частушек.",
  "Разборчивость имени учительницы и общий припев на высокой скорости.",
  "Тихий вокал без ударных. Где певец ставит ударение в имени София?",
  "Обратный отсчёт, пауза и инструментальный дроп без слов.",
];
const art = [
  [
    "#ffca9b",
    "#bd3e73",
    '<path d="M12 44Q32 38 52 44M14 50Q32 46 50 50M24 56H40M32 7v5M10 17l5 4m39-4-5 4M6 32h6m40 0h6"/><path d="M18 37a14 14 0 1 1 28 0Z" fill="currentColor"/>',
  ],
  [
    "#ffb32f",
    "#e74b21",
    '<g transform="rotate(-16 32 32)"><rect x="8" y="19" width="48" height="32" rx="5"/><circle cx="21" cy="38" r="8"/><circle cx="43" cy="38" r="8"/><path d="M14 24h36M21 19v-7h22v7"/></g>',
  ],
  [
    "#f48aba",
    "#6c38bb",
    '<circle cx="23" cy="35" r="15"/><circle cx="41" cy="35" r="15"/><path d="M32 16V8m-6 10-6-6m18 6 6-6"/>',
  ],
  [
    "#6a7bfc",
    "#2a277c",
    '<g transform="rotate(-31 32 32)"><circle cx="32" cy="32" r="17"/><ellipse cx="32" cy="32" rx="29" ry="6"/></g><path d="M12 8v9m-4-4h8m33 33v10m-5-5h10"/>',
  ],
  [
    "#16d9ce",
    "#1454a8",
    '<circle cx="32" cy="35" r="20"/><ellipse cx="32" cy="35" rx="9" ry="20"/><path d="M12 35h40M15 25h34M15 45h34M32 15V2m16 4v10m-5-5h10"/>',
  ],
  [
    "#daa755",
    "#6c3720",
    '<path d="m4 42 18-23 15 20 10-13 14 16M3 46h58M28 46 9 64m27-18 19 18"/><circle cx="41" cy="15" r="6"/>',
  ],
  [
    "#ff6b52",
    "#af1349",
    '<path d="M32 21C17-2 4 22 21 32 0 45 22 62 32 43 45 63 62 43 43 32 65 19 42 1 32 21Z"/><circle cx="32" cy="32" r="6"/>',
  ],
  ["#c6ed64", "#008969", '<path fill="currentColor" d="M39 5 12 36h17l-5 23 28-34H34Z"/>'],
  [
    "#96aeff",
    "#403992",
    '<path fill="currentColor" d="M38 10A22 22 0 1 0 54 40 20 20 0 0 1 38 10Z"/><path d="M46 13v14m-7-7h14m-23 9v7m-4-4h8"/>',
  ],
  [
    "#ee77ff",
    "#4423ca",
    '<path d="M8 28v8m6-18v28m6-22v16m6-29v42m6-36v30m6-20v10m6-21v32m6-27v22m6-15v8"/>',
  ],
];

let songs, models, recordings, runs, current, activeView, timer, returnTo;
const html = (value) =>
  String(value).replace(
    /[&<>"']/g,
    (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c],
  );
const icon = (name) => '<svg aria-hidden="true"><use href="#' + name + '"/></svg>';
const trackId = (song, model) => song.id + "-" + model.id + "-a";
const tracks = new Map();

function cover(id) {
  const [start, end, shape] = art[Number(id) - 1];
  return `<svg aria-hidden="true" class="cover" viewBox="0 0 64 64" stroke-width="2.4">
    <defs><linearGradient id="g${id}" x1="0" y1="0" x2="1" y2="1"><stop stop-color="${start}"/><stop offset="1" stop-color="${end}"/></linearGradient></defs>
    <path fill="url(#g${id})" stroke="none" d="M0 0h64v64H0z"/><g color="#fffbe7">${shape}</g></svg>`;
}
function identity(s) {
  return `<button class="identity" data-id="${s.id}" aria-label="Открыть текст и промпты песни «${html(s.title)}»">
    <span class="num">${s.id}</span>${cover(s.id)}<span><span class="title">${html(s.title)}</span>
    <span class="sub">${html(s.genre)} · ${s.bpm} BPM</span></span></button>`;
}
function modelName(m, small = false) {
  return `<span class="model-index ${m.id} ${small ? "mobile-label" : ""}">${html(m.name)}</span>`;
}
function playButton(key, shortName = "") {
  return `<button class="version play" data-short="${shortName}" data-track="${key}" aria-pressed="false"></button>`;
}
function cell(s, m, compare) {
  const key = trackId(s, m);
  const r = recordings[key];
  const stats = compare
    ? `<p class="attempt">Генерация за ${r.seconds.toLocaleString("ru")} с · ${r.vram_mib.toLocaleString("ru")} МиБ</p>`
    : "";
  return `<td class="${m.id}">${modelName(m, true)}<div class="versions">${playButton(key)}
    <a class="save" href="${tracks.get(key).url}" download aria-label="Скачать ${html(tracks.get(key).label)}">${icon("download")}</a></div>${stats}</td>`;
}
function draw() {
  const compare = activeView === "compare";
  const lab = activeView === "mac";
  $("#mac").hidden = !lab;
  $("#summary").hidden = !compare;
  for (const el of [grid, progress, $(".find"), $(".toolrow .get")]) el.hidden = lab;
  document
    .querySelectorAll("[data-view]")
    .forEach((b) => b.setAttribute("aria-pressed", b.dataset.view === activeView));
  if (lab) return;
  const norm = (text) => text.toLowerCase().replaceAll("ё", "е");
  const q = norm(filter.value.trim());
  const rows = songs.filter((s) =>
    norm([s.id, s.title, s.voice, s.genre, s.bpm, s.story].join(" ")).includes(q),
  );
  const hint = compare
    ? "Под каждой записью указаны время генерации и пик видеопамяти."
    : "Нажмите на название песни, чтобы открыть текст и оба промпта.";
  progress.innerHTML = `<span class="status-num ready">${tracks.size} MP3</span> <span>${q ? "Найдено песен — " + rows.length + ". " : ""}${hint}</span>`;
  if (!rows.length) {
    grid.innerHTML =
      '<div class="empty">Песен по этому запросу нет. <button id="reset">Сбросить поиск</button></div>';
    return;
  }
  const columns = [...models.map((m) => modelName(m)), compare ? "Что слушать" : "Задание"];
  grid.innerHTML = `<table aria-label="Записи двух моделей" class="${activeView}">
    <thead><tr><th scope="col">Песня</th>${columns.map((h) => '<th scope="col">' + h + "</th>").join("")}</tr></thead>
    <tbody>${rows.map((s) =>
      `<tr><th scope="row">${identity(s)}</th>${models.map((m) => cell(s, m, compare)).join("")}
      ${compare
        ? `<td class="challenge">${html(tests[Number(s.id) - 1])}</td>`
        : `<td><button class="action" data-id="${s.id}">Текст и промпты ${icon("arrow")}</button></td>`}
      </tr>`).join("")}</tbody></table>`;
  paintPlayback();
}

function notice(message) {
  clearTimeout(timer);
  (dialog.open ? dialog : document.body).append(toast);
  toast.textContent = message;
  timer = setTimeout(() => (toast.textContent = ""), 3200);
}
async function copy(text) {
  try {
    await navigator.clipboard.writeText(text);
    notice("Скопировано");
  } catch {
    window.prompt("Скопируйте вручную", text);
  }
}
const shareUrl = () => location.origin + location.pathname + location.hash;
function showSong(s) {
  if (!dialog.open) returnTo = document.activeElement;
  $("#song-label").innerHTML =
    `<h2 id="song-title">${html(s.title)}</h2><span class="sub">${html(s.genre)} · ${s.bpm} BPM · ${html(s.voice)}</span>`;
  $("#duo").innerHTML = models.map((m) =>
    `<div class="versions ${m.id}">${playButton(trackId(s, m), m.id === "ace" ? "ACE" : "YuE2")}</div>`
  ).join("");
  const marked = (text) => html(text).replace(/^\[.+?\]$/gm, '<span class="section-mark">$&</span>');
  const values = { lyrics: s.lyrics, prompt: s.prompt };
  const button = (key, label = "Копировать") =>
    `<button class="copy" data-copy="${key}">${icon(key === "link" ? "link" : "copy")}${label}</button>`;
  const prompts = models.map((m) => {
    const key = trackId(s, m);
    const { lyrics, caption, style, ...params } = recordings[key].request;
    values[key] = caption || style;
    values[key + "-request"] = JSON.stringify(recordings[key].request, null, 2);
    const settings = Object.entries(params).map(([k, v]) => html(k + " = " + v)).join(" · ");
    return `<section class="prompt ${m.id}">
      <h3>${modelName(m)}</h3>
      <p lang="en">${html(values[key])}</p>
      <div class="settings">${settings}</div>
      <details><summary>Текст с разметкой модели</summary><div class="lyrics">${marked(lyrics)}</div></details>
      <div class="spec">${button(key, "Промпт")}${button(key + "-request", "Весь JSON")}</div>
    </section>`;
  }).join("");
  $("#detail").innerHTML = `<section><div class="spec"><h3>Текст песни</h3>${button("lyrics")}</div>
      <div class="lyrics">${marked(s.lyrics)}</div></section>
    <section class="brief"><h3>Что слушать</h3><p>${html(tests[Number(s.id) - 1])}</p>
      <details><summary>Исходное задание</summary><p>${html(s.prompt)}</p>
      <p class="desc">${html(s.story)}</p>${button("prompt")}</details>
      ${prompts}${button("link", "Ссылка на песню")}</section>`;
  $("#detail").onclick = (e) => {
    const key = e.target.closest("[data-copy]")?.dataset.copy;
    if (key) copy(key === "link" ? shareUrl() : values[key]);
  };
  paintPlayback();
  if (!dialog.open) dialog.showModal();
  dialog.scrollTop = 0;
}
function syncHash() {
  const song = songs.find((s) => location.hash === "#song-" + s.id);
  if (song) {
    showSong(song);
    return;
  }
  if (dialog.open) {
    dialog.close();
    if (location.hash === "#" + activeView) return;
  }
  if (["#compare", "#songs", "#mac"].includes(location.hash)) {
    activeView = location.hash.slice(1);
    draw();
    if (!returnTo) $("#catalog").scrollIntoView({ behavior: "instant" });
  }
}
function closeSong() {
  if (history.state?.fromTable) history.back();
  else {
    history.replaceState(null, "", location.pathname + location.search + "#" + activeView);
    dialog.close();
  }
}

function paintPlayback() {
  document.querySelectorAll("[data-track]").forEach((b) => {
    const info = tracks.get(b.dataset.track);
    const on = current === b.dataset.track && !audio.paused;
    const label = on ? "Пауза" : "Слушать";
    b.setAttribute("aria-pressed", on);
    b.setAttribute("aria-label", label + " · " + info.label);
    b.innerHTML = icon(on ? "pause" : "play") + [b.dataset.short, info.duration].filter(Boolean).join(" · ");
  });
}
function play(key) {
  const info = tracks.get(key);
  if (!info) return;
  if (current === key && !audio.paused) {
    audio.pause();
    return;
  }
  if (current !== key) {
    if (current) tracks.get(current).position = audio.ended ? 0 : audio.currentTime;
    current = key;
    player.hidden = false;
    $("#playing").textContent = info.label;
    audio.src = info.url;
    if (info.position) audio.currentTime = info.position;
    $("#player .save").href = info.url;
  }
  audio.play().catch((err) => {
    if (err.name !== "AbortError" && key === current)
      notice("Не удалось воспроизвести MP3. Попробуйте скачать запись.");
  });
}
function init() {
  for (const s of songs) {
    for (const m of models) {
      const key = trackId(s, m);
      tracks.set(key, {
        duration: recordings[key].duration,
        label: s.title + " · " + m.name,
        url: "audio/" + key + ".mp3",
      });
    }
  }
  $("#count").textContent = songs.length;
  $("#models").innerHTML = models
    .map(
      (m) =>
        `<a href="https://huggingface.co/${m.repo}" target="_blank" rel="noopener" class="model ${m.id}">${html(m.name)}${icon("open")}</a>`,
    )
    .join("");
  $("#runs").innerHTML = runs.length
    ? runs
        .map(
          (r) => `<div class="run"><h3>${html(r.model)} · ${html(r.gpu)}</h3>
     <p>${html(r.settings)}</p><p class="run-data">${html(r.metrics)}</p></div>`,
        )
        .join("")
    : "<p>Данных о прогонах пока нет.</p>";
  $("#summary").innerHTML = models.map((m) => {
    const rows = songs.map((s) => recordings[trackId(s, m)]);
    const elapsed = rows.reduce((total, r) => total + r.seconds, 0);
    const length = rows.reduce((total, r) => total + r.audio_seconds, 0);
    const format = (n) => n.toLocaleString("ru", { maximumFractionDigits: 1 });
    return `<div class="${m.id}">${modelName(m)}
      <strong>${format(60 * elapsed / length)} с</strong> на минуту музыки
      <span class="sub">${format(length / 60)} мин музыки за ${format(elapsed / 60)} мин генерации</span></div>`;
  }).join("");
  activeView = "songs";
  draw();
  syncHash();
  window.addEventListener("hashchange", syncHash);
  filter.addEventListener("input", draw);
  $(".views").onclick = (e) => {
    const view = e.target.closest("[data-view]")?.dataset.view;
    if (!view) return;
    activeView = view;
    history.replaceState(null, "", "#" + view);
    draw();
  };
  grid.onclick = (e) => {
    const b = e.target.closest("button");
    if (!b) return;
    if (b.id === "reset") {
      filter.value = "";
      draw();
      filter.focus();
    }
    if (b.dataset.id) {
      history.pushState({ fromTable: true }, "", "#song-" + b.dataset.id);
      syncHash();
    }
    if (b.dataset.track) play(b.dataset.track);
  };
  $("#share").onclick = () => copy(shareUrl());
  $("#close").onclick = closeSong;
  dialog.oncancel = (e) => {
    e.preventDefault();
    closeSong();
  };
  $("#duo").onclick = (e) => {
    const key = e.target.closest("[data-track]")?.dataset.track;
    if (key) play(key);
  };
  dialog.onclick = (e) => {
    if (e.target === dialog) closeSong();
  };
  dialog.onclose = () => {
    toast.textContent = "";
    returnTo?.focus({ preventScroll: true });
    returnTo = null;
  };
  for (const event of ["play", "pause", "ended", "error"])
    audio.addEventListener(event, paintPlayback);
  $("#stop").onclick = () => {
    const last = current;
    tracks.get(last).position = 0;
    current = null;
    audio.pause();
    audio.removeAttribute("src");
    audio.load();
    player.hidden = true;
    (grid.querySelector('[data-track="' + last + '"]') || filter).focus({ preventScroll: true });
  };
}
async function read(name) {
  const res = await fetch(name + ".json", { cache: "no-cache" });
  if (!res.ok) throw Error(name);
  return res.json();
}
try {
  [songs, { models, runs, recordings }] = await Promise.all([read("songs"), read("results")]);
  init();
} catch (error) {
  console.error(error);
  progress.innerHTML = 'Не удалось загрузить данные. <button id="retry">Обновить</button>';
  $("#retry").onclick = () => location.reload();
}
