# 009 — Скоринг: отделить финансовые операции от бытовых

## Проблема

Скоринг не отличает `Operations Manager` в ритейле от `Settlement Analyst` в брокере.
За сутки 04.12 из 76 новых лидов порог 6 прошёл один. Разбор прогона 05.12:

| Вакансия | score | Что дало балл |
|---|---|---|
| `Food Operations Analyst` | 3.9 | подстрока «operations analyst» = 2.0 + «operations» = 1.5 |
| `Director of Operations / COO` | 0.0 | «director» из EXCLUDE = −3 |
| `HR Operations Executive` | 0.0 | «senior» в описании = −3 |
| `Marketing Operations Manager` | 0.0 | «marketing» = −3 |

Механика `keyword_score()` — плоский поиск подстрок по трём спискам
(`KEYWORDS` / `SPECIFIC_KW` / `GENERAL_KW`) со штрафами из `EXCLUDE`.
Отсюда три дефекта:

1. **Нет контекста.** «operations», «financial», «compliance», «risk management»,
   «wealth», «client service» лежат в списках как самостоятельные попадания.
   Слово «operations» есть в любой отрасли, поэтому бытовые ops-вакансии
   набирают баллы наравне с биржевыми.
2. **EXCLUDE бьёт вслепую.** «manager», «senior», «director» обнуляют
   `Settlement Manager` и `Senior Reconciliation Analyst` — целевые для профиля
   роли — и одновременно не мешают мусору с теми же словами.
3. **LLM не спрашивают.** `llm_score()` возвращает keyword-результат, если тот
   ниже 2. Прогон 05.12: до скоринга 11 лидов, фактических вызовов модели — 2.
   Остальные девять получили приговор без разбора содержания, и в половине
   случаев это были ошибки разбора, а не оценка.

## Решение

`keyword_score()` перестаёт быть плоским счётчиком подстрок для основного профиля
и становится контекстным:

1. Вводятся четыре группы:
   - `FIN_CORE` (вес 3.0) — settlement, reconciliation, treasury ops, cash management,
     collateral, clearing, custody, prime brokerage, trade lifecycle, post-trade,
     break resolution, margin/funding/OTC operations, KYC/AML analyst,
     transaction monitoring, payments operations, chargebacks, fund accounting.
   - `FIN_ADJ` (вес 2.0) — fintech operations, fund accounting, asset servicing,
     risk operations, compliance officer, brokerage, capital markets.
   - `AUTO_CORE` (вес 2.0) — n8n, MCP, RAG, LLM integration, Telegram bot,
     scraping pipeline, workflow automation.
   - `GENERIC_OPS` (штраф −4 однократно) — HR, marketing, sales, food, warehouse,
     logistics, admin, customer service, recruiting, retail, hospitality.
2. Основной профиль перестаёт пользоваться старыми плоскими списками
   (`KEYWORDS` / `SPECIFIC_KW` / `GENERAL_KW` / `EXCLUDE` целиком): в них
   «financial», «compliance», «wealth», «operations», «risk management» дают
   балл сами по себе. Списки остаются только для гостевых профилей.
3. Если ни одного `FIN_CORE`/`FIN_ADJ` нет, «operations»/«analyst»/«manager»
   баллов не дают: остаётся только автоматизационный след, урезанный до 4.0.
4. `EXCLUDE` теряет «manager» и «senior» в части keyword-штрафа: сеньорность —
   вопрос гейтов в LLM (`gates.eligibility`), а не автоматического нуля.
   Роль `Settlement Manager` должна доходить до модели.
5. Порог вызова LLM остаётся 2.0, но теперь его преодолевают контекстно
   релевантные вакансии, а не случайные совпадения подстрок.

`process_guest()` сохраняет прежнее плоское поведение: гостевые профили передают
свои `keywords`, и для них работает старая ветка без изменений.

## Не входит

- Промпт LLM (`llm_score`) и шкала 8-10 / 6-8 — меняется только вход в него.
- Порог доставки (`>= 6`) и распределение по тирам.
- `passes_prefilter` — фильтр проверен 05.12 и оставлен как есть.
- Дедупликация и источники.

## Приёмка

Эталонные вакансии (реальные из `leads.db`):

| Кейс | Вакансия | Ожидание |
|---|---|---|
| подходящая | `Operations Executive - FinTech - OTC Settlement` (Coinut, PH) | ≥ 6, track=ops |
| подходящая | `Senior Reconciliation Analyst`, крипто-биржа | ≥ 6, гейт сеньорности не нулит |
| частичная | `Fintech Operations Analyst`, payments | 4–6 |
| мусор | `Food Operations Analyst` | ≤ 2 |
| мусор | `HR Operations Executive` | ≤ 2 |
| мусор | `Marketing Operations Manager` | ≤ 2 |

Плюс: бот стартует без Traceback, прогон без новых `LLM call failed`,
гостевой профиль (`process_guest`) считает по-старому.
