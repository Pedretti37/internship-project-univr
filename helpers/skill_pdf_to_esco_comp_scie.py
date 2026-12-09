import sys
from pathlib import Path
import uuid
# Ensure project root (internship-project-univr) is on Python's import path
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import json
import time
from typing import Dict, List
from app.models import Course, Skill  # Adjust import path if needed
from app.esco.escoAPI import get_esco_skills_list  # Your existing ESCO helper

# Extracted search keywords mapped to each DHBW module code
MODULE_SKILL_QUERIES: Dict[str, List[str]] = {
    "T4INF1001": ["linear algebra", "discrete mathematics", "matrices"],
    "T4INF1002": ["formal logic", "algorithm design", "declarative programming"],
    "T4INF1003": ["algorithms", "data structures", "computational complexity"],
    "T4INF1004": ["object-oriented programming", "procedural programming", "software debugging"],
    "T4INF1005": ["project management", "business administration", "intercultural communication", "data protection"],
    "T4INF1006": ["digital electronics", "logic circuits", "Boolean algebra"],
    "T4INF1007": ["calculus", "mathematical analysis"],
    "T4INF2001": ["statistics", "numerical analysis", "probability theory"],
    "T4INF2002": ["automata theory", "formal languages", "compiler construction"],
    "T4INF2003": ["software engineering", "requirements engineering", "UML", "software testing", "version control"],
    "T4INF2004": ["database management systems", "SQL", "relational databases", "data modelling"],
    "T4INF2005": ["computer architecture", "operating systems", "assembly language"],
    "T4INF2006": ["cyber security", "cryptography", "network security", "application security"],
    "T4_3101": ["academic writing", "scientific research"],
    "T4_1000": ["industrial engineering", "scientific research"],
    "T4_2000": ["project management", "scientific research"],
    "T4_3000": ["research methods", "project planning"],
    "T4INF1301": ["electrical engineering", "circuit analysis", "MATLAB"],
    "T4INF1302": ["physics", "mechanics", "optics"],
    "T4INF2101": ["computer networking", "TCP/IP", "HTML", "CSS"],
    "T4INF3102": ["software architecture", "software quality assurance", "DevOps", "usability engineering"],
    "T4INF3301": ["distributed systems", "software quality", "fieldbus"],
    "T4INF3302": ["computer graphics", "image processing", "neural networks"],
    "T4_3300": ["academic writing", "problem solving"],
    "T4INF1901": ["Linux", "electronics", "electrical engineering"],
    "T4INF4216": ["web development", "embedded systems", "microcontrollers"],
    "T4INF4220": ["signal processing", "network protocols", "routing"],
    "T4INF3602": ["artificial intelligence", "machine learning", "deep learning", "neural networks"],
    "T4INF3905": ["wireless networks", "network management", "cloud computing", "software-defined networking"],
    "T4INF3906": ["computer science", "applied research"],
    "T4INF3911": ["process automation", "real-time systems", "sensors", "actuators"],
    "T4INF4312": ["natural language processing", "speech recognition", "knowledge representation"],
    "T4INF4330": ["control engineering", "simulation", "Petri nets"],
    "T4INF4362": ["digital signal processing", "process automation", "fieldbus"],
    "T4INF4366": ["mechanical engineering", "CAD", "product lifecycle management"],
    "T4INF4900": ["robotics", "cryptography", "finite element analysis", "ERP systems", "high-performance computing", "mobile application development", "digital forensics", "Rust"],
    "T4INF4214": ["business process modelling", "workflow management", "Linux"],
    "T4INF4215": ["Linux", "system administration", "object-oriented programming"],
    "T4INF4224": ["signal processing", "robotics", "Linux"],
    "T4INF4225": ["web development", "web security", "Linux"],
    "T4INF4275": ["business process management", "workflow management"],
    "T4INF4311": ["data mining", "data visualisation", "Industry 4.0", "database programming"],
    "T4INF4337": ["artificial intelligence", "machine learning", "multi-agent systems", "evolutionary algorithms"],
    "T4INF4228": ["Linux", "information security", "intrusion detection", "encryption"],
    "T4INF4229": ["cloud infrastructure", "IT infrastructure management", "Amazon Web Services", "Microsoft Azure"],
    "T4INF4230": ["cryptography", "finite element analysis", "partial differential equations"],
    "T4INF4231": ["image processing", "human-computer interaction", "user experience", "accessibility"],
}

# 1-9 Scale: Year 1 -> 3, Year 2 -> 5, Year 3 -> 7
MODULE_LEVELS: Dict[str, int] = {
    # 1. Studienjahr (Level 3)
    "T4INF1001": 3, "T4INF1002": 3, "T4INF1003": 3, "T4INF1004": 3, "T4INF1005": 3,
    "T4INF1006": 3, "T4INF1007": 3, "T4_1000": 3, "T4INF1301": 3, "T4INF1302": 3,
    "T4INF1901": 3,
    # 2. Studienjahr (Level 5)
    "T4INF2001": 5, "T4INF2002": 5, "T4INF2003": 5, "T4INF2004": 5, "T4INF2005": 5,
    "T4INF2006": 5, "T4_2000": 5, "T4INF2101": 5, "T4INF4216": 5, "T4INF4220": 5,
    "T4INF4366": 5, "T4INF4214": 5, "T4INF4215": 5, "T4INF4224": 5, "T4INF4225": 5,
    # 3. Studienjahr & Bachelorarbeit (Level 7)
    "T4_3101": 7, "T4_3000": 7, "T4INF3102": 7, "T4INF3301": 7, "T4INF3302": 7,
    "T4_3300": 7, "T4INF3602": 7, "T4INF3905": 7, "T4INF3906": 7, "T4INF3911": 7,
    "T4INF4312": 7, "T4INF4330": 7, "T4INF4362": 7, "T4INF4900": 7, "T4INF4275": 7,
    "T4INF4311": 7, "T4INF4337": 7, "T4INF4228": 7, "T4INF4229": 7, "T4INF4230": 7,
    "T4INF4231": 7,
}

def populate_courses(
    input_path: Path = ROOT_DIR / "data" / "dhbw_courses" / "computer_science_bach_raw.json",
    output_path: Path = ROOT_DIR / "data" / "dhbw_courses" / "computer_science_bach_ready.json",
    language: str = "en",
) -> List[Course]:
    with open(input_path, "r", encoding="utf-8") as f:
        raw_courses = json.load(f)

    skill_cache: Dict[str, Skill | None] = {}
    enriched_courses: List[Course] = []

    for item in raw_courses:
        course = Course(**item)
        course.id = str(uuid.uuid4())  # Assign a unique ID to each course
        module_code = course.title.split("(")[-1].rstrip(")")
        keywords = MODULE_SKILL_QUERIES.get(module_code, [])
        skill_level = MODULE_LEVELS.get(module_code, 3)

        seen_uris = set()
        course_skills: List[Skill] = []

        for kw in keywords:
            if kw not in skill_cache:
                matches = get_esco_skills_list(keyword=kw, language=language, limit=1)
                skill_cache[kw] = matches[0] if matches else None
                time.sleep(0.1)

            matched_skill = skill_cache[kw]
            if matched_skill and matched_skill.uri not in seen_uris:
                seen_uris.add(matched_skill.uri)
                course_skills.append(matched_skill.model_copy(update={"level": skill_level}))

        course.skills_covered = course_skills
        enriched_courses.append(course)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(
            [c.model_dump(mode="json") for c in enriched_courses],
            f,
            indent=2,
            ensure_ascii=False,
        )

    return enriched_courses

if __name__ == "__main__":
    courses = populate_courses(language="en")
    print(f"Populated {len(courses)} courses -> data/dhbw_courses/computer_science_bach_ready.json")