# Medical Study Templates — Layout Map

Ported from MRP v6.2.3 (`study-design` + `data-analysis-planning` skills). Layout follows the
`needs:` subpaths referenced by `skills/study-design/references/design-typology.yaml`:

- `experiment/` → typology `experiment` (`needs: study-templates/experiment`): `animal-study.md`, `qpcr.md`, `western-blot.md`
- `survey/` → typology `survey` (`needs: study-templates/survey`): `survey-qualitative.yaml` (survey/psychometrics/Delphi content only — despite the filename, it does **not** cover qualitative-interview methods)
- `protocol-templates.md`, `metrics-and-reporting.yaml`, `omics-methods.md` — root-level, cross-cutting references not tied to a single typology subpath

No content is provided for `observational/`, `benchmark/`, `simulation/`, or `qualitative/` — MRP's
medical source material doesn't cover those study types (benchmark/simulation belong to the ai-cs
domain pack); do not invent placeholder content here.
