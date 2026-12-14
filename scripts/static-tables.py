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


def subject_row(s):
    labels = {"zbs": "ЗБС", "fail": "ОПУЩЕН", "wip": "В процессе"}
    fields = [("Размер", "size"), ("Чем запускал", "runtime"), ("Скорость", "speed"),
              ("Память", "memory"), ("Что тестировал", "test")]
    cells = [f'<td><strong class="name">{escape(s["name"])}</strong>'
             f'<span class="vendor">{escape(s.get("vendor") or "")}</span></td>']
    for label, key in fields:
        cells.append(f'<td data-l="{label}">{escape(s.get(key) or "—")}</td>')
    verdict = s["verdict"]
    cells.append(f'<td>{labels[verdict]}</td>')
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
