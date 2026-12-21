# Диаграммы к лабораторной работе № 3.1

## PlantUML + расширение для SysML (`plantuml/`)

SysML-диаграммы выполнены в PlantUML с подключаемой библиотекой-расширением `sysml.puml` (стереотипы `block`, `part`, `system`, `external`, `actor`, композиция, потоки данных, оформление блоков и диаграмм активности). В каждой диаграмме подключение: `!include sysml.puml`.

- `01_context.puml` — контекстная диаграмма;
- `02_bdd.puml` — Block Definition Diagram (8 подсистем с атрибутом «Описание»);
- `03_ibd.puml` — Internal Block Diagram (потоки данных между подсистемами);
- `04_activity_detection.puml` — диаграмма активности: обнаружение записи и постановка в очередь;
- `05_activity_processing.puml` — диаграмма активности: обработка записи;
- `06_activity_model_loading.puml` — диаграмма активности: загрузка моделей при первом запуске.

Для каждого файла рядом лежат экспорт `.png` (используется в отчёте и презентации) и `.svg`.

## draw.io (сохранены)

- `01_context.drawio`, `02_bdd.drawio`, `03_ibd.drawio`;
- `04_activity_detection.drawio`, `05_activity_processing.drawio`, `06_activity_model_loading.drawio`.

Эти же диаграммы в draw.io (фигуры встроенной библиотеки SysML) оставлены в корне `diagrams/` вместе с экспортом `.png` и `.svg`.

## Диаграммы последовательности

`seq_01_startup` … `seq_06_manage` скопированы из `structure/sequence-diagram/` (`.svg` — оригинал, `.png` — рендер для отчёта).
