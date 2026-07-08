---
description: Create, test, or improve a research-powers skill or domain pack
argument-hint: [skill or domain pack idea]
---

# Writing RP Skills

Write a new skill or domain pack (or improve an existing one) following the plugin's shared conventions.

Invoke the `writing-rp-skills` skill, which contains the authoritative workflow. Pass through the user's request: $ARGUMENTS

## Mandatory next step
After drafting, run `python3 tools/check_consistency.py` and complete at least one baseline-comparison test before opening a PR.
