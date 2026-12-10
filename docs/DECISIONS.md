# Decisions

Choices made during the unattended build, with reasons.

| # | Decision | Reason |
|---|----------|--------|
| 1 | `GLOWGUIDE_AUDIT.md` is kept at the repo root and committed. | It is the record of the starting state; it holds no secrets. |
| 2 | Git uses the machine's existing global identity. | Already configured; nothing to invent. |
| 3 | All Mongo and first-sketch code goes to `backend/legacy_reference/`; only the four JSON files go to `backend/data/`. | The brief says not to migrate Mongo code as-is. |
| 4 | `framer-motion` pinned to major 11. | Newer majors exist; 11 is a settled API for React 18. |
| 5 | Old `.env` values (including its `DB_NAME`) were not copied; old MongoDB data is not imported. | MongoDB is dropped. The old file is untouched if the data is ever wanted. |
| 6 | `.gitattributes` forces LF line endings. | Consistent files across machines. |
