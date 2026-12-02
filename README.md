# Лабораторная работа № 9 — LLM gateway для игровых NPC

**Стек:** Python 3.11, FastAPI, Redis, Docker Compose, Prometheus, Locust. В официальном задании для этой лабораторной указан Python-стек.

Gateway принимает запрос NPC по `POST /v1/chat`, проверяет клиентский API-ключ, применяет Redis token bucket, фильтрует вход, выбирает модель по сложности реплики, получает ответ с retry/fallback, очищает ответ, кеширует его и пишет метрики. В `.env.example` включён `LLM_PROVIDER=stub`, поэтому демо запускается без внешнего API-ключа. Для реальной модели задайте `openai` или `anthropic` и ключ провайдера.

## Запуск

```powershell
Copy-Item .env.example .env
docker compose up --build
```

Health: `http://localhost:8000/health`, Prometheus: `http://localhost:8000/metrics`.

```powershell
$body = @{ npc = 'trader'; message = 'Привет, что продаёшь?' } | ConvertTo-Json
Invoke-RestMethod http://localhost:8000/v1/chat -Method Post -Headers @{ 'X-API-Key' = 'dev-key' } -ContentType 'application/json' -Body $body
```

Повтор одинакового сообщения возвращает `cached: true`. Сложные запросы направляются на сильную модель, короткие — на дешёвую. Для теста retry/fallback задайте неверный ключ основного провайдера и доступный резервный ключ.

## Проверки

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e '.[dev]'
pytest
ruff check gateway tests loadtest
```

Нагрузочный прогон по умолчанию использует заглушку, чтобы измерять gateway/Redis без стоимости внешней модели:

```powershell
locust -f loadtest/locustfile.py --host http://localhost:8000 --users 20 --spawn-rate 5 --run-time 60s --headless --csv results/locust
```

Locust сохраняет latency percentiles и request throughput в `results/locust_*.csv`; hit/miss кеша доступны через `/health`. Перед прогоном очистите Redis (`docker compose exec redis redis-cli FLUSHDB`), повторите тест с отключённым кешем или с уникальными репликами и сравните с повторяющимися запросами.

## Материалы

- `docs/report.md` — черновик отчёта с проверяемыми результатами.
- `tests/` — проверки auth, rate limit, маршрутизации, кеша и модерации.
- `loadtest/locustfile.py` — сценарий нагрузки.

Перед сдачей заполните ФИО и группу, выполните нагрузочный прогон на своём компьютере и добавьте его CSV в отчёт. Видео и публикация репозитория зависят от требований преподавателя.
