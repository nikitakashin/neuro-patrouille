"""Keep useful HTML in both tables until the interactive views take over."""
import argparse
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--check", action="store_true")
args = parser.parse_args()


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def update(name, start, end, content):
    path = ROOT / name
    old = path.read_text(encoding="utf-8")
    before, found, rest = old.partition(start)
    _, closing, after = rest.partition(end)
    if not found or not closing:
        raise ValueError(f"Не найдена таблица в {name}")
    new = before + start + "\n" + content + "\n" + end + after
    if old != new:
        if args.check:
            raise SystemExit(f"Обновите {name} через python3 scripts/static-tables.py")
        path.write_text(new, encoding="utf-8")


LABELS = {"zbs": "ЗБС", "fail": "ОПУЩЕН", "wip": "В процессе"}


def subject_row(s):
    fields = [("Размер", "size"), ("Чем запускал", "runtime"), ("Скорость", "speed"),
              ("Память", "memory"), ("Что тестировал", "test")]
    cells = [f'<td><strong class="name">{escape(s["name"])}</strong>'
             f'<span class="vendor">{escape(s.get("vendor") or "")}</span></td>']
    for label, key in fields:
        cells.append(f'<td data-l="{label}">{escape(s.get(key) or "—")}</td>')
    verdict = s["verdict"]
    if verdict in ("zbs", "fail"):
        badge, height = ("passed", 414) if verdict == "zbs" else ("failed", 427)
        cells.append(f'<td><div class="vcell"><img class="badge" src="assets/{badge}-face.webp" '
                     f'width="900" height="{height}" alt="{LABELS[verdict]}"></div></td>')
    else:
        cells.append(f'<td>{LABELS[verdict]}</td>')
    comment = escape(s.get("comment") or "")
    if s.get("music"):
        if s["music"] == "songs":
            comment += ' <a href="suno/#compare">Послушать</a>'
        comment += ' <a href="suno/#mac">Замеры</a>'
    if s.get("episode"):
        if not s["episode"].startswith("https://www.youtube.com/"):
            raise ValueError(s["episode"])
        comment += f' <a href="{escape(s["episode"])}">Смотреть выпуск</a>'
    cells.append(f'<td data-l="Комментарий">{comment}</td>')
    return f'<tr class="{verdict}">' + "".join(cells) + "</tr>"


def song_list():
    data = read("suno/results.json")
    items = []
    for song in read("suno/songs.json"):
        links = []
        for model in data["models"]:
            key = f'{song["id"]}-{model["id"]}-a'
            if not re.fullmatch(r"[0-9]+-[a-z0-9]+-a", key):
                raise ValueError(key)
            duration = data["recordings"][key]["duration"]
            if not (ROOT / "suno/audio" / (key + ".mp3")).is_file():
                raise FileNotFoundError(key)
            links.append(f'<a href="audio/{key}.mp3">{escape(model["name"])} ({escape(duration)})</a>')
        items.append(f'<li><strong>{escape(song["title"])}</strong> · {escape(song["genre"])}'
                     f'<br>{" · ".join(links)}</li>')
    return "<ol>\n" + "\n".join(items) + "\n</ol>"


subjects = sorted(read("data/subjects.json")["subjects"], key=lambda s: s.get("tested") or "", reverse=True)
update("index.html", '<tbody id="rows">', "</tbody>", "\n".join(map(subject_row, subjects)))
update("suno/index.html", '<div id="grid">', "</div>", song_list())


BASE = "https://nikitakashin.github.io/neuro-patrouille/"


def publish(directory, title, rows, lines):
    url = BASE + directory
    data = {"@context": "https://schema.org", "@id": url + "#items", "@type": "ItemList",
            "name": title, "numberOfItems": len(rows),
            "itemListElement": [{"@type": "ListItem", "position": i, "item": row}
                                for i, row in enumerate(rows, 1)]}
    update(directory + "index.html", '<script type="application/ld+json" id="items-json">',
           "</script>", json.dumps(data, ensure_ascii=False, indent=2).replace("<", r"\u003c"))
    path = ROOT / directory / "index.md"
    content = "\n".join([f"# {title}", "", f"[Открыть страницу]({url}) · "
                         "[Сямыч](https://nikitakashin.github.io/)", "", *lines]) + "\n"
    if args.check:
        if not path.exists() or path.read_text(encoding="utf-8") != content:
            raise SystemExit(f"Обновите {path} через python3 scripts/static-tables.py")
    else:
        path.write_text(content, encoding="utf-8")


def publish_subjects():
    data = read("data/subjects.json")
    lines = [f'Устройство — {data["machine"]}. Обновлено {data["updated"]}. '
             'Замеры относятся к конкретной конфигурации и дате теста. Прочерк означает, что замера нет.',
             "", f"[Данные JSON]({BASE}data/subjects.json) · [Аналоги Suno]({BASE}suno/index.md)"]
    items = []
    for s in subjects:
        label = LABELS[s["verdict"]]
        items.append({"@type": "Thing", "name": s["name"], "description": s["test"] + ". " + label})
        lines.extend(["", f'## {s["name"]} — {label}', "", s.get("vendor") or "", ""])
        for field, title in (("tested", "Дата"), ("version", "Версия"), ("size", "Размер"),
                             ("runtime", "Запуск"), ("test", "Задача"), ("speed", "Скорость"), ("memory", "Память")):
            if s.get(field) and s[field] != "—":
                lines.append(f'- {title} — {s[field]}')
        lines.extend(["", s.get("comment") or ""])
        if s.get("music"):
            lines.extend(["", f"[Замеры]({BASE}suno/#mac)"])
            if s["music"] == "songs":
                lines.append(f"[Послушать]({BASE}suno/#compare)")
        if s.get("episode"):
            lines.extend(["", f'[Смотреть выпуск]({s["episode"]})'])
    publish("", "Нейропатруль — локальные нейросети на MacBook и RTX", items, lines)


def dec(x, digits=2):
    return f"{x:.{digits}f}".replace(".", ",")


def clock_time(seconds):
    mins, secs = divmod(round(seconds), 60)
    return f"{mins}:{secs:02d}"


def music_measurements():
    data = read("suno/measurements.json")
    mac = data["mac"]
    mem = mac["memory"]
    tracks = mac["sessions"]
    gpu = data["rtx"]
    mini = data["minimax"]
    if len(tracks) != 3 or len(gpu) != 4 or any(t["tracks"] != 10 for t in gpu):
        raise ValueError("Ожидаются три трека на Mac и четыре серии по десять песен на RTX")
    local = f'{escape(mac["device"])} · {escape(mac["chip"])}'
    subtitle = f'{mac["unified_gib"]} ГиБ · ACE {escape(mac["version"])} · {escape(mac["backend"])} · {mac["bits"]} бита'
    note = (f'При генерации минутного трека ACE занимала в среднем {dec(mem["mean_gib"])} ГиБ '
            f'общей памяти, на пике — {dec(mem["peak_gib"])} ГиБ. Для двух других треков память не измеряли.')
    out = [f'<h2 id="mac-title">{local}</h2>', f'<p class="hardware">{subtitle}</p>',
           '<div class="sessions">']
    md = [f'### {local}', '', subtitle, '', '| Задание | Музыка | Генерация | Первый звук |',
          '|---|---:|---:|---:|']
    for row in tracks:
        title = escape(row["title"])
        audio, elapsed, first = (dec(row[k]) for k in ("audio_s", "generation_s", "first_sound_s"))
        ratio = dec(row["audio_s"] / row["generation_s"])
        out.append(f'''<article class="session">
  <h3>{title}</h3>
  <p><strong>{elapsed} с</strong> на {audio} с музыки</p>
  <div class="timing"><span>Первый звук через {first} с</span><b>{ratio}×</b></div>
</article>''')
        md.append(f'| {title} | {audio} с | {elapsed} с | {first} с |')
    scope = ('Три трека созданы в ACE-Music-V1-Flash. Время генерации отсчитывали после загрузки модели. Множитель показывает, сколько секунд '
             'музыки получается за секунду работы. На Mac были другие задания и другая версия ACE, '
             'поэтому сравнивать эти результаты с RTX напрямую нельзя.')
    out += ['</div>', f'<p class="memory-note">{note}</p>', f'<p>{scope}</p>']
    md += ['', note, '', scope, '']
    gpu_title = 'RTX 3090 и 4090'
    description = ('По десять песен на каждую пару модели и видеокарты. Чем короче полоса, '
                   'тем быстрее модель генерирует минуту музыки.')
    out += [f'<h2>{gpu_title}</h2>', f'<p>{description}</p>', '<div class="cards-rtx">']
    md += ['### ' + gpu_title, '', description, '',
           '| Видеокарта | Модель | На минуту | Музыка | Генерация | Пик ОЗУ | Пик VRAM |',
           '|---|---|---:|---:|---:|---:|---:|']
    longest = max(60 * r["generation_s"] / r["audio_s"] for r in gpu)
    for device in sorted({r["gpu"] for r in gpu}):
        out.append(f'<article class="device"><h3>{escape(device)}</h3>')
        for r in (v for v in gpu if v["gpu"] == device):
            tone = 'ace' if r["model"].startswith("ACE") else 'yue'
            label = 'ACE' if tone == 'ace' else 'YuE2'
            speed = 60 * r["generation_s"] / r["audio_s"]
            ram = dec(r["ram_mib"] / 1024)
            vram = dec(r["vram_mib"] / 1024)
            audio = clock_time(r["audio_s"])
            elapsed = clock_time(r["generation_s"])
            out.append(f'''<div class="speed-row {tone}">
  <div class="meter"><b>{label}</b><span aria-hidden="true"><i style="width:{100 * speed / longest:.2f}%"></i></span><strong>{dec(speed, 1)} с</strong></div>
  <p>{audio} музыки за {elapsed} генерации</p>
  <p>ОЗУ {ram} ГиБ · VRAM {vram} ГиБ</p>
</div>''')
            md.append(f'| {device} | {label} | {dec(speed, 1)} с | {audio} | {elapsed} | {ram} ГиБ | {vram} ГиБ |')
        out.append('</article>')
    peaks = ('Длительность треков и время генерации указаны в минутах и секундах. '
             'ОЗУ и VRAM — пиковые значения для всей виртуальной машины и видеокарты при генерации.')
    aside = (f'На RTX 3090 с переносом части вычислений на CPU модель выдала около '
             f'{mini["audio_approx_s"]} с аудио за {dec(mini["generation_s"])} с. '
             'Послушал. Получился кал. Даже этот трек до конца генерить не стал, какие уж тут десять песен.')
    out += ['</div>', f'<p>{peaks}</p>', '<h3>Почему в сравнении нет MiniMax Music 3?</h3>',
            f'<p>{aside}</p>', '<a class="lab-data" href="measurements.json" download>Скачать замеры в JSON ↓</a>']
    update("suno/index.html", "<!-- measurements -->", "<!-- /measurements -->", "\n".join(out))
    return md + ['', peaks, '', '### Почему в сравнении нет MiniMax Music 3?', '', aside, '',
                 f'[Скачать замеры в JSON]({BASE}suno/measurements.json)']


def publish_music():
    url = BASE + "suno/"
    data = read("suno/results.json")
    lines = ["Для каждой песни текст и seed совпадают. Описания звучания адаптированы под модели. "
             "На каждое задание у каждой модели одна попытка. Сравнивайте произношение, ударения и вокал.",
             "", f"[Тексты и задания]({url}songs.json) · [Промпты и замеры]({url}results.json) · "
             f"[Нейропатруль]({BASE}index.md)", "", "## Оборудование и замеры", ""]
    for run in data["runs"]:
        lines.append(f'- **{run["model"]}** — {run["gpu"]}. {run["metrics"]}. {run["settings"]}')
    lines.extend(["", f"[Замеры на Mac и RTX]({url}#mac)", "", *music_measurements()])
    items = []
    for song in read("suno/songs.json"):
        lines.extend(["", f'## {song["id"]}. {song["title"]}', "",
                      f'{song["genre"]} · {song["voice"]} · {song["bpm"]} BPM', "", song["story"], ""])
        for model in data["models"]:
            key = f'{song["id"]}-{model["id"]}-a'
            track = data["recordings"][key]
            src = url + "audio/" + key + ".mp3"
            label = f'{song["title"]} — {model["name"]}'
            lines.append(f'- [{model["name"]} · MP3 · {track["duration"]}]({src}) — '
                         f'генерация {track["seconds"]} с, пик видеопамяти {track["vram_mib"]} МиБ.')
            items.append({"@type": "AudioObject", "name": label, "contentUrl": src,
                          "encodingFormat": "audio/mpeg", "inLanguage": "ru",
                          "duration": f'PT{round(track["audio_seconds"])}S', "genre": song["genre"]})
        lines.extend(["", f'[Текст и оба промпта]({url}#song-{song["id"]})'])
    publish("suno/", "Аналоги Suno — ACE Music Flash и YuE2 на русском", items, lines)


publish_subjects()
publish_music()
