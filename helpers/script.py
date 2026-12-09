import json
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
ready_path = ROOT_DIR / "data" / "dhbw_courses" / "computer_science_bach_ready.json"

DHBW_CS_URL = "https://www.karlsruhe.dhbw.de/inf/studieninhalte-profil.html"

with open(ready_path, "r", encoding="utf-8") as f:
    courses = json.load(f)

for course in courses:
    course["link"] = DHBW_CS_URL

with open(ready_path, "w", encoding="utf-8") as f:
    json.dump(courses, f, indent=2, ensure_ascii=False)

print(f"Updated link for {len(courses)} courses.")