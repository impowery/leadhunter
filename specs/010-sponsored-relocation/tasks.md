# 010 — Задачи

- [x] T1. `sources.json` → `eligibility`: `allow_sponsored_onsite`, `require_relocation`,
      `sponsor_visa_terms`, `sponsor_relocation_terms`, `sponsor_negative_terms`.
- [x] T2. `lead_hunter_pro.py`: константы `ALLOW_SPONSORED_ONSITE`,
      `REQUIRE_RELOCATION`, `SPONSOR_*_TERMS`, функция `sponsored_relocation(text)`.
- [x] T3. `passes_location(location, text="")` — новая ветка после `home_terms`.
- [x] T4. Три вызова ATS-парсеров передают полное описание.
- [x] T5. Счётчик `[Location] sponsored` в логе (greenhouse/lever/ashby).
- [x] T6. LLM-промпт: direction, constraints gate, preferences.
- [x] T7. Оффлайн-тест `passes_location` на 6 кейсах (письмо, без спонсорства,
      негатив, Remote-Japan, Remote-APAC, Bangkok).
- [x] T8. py_compile локально и на VPS, деплой, перезапуск, лог без Traceback.
- [x] T9. Живой прогон ATS: счётчики, отсутствие регрессии по remote-лидам.
