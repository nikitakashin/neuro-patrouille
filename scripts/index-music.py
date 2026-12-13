"""Проверить набор песен и собрать индекс реальных MP3 без загрузки на сервер."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess

base = Path(__file__).resolve().parents[1] / "suno"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--check", action="store_true", help="только проверить, не обновлять JSON")
args = parser.parse_args()

def check(condition, message):
    if not condition:
        raise SystemExit(message)

def read(name):
    return json.loads((base / name).read_text(encoding="utf8"))

songs = read("songs.json")
data = read("results.json")
models = data["models"]
records = data["recordings"]
check([s["id"] for s in songs] == [f"{i:02d}" for i in range(1, 11)], "Нужны песни 01–10")
for field in ("title", "lyrics", "prompt"):
    check(len({s[field].strip() for s in songs if s[field].strip()}) == 10, f"Проверьте {field}")
check([m["id"] for m in models] == ["ace", "yue"], "Проверьте модели")
keys = {f"{s['id']}-{m['id']}-a" for s in songs for m in models}
check(set(records) == keys, "Нужны ровно 20 записей")
check([r["id"] for r in data["runs"]] == ["ace", "yue"], "Проверьте прогоны")
for r in data["runs"]:
    check(all(r.get(f) for f in ("model", "gpu", "settings", "metrics")), f"Неполный прогон {r['id']}")

def words(text):
    return [line for line in text.splitlines() if line.strip() and not re.fullmatch(r"\[.+\]", line)]

for song in songs:
    seeds = set()
    for model, field in (("ace", "caption"), ("yue", "style")):
        key = f"{song['id']}-{model}-a"
        value = records[key]
        check(value["run"] == model, f"Неверная модель {key}")
        check(value["seconds"] > 0 and value["audio_seconds"] > 0 and value["vram_mib"] > 0, f"Нет замеров {key}")
        request = value["request"]
        check(bool(request[field].strip()), f"Пустой промпт {key}")
        check(words(request["lyrics"]) == words(song["lyrics"]), f"Изменены слова {key}")
        tags = re.findall(r"^\[.+\]$", request["lyrics"], flags=re.MULTILINE)
        check(tags and not re.search(r"[А-Яа-яЁё]", request[field] + "".join(tags)), f"Проверьте язык {key}")
        check(isinstance(request["seed"], int), f"Нет seed {key}")
        seeds.add(request["seed"])
        check((base / "audio" / (key+".mp3")).is_file(), f"Отсутствует {key}.mp3")
    check(len(seeds) == 1, f"Разные seed у песни {song['id']}")

files = sorted(p for p in (base / "audio").glob("*") if p.name not in (".DS_Store", ".gitkeep"))
if files:
    check(shutil.which("ffprobe"), "Нужен ffprobe из FFmpeg для проверки MP3")
for path in files:
    key = path.stem
    check(path.suffix == ".mp3" and key in keys and not path.is_symlink(), f"Неверный путь {path.name}")
    check(0 < path.stat().st_size < 100 * 1024**2, f"Проверьте размер {path.name}")
    row = records[key]
    cmd = ["ffprobe","-v","error","-select_streams","a:0","-show_entries",
           "stream=codec_name:format=duration,format_name","-of","json",str(path)]
    probe = json.loads(subprocess.check_output(cmd))
    check(probe["format"]["format_name"] == "mp3" and probe.get("streams")
          and probe["streams"][0]["codec_name"] == "mp3", f"Нужен MP3 со звуком в {path.name}")
    seconds = round(float(probe["format"]["duration"]))
    check(abs(row["audio_seconds"] - float(probe["format"]["duration"])) < 0.1, f"Длительность расходится с замером {key}")
    check(seconds > 0, f"Нулевая длительность {key}")
    duration = f"{seconds // 60}:{seconds % 60:02d}"
    check(not args.check or row.get("duration") == duration, f"Обновите длительность {key}")
    row["duration"] = duration

if not args.check:
    data["recordings"] = dict(sorted(records.items()))
    (base / "results.json").write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n", encoding="utf8")
print(f"Песен {len(songs)}, моделей {len(models)}, MP3 {len(files)} из {len(keys)}")
