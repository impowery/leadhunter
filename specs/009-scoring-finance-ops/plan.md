# 009 — план

## Изменения в `lead_hunter_pro.py`

1. **Новые списки** после `EXCLUDE`:
   - `FIN_CORE` — 25–30 фраз, вес 3.0;
   - `FIN_ADJ` — 15–20 фраз, вес 2.0;
   - `AUTO_CORE` — существующие автоматизационные фразы, вес 2.0;
   - `GENERIC_OPS` — 20 слов (hr, marketing, sales, food, warehouse, logistics,
     admin, customer service, recruiting, retail, hospitality…), штраф −4 однократно.
2. **Чистка списков**: из `KEYWORDS`/`SPECIFIC_KW`/`GENERAL_KW` удаляются
   самостоятельные попадания «financial», «finance», «compliance», «wealth»,
   «client service», «investment», «operations», «risk management»,
   «implementation». Они остаются только внутри фраз с финансовым ядром.
   Из `EXCLUDE` уходят «manager» и «senior».
3. **`keyword_score()`** получает ветвление:
   - передан `kw` (гостевой профиль) → прежняя плоская логика в
     `_keyword_score_flat()`, поведение не меняется;
   - иначе → новая `_keyword_score_profile()`: считает `FIN_CORE`/`FIN_ADJ`/
     `AUTO_CORE`, при нулевом финансовом следе урезает до 4.0 и вычитает
     `GENERIC_OPS`, клампит в 0..10.
4. **`llm_score()`** не меняется: порог `kw["score"] < 2` остаётся, но теперь
   его преодолевают контекстные вакансии.

## Проверка

1. Локально: тест-скрипт на шести эталонных вакансиях из приёмки спеки,
   прогон до и после правки, таблица в `converge.md`.
2. `py_compile` локально → бэкап на VPS → `scp` → `py_compile` на VPS.
3. Перезапуск `start_bot.sh`, один боевой прогон, разбор воронки
   (`Raw` → `Age` → `Prefilter` → `Dedup` → `Score` → `>=6`).
4. Контроль `LLM call failed` и Traceback после старта.

## Риски

- Новый скоринг может поднять объём доставляемых лидов — тогда смотреть,
  не поехали ли `matched_aspects` в письмах (спека 005).
- Гостевые профили: проверяется отдельным вызовом `keyword_score` с `kw`.
