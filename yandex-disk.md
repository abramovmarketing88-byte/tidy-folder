# Если это Яндекс.Диск Абрамова

Читать **только** когда в корне видны `AUTOZA`, `_AYI`, `KMR` или `Автозагрузка`. Иначе игнорировать.

## Слить корни автозагрузки в `AUTOZA/`

Не переименовывать сам `AUTOZA` — в фидах Авито URL `/AUTOZA/...`.

| Откуда | Куда |
|---|---|
| `KMR/` + `КМР ФОТО/` | оригинал → `AUTOZA/kmr/`; байт-в-байт копии карточек → `_duplicates/`, **не удалять** |
| `_AYI/` | `AUTOZA/_archive/ayi/` |
| `Автозагрузка/*` | в клиента внутри `AUTOZA/`; папку `Автозагрузка/` оставить пустой |

Код не в клиенты: `_git_sync_avito_skills`, `_publish_telegram-bot-mcp` → `programs/cursor/`.

## Клиенты (одно имя)

`kmr` ← KMR, КМР ФОТО, KMR2000, процесс_работ  
`vlad` ← Влад, Vlad, stoit_Vlad  
`gati` ← Гати, Gati  
`houses` ← Дома, Doma  
`sipaut` ← Сипаут, sipaut  
`auto` ← Авто, Auto  
`kamal` Камал · `sorokin` Сорокин · `yulina` Юлина · `tamara` Tamara · `piloteh` Piloteh

`Foto_mebel` / `Foto_mebel_1` / `Foto_mebel_1_2` / `Foto_mebel_3_yslugi` — не склеивать. Живой фид: `Foto_mebel_1`. Старьё → `_archive/`.

## Корень диска (EN), если убираете весь диск

`Загрузки`→`inbox`, `Видео`→`video`, `обучение`→`education`, `Образование дети`→`kids-education`, `Рабочий стол`→`desktop`, `Музыка`→`music`, `Фотокамера`→`camera`, `Лайк`→`like`. `Агентство-` не переименовывать (reparse).
