# 009 — сходимость

## Что сделано

`keyword_score()` разделён на две ветки:

- `_keyword_score_flat()` — прежняя логика без изменений, работает для гостевых
  профилей (`process_guest` передаёт `kw`). Проверено: `kw=["n8n"]` → 2.0,
  как раньше.
- `_keyword_score_profile()` — основной профиль: `FIN_CORE` (вес 3.0),
  `FIN_ADJ` (2.0), `AUTO_CORE` (2.0), `GENERIC_OPS` (штраф −4 по заголовку,
  −2 если есть автоматизационный след), кап 8.0.

Старые списки (`KEYWORDS`, `SPECIFIC_KW`, `GENERAL_KW`, `EXCLUDE`) не тронуты:
на них живут гостевые профили. Основной профиль их не использует.

Дополнительно: матчинг переведён с подстрок на границы слов (`_kw_hits`).
Без этого `aml` срабатывал внутри `example`, `rag` внутри `storage`,
`broker` внутри `brokerage`.

## Эталонные вакансии (keyword-скор, до LLM)

| Кейс | Вакансия | Было | Стало |
|---|---|---|---|
| подходящая | Operations Executive – FinTech – OTC Settlement | 10.0 | **8.0** |
| подходящая | Senior Reconciliation Analyst | 0.0 | **8.0** |
| частичная | Fintech Operations Analyst | 10.0 | **8.0** |
| мусор | Food Operations Analyst | 2.0 | **0.0** |
| мусор | HR Operations Executive | 0.0 | **0.0** |
| мусор | Marketing Operations Manager | 0.0 | **0.0** |
| контракт | n8n Automation Engineer (contract) | 6.0 | **4.0** |

Все шесть кейсов приёмки выполнены. Главное: `Senior Reconciliation Analyst`
раньше получал 0.0 (штраф `EXCLUDE` за «senior»), а теперь 8.0. Финансовые
вакансии больше не упираются в потолок от плоского счётчика: 10.0 больше нет,
максимум 8.0, остальное решает LLM.

## Распределение на 400 реальных лидах из `leads.db`

| Метрика | Было | Стало |
|---|---|---|
| проходят вход в LLM (≥2) | 182 | 222 |
| «высоких» по keyword (≥6) | 80 | 55 |

Смысл: до модели доходит больше финансовых вакансий, а мусорных «высоких»
стало вдвое меньше — они больше не тратят вызов модели и не могут случайно
доставиться при сбое LLM (fallback на keyword).

## Боевой прогон (05.12, 05:00 UTC)

```
[Raw] Total leads collected: 1708
[Age] Dropped 889
[Lang] Dropped 12
[Prefilter] Dropped 659 of 807
[Dedup] Skipped 114 (known_urls=38866)
[Score] total=34 avg=0.9 top=[7.7, 6.4, 5.7, 5.6, 4.4]
[Filter] High-scoring leads (>=6): 1
```

Против прогона до правки: до скоринга было 11 лидов, `top=[5.8, 4.7, 4.4]`,
`avg=0.7`.

Появились целевые вакансии, которых не было ни разу за неделю:

| score | track | Вакансия |
|---|---|---|
| 7.7 | ops | Bybit: Asset/Wallet Operations |
| 6.4 | ops | Jackson Hewitt: Cash Reconciliation Analyst (доставлен, sent=1) |
| 5.7 | ops | Affirm: Bank Treasury Manager |
| 5.6 | ops | Stripe: Commercial Credit Operations Manager |
| 4.4 | ops | Stripe: Fraud Operations Manager |

Мусор отсечён на нуле: `Sr DevOps Engineer`, `Senior Analyst, Sales Strategy &
Operations`, `Coinbase: Operations Manager` (0.0 — в тексте нет ни одного
финансового словосочетания, только «operations manager»).

Bybit 7.7 не доставлен по другой причине: `[Dedup] Already sent (hash)` —
контентный хеш совпал с отправленной ранее вакансией. Это поведение дедупа,
не скоринга.

## Проверки

- `py_compile` локально и на VPS — OK.
- Бэкапы на VPS: `lead_hunter_pro.py.bak.20261205-*`.
- После последнего старта: Traceback — 0, `LLM call failed` — 0.
- Расход на модели за сутки: 6 вызовов, $0.0023.

## Уроки

- `pkill -f "lead_hunter_pro.py --loop"` из SSH-команды убивает саму команду
  (паттерн есть в её же командной строке) и возвращает 255, оставляя бота
  лежать. Перезапускать только через `bash start_bot.sh`.
- Если в тексте вакансии нет финансового словосочетания, название компании роли
  не играет: `Coinbase: Operations Manager` → 0.0. Учитывать домен компании из
  `sources.json` — отдельная тема.

## Осталось

- Дедуп: 114–146 известных из ~150 прошедших prefilter. Пока источники не
  наберут свежее, доставка будет редкой.
