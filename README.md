# AI Content Pipeline — Demo

Minimal, dependency-light demo of a fault-tolerant content pipeline in Python:

```
brief -> LLM script (JSON) -> image prompt -> image provider -> voice provider -> job state
```

The point is the **plumbing around providers**: strict structured outputs, retries with
exponential backoff, idempotency by job id, provider fallback and a persisted job journal.
Provider calls are behind small interfaces, so OpenAI/Anthropic/Flux/Kling/ElevenLabs
can be plugged in without touching the pipeline.

## Run
```bash
python demo.py
```
No API keys needed: the demo uses deterministic stub providers and writes `jobs.jsonl`.

## Layout
- `pipeline.py` — `Script`/`Scene` models, `Pipeline` with retry + fallback + idempotency
- `providers.py` — protocol-style stubs (`LLMProvider`, `ImageProvider`, `VoiceProvider`)
- `demo.py` — end-to-end run with one failing provider to show failover

## Production notes
- Replace stubs with real HTTP clients; keep timeouts and per-provider retry budgets.
- In production use Redis/BullMQ or Celery for the queue, S3 for assets, and store
  job state in Postgres (job id primary key gives idempotency for free).
