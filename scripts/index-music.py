"""Проверить набор песен и собрать индекс реальных MP3 без загрузки на сервер."""
import argparse
import json
from pathlib import Path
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
check([m["id"] for m in models] == ["ace", "minimax", "yue"], "Проверьте модели")
keys = {f"{s['id']}-{m['id']}-{v}" for s in songs for m in models for v in "ab"}
runs = {r["id"] for r in data["runs"]}
check(len(runs) == len(data["runs"]), "ID прогонов повторяются")
for r in data["runs"]:
    check(all(r.get(f) for f in ("model", "gpu", "settings", "metrics")), f"Неполный прогон {r['id']}")
for key, value in records.items():
    check(key in keys, f"Неизвестная попытка {key}")
    check("run" not in value or value["run"] in runs, f"Нет описания прогона для {key}")
    check("seconds" not in value or value["seconds"] >= 0, f"Неверное время {key}")
    check(value.get("error") or (base / "audio" / (key+".mp3")).is_file(), f"Отсутствует {key}.mp3")

files = sorted(p for p in (base / "audio").glob("*") if p.name not in (".DS_Store", ".gitkeep"))
if files:
    check(shutil.which("ffprobe"), "Нужен ffprobe из FFmpeg для проверки MP3")
for path in files:
    key = path.stem
    check(path.suffix == ".mp3" and key in keys and not path.is_symlink(), f"Неверный путь {path.name}")
    check(0 < path.stat().st_size < 100 * 1024**2, f"Проверьте размер {path.name}")
    check(not args.check or key in records, f"Добавьте {key} в индекс запуском без --check")
    row = records.setdefault(key, {})
    check(not row.get("error"), f"Для {key} одновременно указан сбой и есть MP3")
    cmd = ["ffprobe","-v","error","-select_streams","a:0","-show_entries",
           "stream=codec_name:format=duration,format_name","-of","json",str(path)]
    probe = json.loads(subprocess.check_output(cmd))
    check(probe["format"]["format_name"] == "mp3" and probe.get("streams")
          and probe["streams"][0]["codec_name"] == "mp3", f"Нужен MP3 со звуком в {path.name}")
    seconds = round(float(probe["format"]["duration"]))
    check(seconds > 0, f"Нулевая длительность {key}")
    duration = f"{seconds // 60}:{seconds % 60:02d}"
    check(not args.check or row.get("duration") == duration, f"Обновите длительность {key}")
    row["duration"] = duration

if not args.check:
    data["recordings"] = dict(sorted(records.items()))
    (base / "results.json").write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n", encoding="utf8")
print(f"Песен {len(songs)}, моделей {len(models)}, MP3 {len(files)} из {len(keys)}, сбоев {len(records)-len(files)}")
