---
paths:
  - "data/*.tsv"
  - "facilities/**/*.tsv"
---

# Editing the tables

- Read "Editing rules" in `docs/data-dictionary.md` before the first edit of a session.
- Put exactly one real tab between fields and keep the header's field count, including empty fields.
- Run `make research` after each edit. It checks every table in about a second.
