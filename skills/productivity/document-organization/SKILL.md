---
name: document-organization
description: >-
  Place every file in its proper directory by type — never dump loose files in
  /root/, /home/, or any bare top-level path. Covers plans, design docs, research
  notes, temporary files, and reusable templates.
---

# Document Organization

## Core Principle

**Every output file belongs in a named directory.** A file dropped in `/root/`, `/home/user/`, or any bare home directory is an accident waiting to happen — it has no context, no discoverability, and pollutes the workspace root.

## File Type → Location

| Type | Path | Naming Rule |
|------|------|-------------|
| **Implementation plans** | `.hermes/plans/` | `YYYY-MM-DD_HHMMSS-<slug>.md` |
| **Architecture memos / Design docs** | `.hermes/plans/` | `项目规划备忘-YYYY-MM-DD.md` or `YYYY-MM-DD-descriptive-slug.md` |
| **Project-level documentation** | `docs/` in project root | `docs/<topic>/<file>.md` |
| **Research notes / Investigation** | `docs/` or `.hermes/plans/` | `docs/research/<topic>.md` |
| **Scratch / throwaway** | Delete immediately after use | — |

## Naming Rules

- **Date-prefixed** for time-sensitive content: `YYYY-MM-DD-<descriptive-name>.md`
- **Semantic name** for permanent artifacts: `项目规划备忘-YYYY-MM-DD.md`
- Be descriptive enough to identify content without opening

## Pitfalls

- ❌ **Do NOT** write to `/root/`, `/home/`, `/Users/<name>/`, `~/` directly
- ❌ **Do NOT** write to `~/.hermes/` root level (config.yaml and .env are managed by other tools)
- ❌ **Do NOT** write to `~/.hermes/skills/` unless creating or updating a skill via `skill_manage`

## How to Check

Before writing any file, ask yourself:

```
1. What type of document is this? (plan / memo / report / code)
2. Does a directory for this type already exist? If not, create it.
3. Does the filename follow the naming convention above?
```

If the answer to any of these is "no", fix it before writing.

## References

- `references/hermes-directory-conventions.md` — canonical Hermes path layout from official docs and built-in skills
- `templates/plan-template.md` — model template for a well-organized plan file
