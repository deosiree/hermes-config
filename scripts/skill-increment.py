#!/usr/bin/env python3
"""skill-increment.py: Increment skill usage counts in skill-track.tsv

Usage: skill-increment.py <skill_name> [skill_name ...]
"""

import sys
import os
from datetime import date

TSV_PATH = os.path.expanduser("~/.hermes/skill-track.tsv")
TODAY = date.today().isoformat()  # YYYY-MM-DD


def main() -> None:
    args = sys.argv[1:]
    if not args:
        print("Usage: skill-increment.py <skill_name> [...]", file=sys.stderr)
        sys.exit(1)

    # --- read existing file ---
    header_lines = []
    data_lines = []           # list of (line_index, list_of_fields) for valid rows
    name_to_data = {}         # name -> (index_in_data_lines, fields_list)
    warnings = []

    if os.path.exists(TSV_PATH):
        with open(TSV_PATH, "r") as f:
            lines = f.readlines()
        for idx, line in enumerate(lines):
            stripped = line.rstrip("\n")
            if not stripped:
                header_lines.append(line)
                continue
            if stripped.startswith("#") or "\t" not in stripped:
                header_lines.append(line)
                continue
            parts = stripped.split("\t")
            if len(parts) < 4:
                warnings.append(f"Warning: malformed row (skipped): {stripped}")
                header_lines.append(line)
                continue
            name = parts[0].strip()
            if name in name_to_data:
                warnings.append(f"Warning: duplicate name '{name}' (keeping first occurrence)")
                header_lines.append(line)
                continue
            data_lines.append((idx, parts))
            data_idx = len(data_lines) - 1
            name_to_data[name] = (data_idx, parts)
    else:
        pass

    for w in warnings:
        print(w, file=sys.stderr)

    # --- process each argument ---
    updated = []
    added = []

    for name in args:
        if name in name_to_data:
            data_idx, parts = name_to_data[name]
            old_count = int(parts[1])
            new_count = old_count + 1
            parts[1] = str(new_count)
            parts[2] = TODAY
            parts[3] = parts[3].strip()
            updated.append((name, old_count, new_count))
        else:
            new_row = [name, "1", TODAY, "false"]
            data_lines.append((None, new_row))
            added.append(name)
            data_idx = len(data_lines) - 1
            name_to_data[name] = (data_idx, new_row)

    # --- write back the TSV ---
    with open(TSV_PATH, "w") as f:
        for line in header_lines:
            f.write(line if line.endswith("\n") else line + "\n")
        for _, parts in data_lines:
            f.write("\t".join(parts) + "\n")

    # --- print summary ---
    parts_summary = []
    for name, old, new in updated:
        parts_summary.append(f"{name} (+{old}→{new})")
    for name in added:
        parts_summary.append(f"{name} (1)")
    if parts_summary:
        print(", ".join(parts_summary))

    sys.exit(0)


if __name__ == "__main__":
    main()
