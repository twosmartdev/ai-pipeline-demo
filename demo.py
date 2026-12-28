"""End-to-end demo: one image provider fails, the pipeline falls back and finishes the job."""
import json
from pathlib import Path

from pipeline import Job, Pipeline
from providers import ImageProvider, LLMProvider, VoiceProvider

def main() -> None:
    journal = Path("jobs.jsonl")
    if journal.exists():
        journal.unlink()
    failing = ImageProvider("flux-primary", fail_times=5)   # always down in this demo
    backup = ImageProvider("flux-backup", fail_times=0)
    pipe = Pipeline(LLMProvider(), [failing, backup], VoiceProvider(), journal)

    job = Job(id="job-001", brief="Telegram bot for a coffee shop that takes orders")
    job = pipe.run(job)
    print("status:", job.status)
    print("assets:", json.dumps(job.assets, indent=2, ensure_ascii=False))
    print("errors:", job.errors)

    # Idempotency: re-running the same job id does not redo the work.
    again = pipe.run(Job(id="job-001", brief="ignored"))
    print("rerun status:", again.status, "(completed job skipped)")

if __name__ == "__main__":
    main()
