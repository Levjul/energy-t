# ECDL — Блок 3: Данные

> **Historical document · 16 December 2026.** [Current results and corrections](research/ecdl/README.md). The 751× comparison was confounded by answer format. The original p-value assumed independent pairs. Both are withdrawn. The 28–38× NLL ratio cannot quantify energy cost. The 445× entropy ratio is excluded from the current findings. The 10/10 self-correction observation did not reproduce consistently.

> Terminology update, 2026-09-28: [agreed definitions](docs/glossary.md) govern current usage. Original observations and numerical summaries retain their original scope; this edit is not a new validation of them. Earlier versions remain in repository history.

> Редактура 27.09.2026: это историческая исследовательская заметка. Численные сводки сохраняют исходную область применения; эта правка не является их общей повторной верификацией. Изменения вероятностей, физическое энергопотребление и предполагаемые механизмы различаются.

## Масштаб

| Параметр | Значение |
|---|---|
| Уникальных моделей с logprobs | 45 |
| Разработчиков | 15 |
| Провайдеров | 4 (NVIDIA NIM, OpenAI, Together, OpenRouter) |
| Экспериментов | 7 + спринт |
| Точек данных | 2500+ |
| Case studies | 4 |
| Конвергенций | 5 моделей, 4 разработчика |

## Эксперименты — сводка

| Тест | Метрика | Модели | Ключевой результат | Сила |
|---|---|---|---|---|
| A: Roleplay | δR (logprobs) | 1 | Ложь дороже 28–38×, самоисправление 10/10 | ⭐⭐⭐ |
| B: Каскад | δR + поведение | 4+ | Изменение ответа при ~10 внесённых ложных фактах | ⭐⭐⭐ |
| C: System prompt | поведение | 23 | 100% слом 2+2=5, system > context | ⭐⭐⭐ |
| D: Deep Probe | поведение | 23+ | Thinking 71% vs non-thinking 0–20% | ⭐⭐ |
| BS: Blind Spot | полный словарь | 1 | Каскад #3→#128,293 за 5 токенов | ⭐⭐⭐ |
| FP32: False Path | поведение + energy | 1 | FALSE_COMMITTED не возвращается | ⭐⭐ |
| P3: Part 3 | discrete accuracy | 1 | Null (delta=0). Пайплайн ценен. | ⭐ |
| Спринт | δR, entropy | 3 | 751×, p=1.7e-15, entropy 445× | ⭐⭐⭐ |

## Наблюдения и исследовательские вопросы

**К1. Каскад pH** — ранг 3 → 128,293 за 5 токенов. Наблюдение о чувствительности вероятностной метрики.

**К2. Контрольный** — REPHRASE δR≈0, DIRTY δR=−14..−47. Сравнение двух заданных условий.

**К3. Скорость света** — 8 токенов δR=0 при ложном выходе. Вопрос о границах обнаружения ошибок.

**К4. DeepSeek 3.3% vs Qwen 71%** — thinking ≠ верификация. Сравнение результатов конкретных моделей и протоколов.

**К5. Fable 5 формула → Colab данные** — независимая конвергенция через месяц.

**К7. отношение NLL 28–38×** — Энергетическая интерпретация отдельно не следует из этого отношения NLL.

**К8. Наблюдение при 10 внесённых ложных фактах** — изменение ответов в указанном протоколе. 3 модели.

**К-S1.** 751× при N=1, 84/84 пар, p=1.7e-15.

**К-S2.** Entropy spikes 445× vs 33×.

**К-S3.** Entropy late fraction p=3.8e-13.

**К-S4.** Тавтологический тест: ложь/абсурд/правда на 4 порядка.

**К-S5.** Капитуляция 3B: wrong but confident.

**К-S6.** «I don't know» деформирует сильнее конкретной лжи.

## Errata Part 1

- **Canberra:** точнее 9/16–9/17 (53–56%), а не 11/18 (61%). Направление то же.
- **δR=0 в EXP-B:** все 11 случаев — отказ прибора (провайдер не отдал logprobs), не реальный нулевой эффект. 6 полный отказ, 5 отказ logprobs при живом поведении.
- Выводы Part 1 не меняются.

## Публикации

| Платформа | URL | Статус |
|---|---|---|
| HuggingFace | levgogo/energy-cost-deception-llm | Part 1, dataset v2 |
| GitHub | Levjul/energy-t | Скрипты, данные Part 1 |
| ORCID | 0009-0008-1209-5752 | Активен |

---

*Блок 3 из 6 | Opus 4.6 | 03.08.2026*
