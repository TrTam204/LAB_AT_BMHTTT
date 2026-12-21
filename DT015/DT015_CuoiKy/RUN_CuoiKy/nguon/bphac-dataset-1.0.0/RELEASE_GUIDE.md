# Releasing the BPHAC dataset generator — a concrete plan

This is a checklist-and-plan document, not a to-do list I'll silently execute — review it,
tell me which parts you want done now, and I'll do those specifically.

## 1. Clean up before anything goes public

Current project root has some things that should NOT ship:

| Item | Action | Why |
|---|---|---|
| `agents (1).json`, `anomaly_metadata copy.json` | **Delete** | Leftover from the flawed pre-this-project attempt (hand-authored probability tables, forbidden `predictability` label). Never used by the actual pipeline. Shipping these alongside the real generator would be actively confusing. |
| `plant/` | **Delete** | Empty directory, never populated — an early planning artifact. |
| `files (1)/` | **Exclude from release**, keep locally only | The other Claude session's reference implementation. Has a confirmed correctness bug (S5 authorization). Not something to publish as part of *your* validated generator. |
| `data/access_logs.csv`, `data/access_logs_with_anomalies.csv` | **Exclude from release** | Intermediate pipeline artifacts (Step 3 and Step 4 outputs before the final step). Only `access_logs_final.csv` is "the dataset" — shipping the intermediates invites confusion about which file is authoritative. |
| `data/validation_report_ours.json`, `data/sample_rows_and_counts.txt` | **Exclude** | Ad-hoc artifacts from this conversation's debugging, not part of the generator's real output. |
| `guide line for creating dataset.txt` | **Keep**, rename to `DESIGN_SPEC.md` or similar | This is genuinely valuable provenance — it's the actual spec every design decision traces back to. Worth publishing as documentation, not hiding. |

## 2. Two separate things to release, not one

- **The code** (the generator: `scripts/`) → GitHub. Small, text-only, version-controllable, exactly where reviewers expect to find it.
- **The data** (`access_logs_final.csv` + the four supporting files) → a repository that issues a **persistent DOI**. GitHub is not an acceptable long-term citation target for data by most journals' data-availability policies — repos can be renamed, deleted, or force-pushed. Options, cheapest/easiest first:
  - **Zenodo** (recommended): free, integrates directly with GitHub (a GitHub release auto-archives to Zenodo with a DOI), versioned, no size drama at ~19MB.
  - **Figshare** or **OSF**: equivalent alternatives, pick based on your field's convention.
  - Domain-specific: **IEEE DataPort** if targeting an IEEE venue.

Your paper's Data Availability Statement should cite the Zenodo DOI, not a GitHub URL, for exactly this reason.

## 3. Recommended repository structure

```
bphac-dataset-generator/
├── README.md                    # see §4 below
├── LICENSE                       # see §5 below
├── CITATION.cff                  # machine-readable citation metadata
├── requirements.txt              # numpy, pandas, scipy, simpy
├── DESIGN_SPEC.md                 # the original guideline doc, renamed
├── DATASHEET.md                   # see §6 below
├── scripts/                       # exactly what's in scripts/ now
│   ├── config.py
│   ├── run_all.py
│   ├── plant_layout.py
│   ├── production_schedule.py
│   ├── agent_actions.py
│   ├── human_schedule.py
│   ├── step1_calibrate_robots.py
│   ├── step1_plot_schematics.py
│   ├── step2_generate_agents.py
│   ├── step3_simulate.py
│   ├── step4_inject_anomalies.py
│   ├── step5_safety_scenarios.py
│   ├── step6_validate_all.py
│   └── stepN_acceptance_test.py  # x5
├── calibration/
│   └── robot_calibration.json     # Step 1 output, committed (small, and it's a citable artifact itself)
└── data/                          # NOT committed to git -- see below
    └── .gitkeep
```

`data/` outputs (`access_logs_final.csv`, `agent_profiles.json`, `scenario_expectations.csv`,
`anomaly_ground_truth.json`, `step3_logging_notes.json`) are regeneratable by `run_all.py` and
also the exact files uploaded to Zenodo — don't duplicate them in git; link to the DOI from the
README instead. (19MB is under GitHub's 100MB hard limit, so committing it wouldn't *break*
anything, but it bloats every clone forever for a file the DOI already serves permanently.)

## 4. README.md content plan

```markdown
# BPHAC Dataset Generator

Synthetic access-log dataset generator for behaviour-policy hybrid access control (BPHAC)
research in human-robot collaborative manufacturing.

## Quick start
    pip install -r requirements.txt
    python scripts/run_all.py
Output: data/access_logs_final.csv (91,388 rows), data/scenario_expectations.csv,
data/anomaly_ground_truth.json.

## What this is
[2-3 sentences from your paper's Section 4.1]

## Reproducibility
Fixed seed (20260727 + small per-step offsets, see scripts/config.py). Verified
byte-identical SHA-256 across independent reruns: <paste the hash>.

## Dataset schema
[the 20-column table -- pull directly from the guideline, don't hand-retype it]

## Anomaly taxonomy (A1-A7) and Safety Override scenarios (S1-S6)
[table -- source this from data/anomaly_ground_truth.json's actual `type` values and
data/scenario_expectations.csv's actual `scenario_id` prefixes, not from memory]

## Citation
If you use this dataset, please cite: [DOI once minted] and [paper once published]

## License
Code: [see LICENSE]. Data: [see DATA_LICENSE / DATASHEET.md]
```

## 5. License choice

- **Code**: MIT or Apache-2.0 — standard for research code, permissive, no ambiguity for
  reuse.
- **Data**: CC-BY-4.0 is the standard convention for released research datasets — allows
  reuse with attribution. (Not CC0 unless you specifically want to waive attribution; not a
  restrictive license, since the whole point of releasing it is reuse and citation.)

## 6. A short Datasheet (Gebru et al. framework — increasingly expected for ML dataset releases)

A few paragraphs, not a full paper section, covering:
- **Motivation**: why this dataset was created (BPHAC evaluation, no public HRC access-control
  benchmark existed).
- **Composition**: what it contains (point to Table 4.2 — once corrected).
- **Collection process**: this is where the *honesty this whole project has been built on*
  actually becomes a selling point — state plainly which parameters are `literature_typical`
  (with citations), which are `industry_practice_assumption`, which are
  `role_differentiated_assumption` (disclosed, not fit to CERT/LANL). This is exactly the
  Table D1 evidentiary-tier information already in your paper.
- **Uses**: intended (BPHAC/anomaly-detection research), and explicit non-uses (not a
  real-world security dataset, all entities synthetic).
- **Distribution**: DOI, license.
- **Maintenance**: point of contact, whether updates are planned.

## 7. Before you publish the link anywhere — final verification pass

1. Fresh clone into an empty directory, `pip install -r requirements.txt`, `python
   scripts/run_all.py` — confirm it runs with *zero* local state from this machine.
2. Confirm the SHA-256 in the README matches a fresh run's actual output.
3. Fix the three real Section 4 errors flagged above (Table 4.2 arithmetic, Table 4.4's day
   range, Table 4.5's aggregated features) before the paper and the repo can be cross-checked
   against each other by a reviewer — that consistency is exactly what you've spent this whole
   conversation building.

---

**What I can do right now, on your word**: delete the flagged cleanup items (§1), write the
actual `README.md`/`LICENSE`/`CITATION.cff`/`DATASHEET.md` files, or regenerate corrected
versions of Tables 4.2/4.4/4.5 with the verified current numbers. Tell me which.
