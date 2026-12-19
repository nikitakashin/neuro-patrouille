# Аналоги Suno — ACE Music Flash и YuE2 на русском

[Открыть страницу](https://nikitakashin.github.io/neuro-patrouille/suno/) · [Сямыч](https://nikitakashin.github.io/)

Для каждой песни текст и seed совпадают. Описания звучания адаптированы под модели. На каждое задание у каждой модели одна попытка. Сравнивайте произношение, ударения и вокал.

[Тексты и задания](https://nikitakashin.github.io/neuro-patrouille/suno/songs.json) · [Промпты и замеры](https://nikitakashin.github.io/neuro-patrouille/suno/results.json) · [Нейропатруль](https://nikitakashin.github.io/neuro-patrouille/index.md)

## Оборудование и замеры

- **ACE-Music-V1-Flash** — RTX 3090 · 24 ГиБ. 10 песен · 26,9 мин музыки · медиана 58,0 с на песню · 21,8 с на минуту музыки · пик 14,9 ГиБ VRAM · загрузка 82,4 с. Описание звучания и подсказки в секциях. Темп задан через bpm, планирование ABC отключено.
- **YuE2-3B** — RTX 3090 · 24 ГиБ. 10 песен · 27,8 мин музыки · медиана 73,6 с на песню · 26,6 с на минуту музыки · пик 9,8 ГиБ VRAM · загрузка 11,8 с. Стиль и темп переданы в style. Модель планирует мелодию и аккорды (cot = full).

[Замеры на Mac и RTX](https://nikitakashin.github.io/neuro-patrouille/suno/#mac)

### MacBook Pro · M5 Pro

24 ГиБ · ACE 0.1.0 · MLX · 4 бита

| Задание | Музыка | Генерация | Первый звук |
|---|---:|---:|---:|
| Синтвейв · 20 с | 20,00 с | 18,41 с | 16,67 с |
| Синтвейв · 60 с | 59,92 с | 26,90 с | 16,26 с |
| На берегу большого Енисея | 189,84 с | 151,64 с | 50,93 с |

При генерации минутного трека ACE занимала в среднем 5,23 ГиБ общей памяти, на пике — 7,81 ГиБ. Для двух других треков память не измеряли.

Три трека созданы в ACE-Music-V1-Flash. Время генерации отсчитывали после загрузки модели. Множитель показывает, сколько секунд музыки получается за секунду работы. На Mac были другие задания и другая версия ACE, поэтому сравнивать эти результаты с RTX напрямую нельзя.

### RTX 3090 и 4090

По десять песен на каждую пару модели и видеокарты. Чем короче полоса, тем быстрее модель генерирует минуту музыки.

| Видеокарта | Модель | На минуту | Музыка | Генерация | Пик ОЗУ | Пик VRAM |
|---|---|---:|---:|---:|---:|---:|
| RTX 3090 | ACE | 21,8 с | 26:53 | 9:47 | 7,10 ГиБ | 14,95 ГиБ |
| RTX 3090 | YuE2 | 26,6 с | 27:49 | 12:19 | 15,19 ГиБ | 9,78 ГиБ |
| RTX 4090 | ACE | 19,2 с | 26:08 | 8:21 | 9,22 ГиБ | 15,30 ГиБ |
| RTX 4090 | YuE2 | 21,9 с | 26:33 | 9:41 | 15,61 ГиБ | 9,93 ГиБ |

Длительность треков и время генерации указаны в минутах и секундах. ОЗУ и VRAM — пиковые значения для всей виртуальной машины и видеокарты при генерации.

### Почему в сравнении нет MiniMax Music 3?

На RTX 3090 с переносом части вычислений на CPU модель выдала около 10 с аудио за 54,84 с. Послушал. Получился кал. Даже этот трек до конца генерить не стал, какие уж тут десять песен.

[Скачать замеры в JSON](https://nikitakashin.github.io/neuro-patrouille/suno/measurements.json)

## 01. Мама, я всё помню

Поп-баллада · Женский вокал · 72 BPM

Дочь поздравляет маму с 55-летием. Они снова в маленькой кухне, где когда-то репетировали школьный вальс.

- [ACE-Music-V1-Flash · MP3 · 3:38](https://nikitakashin.github.io/neuro-patrouille/suno/audio/01-ace-a.mp3) — генерация 78.3 с, пик видеопамяти 15295 МиБ.
- [YuE2-3B · MP3 · 3:20](https://nikitakashin.github.io/neuro-patrouille/suno/audio/01-yue-a.mp3) — генерация 85.2 с, пик видеопамяти 9190 МиБ.

[Текст и оба промпта](https://nikitakashin.github.io/neuro-patrouille/suno/#song-01)

## 02. Лёха, тебе уже тридцать

Хип-хоп · Мужской речитатив · 98 BPM

Друзья вспоминают рыбалку без удочек, легендарную палатку и человека, который приедет за ними в любой час.

- [ACE-Music-V1-Flash · MP3 · 1:50](https://nikitakashin.github.io/neuro-patrouille/suno/audio/02-ace-a.mp3) — генерация 43.2 с, пик видеопамяти 15295 МиБ.
- [YuE2-3B · MP3 · 2:55](https://nikitakashin.github.io/neuro-patrouille/suno/audio/02-yue-a.mp3) — генерация 76.0 с, пик видеопамяти 9398 МиБ.

[Текст и оба промпта](https://nikitakashin.github.io/neuro-patrouille/suno/#song-02)

## 03. Теперь у нас одна фамилия

Свадебный поп · Мужской и женский дуэт · 88 BPM

Настя и Дима по очереди рассказывают, как перепутали пальто в кофейне и через три года оказались у загса.

- [ACE-Music-V1-Flash · MP3 · 2:47](https://nikitakashin.github.io/neuro-patrouille/suno/audio/03-ace-a.mp3) — генерация 61.9 с, пик видеопамяти 15297 МиБ.
- [YuE2-3B · MP3 · 2:31](https://nikitakashin.github.io/neuro-patrouille/suno/audio/03-yue-a.mp3) — генерация 68.4 с, пик видеопамяти 9400 МиБ.

[Текст и оба промпта](https://nikitakashin.github.io/neuro-patrouille/suno/#song-03)

## 04. Капитан Матвей

Детская песня · Солистка и детский хор · 116 BPM

Матвею семь. Он летит за седьмой свечкой для торта, а за штурвалом остаётся кот Барсик.

- [ACE-Music-V1-Flash · MP3 · 2:06](https://nikitakashin.github.io/neuro-patrouille/suno/audio/04-ace-a.mp3) — генерация 45.1 с, пик видеопамяти 15297 МиБ.
- [YuE2-3B · MP3 · 2:42](https://nikitakashin.github.io/neuro-patrouille/suno/audio/04-yue-a.mp3) — генерация 71.3 с, пик видеопамяти 9466 МиБ.

[Текст и оба промпта](https://nikitakashin.github.io/neuro-patrouille/suno/#song-04)

## 05. Пятёрочка на Ленина

Диско 80-х · Женский вокал и бэк-вокал · 122 BPM

Последняя смена года в магазине на улице Ленина. Коллектив поздравляет друг друга, пока директор дирижирует кассами.

- [ACE-Music-V1-Flash · MP3 · 2:32](https://nikitakashin.github.io/neuro-patrouille/suno/audio/05-ace-a.mp3) — генерация 54.2 с, пик видеопамяти 15299 МиБ.
- [YuE2-3B · MP3 · 3:02](https://nikitakashin.github.io/neuro-patrouille/suno/audio/05-yue-a.mp3) — генерация 81.0 с, пик видеопамяти 9820 МиБ.

[Текст и оба промпта](https://nikitakashin.github.io/neuro-patrouille/suno/#song-05)

## 06. Батя, за тебя

Русский шансон · Хриплый баритон · 78 BPM

Сын везёт отца на дачу отмечать шестидесятилетие. Двадцать лет назад на этой же дороге отец учил его водить «Ниву».

- [ACE-Music-V1-Flash · MP3 · 3:25](https://nikitakashin.github.io/neuro-patrouille/suno/audio/06-ace-a.mp3) — генерация 73.2 с, пик видеопамяти 15299 МиБ.
- [YuE2-3B · MP3 · 3:39](https://nikitakashin.github.io/neuro-patrouille/suno/audio/06-yue-a.mp3) — генерация 96.2 с, пик видеопамяти 9776 МиБ.

[Текст и оба промпта](https://nikitakashin.github.io/neuro-patrouille/suno/#song-06)

## 07. Бабушка Нина — огонь!

Частушки · Мужские и женские голоса · 146 BPM

Внуки на 75-летии Нины соревнуются в частушках. У бабушки на каждый куплет заготовлен ответ.

- [ACE-Music-V1-Flash · MP3 · 2:05](https://nikitakashin.github.io/neuro-patrouille/suno/audio/07-ace-a.mp3) — генерация 44.2 с, пик видеопамяти 15303 МиБ.
- [YuE2-3B · MP3 · 2:21](https://nikitakashin.github.io/neuro-patrouille/suno/audio/07-yue-a.mp3) — генерация 63.4 с, пик видеопамяти 9772 МиБ.

[Текст и оба промпта](https://nikitakashin.github.io/neuro-patrouille/suno/#song-07)

## 08. Последний звонок 11-Б

Поп-панк · Солист и хор класса · 168 BPM

Одиннадцатый «Б» в последний раз опаздывает на урок. Класс поздравляет с выпуском свою учительницу Елену Александровну.

- [ACE-Music-V1-Flash · MP3 · 2:10](https://nikitakashin.github.io/neuro-patrouille/suno/audio/08-ace-a.mp3) — генерация 53.1 с, пик видеопамяти 15305 МиБ.
- [YuE2-3B · MP3 · 1:57](https://nikitakashin.github.io/neuro-patrouille/suno/audio/08-yue-a.mp3) — генерация 53.9 с, пик видеопамяти 9582 МиБ.

[Текст и оба промпта](https://nikitakashin.github.io/neuro-patrouille/suno/#song-08)

## 09. Добро пожаловать, София

Колыбельная · Тихий мужской вокал · 60 BPM

Молодой отец поздравляет жену с рождением дочки и впервые пробует спеть Софии, пока в палате все спят.

- [ACE-Music-V1-Flash · MP3 · 3:08](https://nikitakashin.github.io/neuro-patrouille/suno/audio/09-ace-a.mp3) — генерация 65.4 с, пик видеопамяти 15305 МиБ.
- [YuE2-3B · MP3 · 2:03](https://nikitakashin.github.io/neuro-patrouille/suno/audio/09-yue-a.mp3) — генерация 55.8 с, пик видеопамяти 9474 МиБ.

[Текст и оба промпта](https://nikitakashin.github.io/neuro-patrouille/suno/#song-09)

## 10. Сегодня твоя ночь, Карина

Клубный EDM · Женский вокал · 128 BPM

Подруги устраивают Карине сюрприз на восемнадцатилетие. За минуту до полуночи на танцполе гаснет свет.

- [ACE-Music-V1-Flash · MP3 · 3:12](https://nikitakashin.github.io/neuro-patrouille/suno/audio/10-ace-a.mp3) — генерация 68.7 с, пик видеопамяти 15305 МиБ.
- [YuE2-3B · MP3 · 3:18](https://nikitakashin.github.io/neuro-patrouille/suno/audio/10-yue-a.mp3) — генерация 87.5 с, пик видеопамяти 10018 МиБ.

[Текст и оба промпта](https://nikitakashin.github.io/neuro-patrouille/suno/#song-10)
