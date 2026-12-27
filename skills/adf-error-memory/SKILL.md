---
name: adf-error-memory
description: Record an observed recurring agent error in repo-local ADF memory.
---
# adf-error-memory

When an agent error recurs, record the observable symptom and a concrete test,
log or source reference with `adf error-add --root . --id <ID> --symptom <text>
--evidence <reference>`. Never put secrets or raw production data in the fields.
The record stays `observed` until the developer verifies the cause and fix.
Do not convert observations into permanent skills or policy on your own. Search
the relevant project task memory first; do not load all historical records.
