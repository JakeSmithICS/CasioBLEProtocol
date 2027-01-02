#!/usr/bin/env python3
"""Check report headings and model table rows against families/index.json."""
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TABLE = "| Device enum | Name match | Family index | Factory case | Evidence |"
HEADINGS = (
    "Scope",
    "GATT services and characteristics",
    "Feature and opcode table",
    "Connect sequence",
    "Connection kinds",
    "Capability matrix",
    "Payload layouts",
    "Bulk transfers",
    "Bond behaviour",
    "Differences between models",
    "Verification status",
)


def without_code_fences(text):
    pattern = r"(?ms)^(`{3,}|~{3,})[^\n]*\n.*?^\1[ \t]*$"
    return re.sub(pattern, "", text)


def read_table(text, header):
    lines = iter(text.splitlines())
    for line in lines:
        if line == header:
            next(lines, "")
            entries = []
            for row in lines:
                if not row.startswith("|"):
                    break
                entries.append(tuple(cell.strip() for cell in row.strip("|").split("|")))
            return entries
    return []


def report_path(row):
    handler = row["handler"]
    slug = handler.removesuffix("Handler").lower() if handler else "gmixgba400"
    return ROOT / "families" / slug / "protocol.md"


def expected_row(row):
    return (
        f"`{row['model']}`",
        ", ".join(f"`{name}`" for name in row["containNames"]),
        str(row["familyIndex"]),
        str(row.get("switchCase", "None")),
        "[DEC]",
    )


def check_reports():
    index = json.loads((ROOT / "families/index.json").read_text(encoding="utf-8"))
    known_models = {name for row in index for name in row["containNames"]}
    expected = defaultdict(list)
    for row in index:
        expected[report_path(row)].append(row)
    actual = set((ROOT / "families").glob("*/protocol.md"))
    issues = []
    for path in sorted(set(expected) - actual):
        issues.append(f"{path.relative_to(ROOT)}: missing report")
    for path in sorted(actual - set(expected)):
        issues.append(f"{path.relative_to(ROOT)}: no matching index entry")

    for path in sorted(actual & set(expected)):
        location = path.relative_to(ROOT)
        text = without_code_fences(path.read_text(encoding="utf-8"))
        rows = expected[path]
        handler = rows[0]["handler"]
        title = (f"{handler.removesuffix('Handler')} family protocol map"
                 if handler else f"{rows[0]['model']} protocol report")
        if re.findall(r"(?m)^# (.+)$", text) != [title]:
            issues.append(f"{location}: unexpected report title")
        if tuple(re.findall(r"(?m)^## (.+)$", text)) != HEADINGS:
            issues.append(f"{location}: headings differ from the template")
        if read_table(text, TABLE) != [expected_row(row) for row in rows]:
            issues.append(f"{location}: model table differs from families/index.json")
        if text.count("### Client flags") != 1 or text.count("### Evidence scope") != 1:
            issues.append(f"{location}: missing or repeated client flags or evidence scope")
        for mark in set(re.findall(r"\[HW(?:: ([^\]]+))?\]", text)):
            if mark not in known_models:
                issues.append(f"{location}: use a model-specific hardware mark for {mark or '[HW]'}")

    template = (ROOT / "docs/template.md").read_text(encoding="utf-8")
    begin = template.index("~~~markdown")
    end = template.index("~~~", begin + 3)
    if tuple(re.findall(r"(?m)^## (.+)$", template[begin:end])) != HEADINGS:
        issues.append("docs/template.md: skeleton headings differ from the report check")
    if issues:
        print("\n".join(issues))
        raise SystemExit(1)
    print(f"Checked {len(actual)} reports against {len(index)} device entries.")


if __name__ == "__main__":
    check_reports()
