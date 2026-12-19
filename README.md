# Нейропатруль

Сайт рубрики «Нейропатруль» с канала AI Native Сямыч: тесты локальных нейронок на MacBook и вердикт **ЗБС** или **ОПУЩЕН**.

Сайт: https://nikitakashin.github.io/neuro-patrouille/

Чистый HTML, CSS и JS, без сборки. Таблица строится из `data/subjects.json`.

## [Аналоги Suno](https://nikitakashin.github.io/neuro-patrouille/suno/)

В [таблице песен](https://nikitakashin.github.io/neuro-patrouille/suno/#songs) можно послушать и скачать 20 MP3. У каждого из десяти исходных [заданий](suno/songs.json) есть по одной записи ACE-Music-V1-Flash и YuE2-3B. Для каждой пары сохранены слова и seed. Подсказки адаптированы к каждой модели. Нажатие на название открывает текст, английские промпты и параметры. Работают прямые ссылки на [песню](https://nikitakashin.github.io/neuro-patrouille/suno/#song-04) и [сравнение](https://nikitakashin.github.io/neuro-patrouille/suno/#compare).

На вкладке [Mac и RTX](https://nikitakashin.github.io/neuro-patrouille/suno/#mac) показаны три локальные сессии ACE и четыре серии на RTX. Исходные замеры лежат в [measurements.json](suno/measurements.json). После изменений запусти `python3 scripts/static-tables.py` для обновления HTML и Markdown. Поиск и прослушивание используют прежние 20 MP3 с RTX 3090.

### Обновление записей

1. Сохрани MP3 в `suno/audio/` под именами от `01-ace-a.mp3` до `10-yue-a.mp3`. Суффикс `a` означает первую попытку.
2. В [results.json](suno/results.json) обнови параметры прогонов `runs` и поля каждой записи в `recordings`. Поле `request` содержит фактический запрос, `seconds` — время генерации, `vram_mib` — пик занятой видеопамяти в МиБ. Для обеих версий песни нужен одинаковый seed.
3. Запусти `python3 scripts/index-music.py` из корня проекта. Скрипт сверяет слова с исходником и измеряет длительность через ffprobe. Перед публикацией выполни `python3 scripts/index-music.py --check`. Обнови список MP3 в HTML командой `python3 scripts/static-tables.py` и сохрани `suno/index.html` и `suno/index.md` вместе с записями. Для проверки обеих таблиц без JavaScript выполни `python3 scripts/static-tables.py --check`.

## Как добавить строку

Открой `data/subjects.json` и добавь объект в массив `subjects` (запятая между объектами, верстку трогать не надо):

```json
{
  "id": "my-model",
  "name": "Название модели",
  "vendor": "Кто сделал · параметры · лицензия",
  "version": "Q4_K_M",
  "size": "14.5 ГБ",
  "size_gb": 14.5,
  "runtime": "llama.cpp, OpenCode",
  "speed": "77 ток/с",
  "speed_tps": 77,
  "memory": "свободно 2 ГБ",
  "test": "Что именно гонял",
  "verdict": "zbs",
  "comment": "Короткий комментарий.",
  "tested": "2026-10-22",
  "episode": "https://www.youtube.com/shorts/..."
}
```

Поля:

| Поле | Что это |
|---|---|
| `id` | любое уникальное латиницей |
| `name`, `vendor`, `version` | подопытный, кто сделал, версия или квантование |
| `size`, `size_gb` | размер текстом и числом в ГБ (число нужно для сортировки) |
| `runtime` | чем и на чём запускал |
| `speed`, `speed_tps` | скорость текстом и числом токенов в секунду (для сортировки). Для не-LLM можно `null` |
| `memory` | сколько памяти съело |
| `test` | что тестировал |
| `verdict` | `zbs` (ЗБС), `fail` (ОПУЩЕН) или `wip` (в процессе) |
| `comment` | пара предложений |
| `tested` | дата `ГГГГ-ММ-ДД` или `null` |
| `episode` | ссылка на выпуск (`https://www.youtube.com/shorts/<id>`) или `null`: тогда кнопка «Все выпуски» ведёт на плейлист Нейропатруля |

Чего не мерил, пиши `"—"` (текст) или `null` (числа). Цифры только свои.

Вверху файла `updated` и `machine`: дата и на чём тестируешь.

Потом:

```bash
python3 scripts/static-tables.py
git add data/subjects.json index.html index.md
git commit -m "Подопытный: название"
git push
```

Страница обновится через минуту-две.

## Локально

```bash
python3 -m http.server 8000
```

Открыть http://localhost:8000. С диска (`file://`) таблица не загрузится: браузер не даёт читать JSON.

## Что где

- `index.html`: разметка
- `assets/style.css`, `assets/app.js`: стили и таблица (сортировка, фильтр по вердикту, поиск)
- `assets/*.webp`: плашки вердиктов, `assets/og.png`: превью для соцсетей
- `data/subjects.json`: подопытные

Команда `python3 scripts/static-tables.py` также обновляет Markdown и JSON-LD для обеих страниц. В корневом llms.txt есть ссылки на них.
