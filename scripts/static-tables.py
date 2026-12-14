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
    cells.append(f'<td>{LABELS[verdict]}</td>')
    comment = escape(s.get("comment") or "")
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
        if s.get("episode"):
            lines.extend(["", f'[Смотреть выпуск]({s["episode"]})'])
    publish("", "Нейропатруль — локальные нейросети на MacBook", items, lines)


def publish_music():
    url = BASE + "suno/"
    data = read("suno/results.json")
    lines = ["Для каждой песни текст и seed совпадают. Описания звучания адаптированы под модели. "
             "На каждое задание у каждой модели одна попытка. Сравнивайте произношение, ударения и вокал.",
             "", f"[Тексты и задания]({url}songs.json) · [Промпты и замеры]({url}results.json) · "
             f"[Нейропатруль]({BASE}index.md)", "", "## Оборудование и замеры", ""]
    for run in data["runs"]:
        lines.append(f'- **{run["model"]}** — {run["gpu"]}. {run["metrics"]}. {run["settings"]}')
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
