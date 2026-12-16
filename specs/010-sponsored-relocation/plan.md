# 010 — План

## 1. Конфиг (sources.json → eligibility)

```
"allow_sponsored_onsite": true,
"require_relocation": true,
"sponsor_visa_terms": [
  "visa sponsorship", "sponsor a visa", "sponsor your visa", "work permit sponsorship",
  "we will sponsor", "we sponsor", "sponsorship available", "visa support",
  "relocation and visa", "sponsorship provided", "offer sponsorship", "sponsor visas"
],
"sponsor_relocation_terms": [
  "relocation support", "relocation package", "relocation assistance",
  "relocation allowance", "relocation bonus", "relocation provided", "help you relocate",
  "support with relocation", "relocation and visa", "visa and relocation"
],
"sponsor_negative_terms": [
  "no visa sponsorship", "no sponsorship", "not offer sponsorship", "not able to sponsor",
  "unable to sponsor", "cannot sponsor", "do not sponsor", "does not sponsor",
  "without sponsorship", "sponsorship is not", "sponsorship not available",
  "must have the right to work", "must be authorized to work"
]
```

`allow_sponsored_onsite` — единственный переключатель: `false` возвращает поведение до спеки.

## 2. Код (lead_hunter_pro.py)

После `GENERIC_LOC` завести:

```python
ALLOW_SPONSORED_ONSITE = bool(_ELIG.get("allow_sponsored_onsite", False))
REQUIRE_RELOCATION = bool(_ELIG.get("require_relocation", True))
SPONSOR_VISA_TERMS = [...lower...]
SPONSOR_RELOC_TERMS = [...]
SPONSOR_NEG_TERMS = [...]

def sponsored_relocation(text):
    t = (text or "").lower()
    if not t: return False
    if any(n in t for n in SPONSOR_NEG_TERMS): return False
    if not any(v in t for v in SPONSOR_VISA_TERMS): return False
    if REQUIRE_RELOCATION and not any(r in t for r in SPONSOR_RELOC_TERMS): return False
    return True
```

В `passes_location(location, text="")`, порядок проверок:
1. `not REQUIRE_REMOTE` → True (как было).
2. пустая локация → True (как было).
3. `home_terms` → True (как было).
4. **новое**: if location is not remote and `ALLOW_SPONSORED_ONSITE and sponsored_relocation(text)` → True. A remote listing tied to a locked country remains rejected.
5. `RE_REMOTE` нет → False; `deny_geo` → False; remainder не пуст → False (как было).

Вызовы: `passes_location(location, desc)` в `parse_greenhouse_boards`,
`parse_lever_boards`, `parse_ashby_boards`. Передаётся полное `desc` (не обрезанное
до 3000), потому что абзац про релокацию обычно в конце объявления.

Лог счётчика: печатать, сколько офисных пропущено по спонсорству (для наблюдения).

## 3. LLM-промпт

- `direction`: «Also score LOW for office or hybrid roles» → «... unless the advert
  offers visa sponsorship and relocation support, in which case judge the work on its merits.»
- `constraints` gate: провал при onsite/hybrid **без** спонсорства визы и релокации.
- `preferences` dimension: удалёнка или офис со спонсорством.

## 4. Проверка

Локально, без сети: синтетические строки через `passes_location` + реальные объявления.

1. Текст из письма → True.
2. Тот же текст без блока спонсорства → False.
3. «we do not offer visa sponsorship ... relocation package» → False.
4. «Remote - Japan» → False even if its description mentions sponsorship/relocation;
   «Remote - APAC» → True; «Bangkok» → True.
5. Живой прогон ATS-парсеров на VPS: new `[Location] sponsored` counts > 0 when
   qualifying posts exist; Traceback 0.

## 5. Деплой

Бэкап → py_compile локально → scp (`lead_hunter_pro.py`, `sources.json`) →
py_compile на VPS → `bash start_bot.sh` → лог без Traceback → хвост.

## Риски

- Ложные срабатывания: слово «sponsorship» в контексте «спонсорство мероприятий».
  Митигация: требуем и визу, и релокацию; список негативов отсекает отказы.
- Наплыв офисных вакансий из США/UK. Это ожидаемо и соответствует решению владельца;
  судьбу решает скоринг по сути работы, не локация.
