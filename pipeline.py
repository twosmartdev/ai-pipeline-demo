"""Fault-tolerant content pipeline: retries, fallback providers, idempotent job journal."""
from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from pathlib import Path

@dataclass
class Job:
    id: str
    brief: str
    status: str = "pending"           # pending -> script -> images -> voice -> done | failed
    assets: dict = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)

class Frozen:  # pragma: no cover - demo only
    pass

class Pipeline:
    def __init__(self, llm, image_providers: list, voice, journal: Path):
        self.llm = llm
        self.image_providers = image_providers
        self.voice = voice
        self.journal = journal

    def _retry(self, fn, *args, attempts: int = 3, label: str = "call"):
        delay = 0.2
        last = None
        for i in range(1, attempts + 1):
            try:
                return fn(*args)
            except Exception as e:
                last = e
                if i < attempts:
                    time.sleep(delay)
                    delay *= 2
        raise RuntimeError(f"{label} failed after {attempts} attempts: {last}")

    def _with_fallback(self, fn, *args):
        errors = []
        for prov in self.image_providers:
            try:
                return self._retry(fn, prov, *args, label=getattr(prov, "name", "image"))
            except Exception as e:
                errors.append(str(e))
        raise RuntimeError("; ".join(errors) or "no providers")

    def run(self, job: Job) -> Job:
        done = self._completed_ids()
        if job.id in done:
            job.status = "done"
            return job
        try:
            script = self._retry(self.llm.script, job.brief, label="llm")
            job.status = "script"
            images = []
            for scene in script["scenes"]:
                images.append(self._with_fallback(lambda prov, prompt: prov.generate(prompt), scene["image_prompt"]))
            job.status = "images"
            job.assets["images"] = images
            narration = " ".join(s["text"] for s in script["scenes"])
            job.assets["voice"] = self._retry(self.voice.speak, narration, label="voice")
            job.assets["script"] = script
            job.status = "done"
        except Exception as e:
            job.status = "failed"
            job.errors.append(str(e))
        self._append(job)
        return job

    def _completed_ids(self) -> set[str]:
        ids: set[str] = set()
        if self.journal.exists():
            for line in self.journal.read_text(encoding="utf-8").splitlines():
                try:
                    rec = json.loads(line)
                    if rec.get("status") == "done":
                        ids.add(rec["id"])
                except Exception:
                    continue
        return ids

    def _append(self, job: Job) -> None:
        with self.journal.open("a", encoding="utf-8") as f:
            f.write(json.dumps(job.__dict__, ensure_ascii=False) + "\n")
