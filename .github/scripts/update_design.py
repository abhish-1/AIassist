import json
import os
from datetime import datetime, timezone
from pathlib import Path


root = Path(__file__).resolve().parents[2]
design_path = root / "design.md"
event_path = Path(os.environ["GITHUB_EVENT_PATH"])
repository = os.environ["GITHUB_REPOSITORY"]
server_url = os.environ["GITHUB_SERVER_URL"]

event = json.loads(event_path.read_text(encoding="utf-8"))
commits = event.get("commits", [])
design = design_path.read_text(encoding="utf-8")

entries = []
for commit in commits:
    commit_id = commit.get("id", "")
    message = commit.get("message", "").splitlines()
    subject = message[0].strip() if message else ""
    if not commit_id or not subject or commit_id in design:
        continue

    short_id = commit_id[:7]
    commit_url = f"{server_url}/{repository}/commit/{commit_id}"
    entries.append(f"- {subject} ([`{short_id}`]({commit_url}))")

if entries:
    date = datetime.now(timezone.utc).date().isoformat()
    section = f"\n### {date}\n\n" + "\n".join(entries) + "\n"
    design_path.write_text(design.rstrip() + "\n" + section, encoding="utf-8")
