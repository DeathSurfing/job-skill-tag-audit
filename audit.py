"""Score the 50 supplied descriptions. Run with Python 3.9+."""

import csv
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ALIASES = {
    "Excel": "Microsoft Excel",
    "Financial Modeling": "Financial Modelling",
    "JS": "JavaScript",
    "ML": "Machine Learning",
    "Node": "Node.js",
    "Postgres": "PostgreSQL",
}

# These are the explicit skill clauses in the supplied templates. Node.js
# contains a period, so split sentences only at a period followed by a space.
CORE = re.compile(
    r"(?:Required: |We need someone who knows |You must be comfortable with |"
    r"You will use )(.+?)(?: every day)?\. "
)
OPTIONAL = re.compile(
    r"(?<=\. )(?:(?:Nice to have: |Bonus if you have used )(.+?)|"
    r"([^.]+) is a plus, not a must)\. "
)


def reference(description, skills):
    """Extract the reference without consulting the predictions or job title."""
    core_text, = CORE.findall(description)
    (bonus, plus), = OPTIONAL.findall(description)
    core = re.split(r", | and ", core_text)
    optional = bonus or plus
    expected = set(core) | {optional}
    if len(expected) != len(core) + 1 or not expected <= skills:
        raise ValueError(f"Check skill clauses in {description}")
    return core, optional


def score(job, skills, totals):
    core, optional = reference(job["description"], skills)
    expected = set(core) | {optional}
    # Retain the original spelling for tracing every decision back to the input.
    predicted = {}
    for raw in job["model_tags"].split(";"):
        tag = raw.strip()
        predicted.setdefault(ALIASES.get(tag, tag), tag)
    right = [raw for key, raw in predicted.items() if key in expected]
    wrong = [raw for key, raw in predicted.items() if key not in expected]
    missed_core = [skill for skill in core if skill not in predicted]
    missed_optional = [] if optional in predicted else [optional]
    missing = missed_core + missed_optional
    totals.update(
        right=len(right), wrong=len(wrong), core=len(core), optional=1,
        missed_core=len(missed_core), missed_optional=len(missed_optional),
        off_list=len(predicted.keys() - skills), exact=int(not wrong and not missing),
        core_affected=bool(missed_core), any_miss=bool(missing),
    )
    return {
        "jd_id": job["jd_id"],
        "right": "; ".join(right),
        "wrong": "; ".join(wrong),
        "missing": "; ".join(missing),
        "core": "; ".join(core),
        "optional": optional,
    }


def rate(label, count, total):
    print(f"{label}: {count}/{total} ({count / total:.1%})")


def main():
    with (ROOT / "data/skill-list.csv").open(encoding="utf-8", newline="") as stream:
        skills = {row["skill"] for row in csv.DictReader(stream)}
    counts = Counter()
    with (ROOT / "data/job-descriptions-tagged.csv").open(encoding="utf-8", newline="") as stream:
        rows = [score(job, skills, counts) for job in csv.DictReader(stream)]
    if [row["jd_id"] for row in rows] != [f"JD{i:03}" for i in range(1, 51)]:
        raise ValueError("Expected JD001 through JD050 in order")
    with (ROOT / "labels.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    expected = counts["core"] + counts["optional"]
    rate("Precision", counts["right"], counts["right"] + counts["wrong"])
    rate("Recall", counts["right"], expected)
    rate("Miss rate", counts["missed_core"] + counts["missed_optional"], expected)
    rate("Core miss rate", counts["missed_core"], counts["core"])
    rate("Optional miss rate", counts["missed_optional"], counts["optional"])
    rate("Off-list among wrong", counts["off_list"], counts["wrong"])
    rate("Jobs missing a core skill", counts["core_affected"], len(rows))
    rate("Jobs missing any skill", counts["any_miss"], len(rows))
    rate("Exact matches", counts["exact"], len(rows))


if __name__ == "__main__":
    main()
