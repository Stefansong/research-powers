# AI/CS Study Templates — Layout Map

Layout follows the `needs:` subpaths referenced by `skills/study-design/references/design-typology.yaml`:

- `benchmark/` → typology `computational-benchmark` (`needs: study-templates/benchmark`): `benchmark-design.md`
- `simulation/` → typology `simulation` (`needs: study-templates/simulation`): `simulation-design.md`

No content is provided for `experiment/`, `observational/`, `survey/`, or `qualitative/` under this
pack — those typologies are covered by `domains/medical/study-templates/` (or a future
`natural-science` pack); do not invent placeholder content here. Conversely, `domains/medical/`
explicitly does not cover `benchmark/`/`simulation/` and defers to this pack — a medical-AI user
(medical + ai-cs domains) should combine medical reporting standards (e.g. TRIPOD+AI, CLAIM) with
this pack's benchmark-design template when the study is a model evaluation rather than a clinical
study.

Both templates are written to cross-reference the NeurIPS Paper Checklist's wording (claims,
limitations, reproducibility, compute disclosure) since that checklist has become the de facto
cross-venue norm for empirical ML reporting — see `reporting-standards/standards-index.yaml`.
