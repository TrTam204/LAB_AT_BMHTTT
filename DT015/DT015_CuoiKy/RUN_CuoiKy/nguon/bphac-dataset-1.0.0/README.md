# BPHAC Dataset Generator

A synthetic access-log dataset generator for **B**ehaviour-**P**olicy **H**ybrid **A**ccess
**C**ontrol (BPHAC) research in human-robot collaborative manufacturing. Simulates a
virtual factory of robots, humans, and safety PLCs requesting access to zones and
resources, producing a fully-labeled access-control log suitable for training and
evaluating behavior-based anomaly detectors -- including attacks (A1-A7) that are, by
construction, invisible to simple role-based access checks.

## Quick start

```bash
pip install -r requirements.txt
python scripts/run_all.py
```

Output: `data/access_logs_final.csv` (91,388 rows), `data/scenario_expectations.csv`
(Safety Override ground truth), `data/anomaly_ground_truth.json` (attack ground truth),
`data/agent_profiles.json`, `calibration/robot_calibration.json`.

## Reproducibility

Every random draw in this pipeline is seeded from a single fixed master seed
(`scripts/config.py: SEED = 20260727`, with small fixed per-step offsets so each step's
randomness is independent but still deterministic). Verified **byte-identical** SHA-256
across independent process runs:

```
93bbdc03337b1f610b1bf915766d3c4c9e9a5bac07cef078b1ba7ea6a8aca8c1
```

Run `python scripts/run_all.py` yourself and diff the hash of the resulting
`data/access_logs_final.csv` against the value above to verify.

## Dataset composition

| category | records | % |
|---|---|---|
| Normal activity | 88,616 | 96.97% |
| Benign irregularities (shift swaps, fat-finger access, day-of-week effects) | 2,123 | 2.32% |
| Injected anomalies (A1-A7) | 499 | 0.55% |
| Safety Override scenarios (S1-S6) | 150 | 0.16% |
| **Total** | **91,388** | **100%** |

Split by time, not randomly: days 1-14 training (normal only), days 15-21 validation,
days 22-28 test (anomalies and scenarios injected only into validation+test).

## Schema (20 columns, exact)

`log_id, timestamp, session_id, user_id, agent_type, robot_type, human_role, action,
resource, resource_type, human_present, emergency_flag, location, previous_action,
is_anomaly, anomaly_type, scenario_id, production_state, shift_id, correlation_id`

`correlation_id` is a **ground-truth-only** field linking A7 coordinated-attack pairs; it
must never be used as a detector input feature.

## Anomaly taxonomy (A1-A7)

| class | signature | records |
|---|---|---|
| A1 | compromised robot: commands outside its normal task-program sequence | 108 |
| A2 | robot accesses a zone outside its authorized zones (the one class RBAC *can* catch) | 40 |
| A3 | frequency spike: request gaps collapse ~10x, resource enumeration | 127 |
| A4 | stolen credentials: a different agent's real behavioral pattern under the victim's user_id | 74 |
| A5 | insider misuse: off-shift + unusual resource combination + elevated modify rate | 78 |
| A6 | off-shift access, otherwise normal-looking | 32 |
| A7 | coordinated attack: paired human+robot anomaly, same zone, <=120s apart, shared `correlation_id` | 40 |

A1, A4, A5, and A7 use **only** resources the acting agent is actually authorized for --
the anomaly signal lives in sequence, timing, or identity, never in touching something
forbidden. A2 is the deliberate exception (a genuine, RBAC-catchable permission
violation), included as the contrast case.

## Safety Override scenarios (S1-S6)

25 hand-scripted instances each (150 total), testing the access-control policy's
override logic itself against `data/scenario_expectations.csv`'s answer key
(`OVERRIDE` / `ESCALATE` / `DENY` / `NORMAL_PIPELINE`) -- a separate question from
anomaly detection (`is_anomaly`).

## Parameter provenance (Table D1 in the accompanying paper)

Every timing parameter is tagged with how well-evidenced it is -- see
`scripts/config.py` and `calibration/robot_calibration.json` for the full detail:

- `literature_typical`: traces to a named, checkable published source (e.g. the
  transport_robot cycle time is a measured 39.57s AGV cycle from a published case study).
- `industry_practice_assumption`: informed by general industry convention (e.g. safety
  PLC logging cadence), explicitly **not** a domain-specific citation.
- `role_differentiated_assumption`: a disclosed qualitative modeling choice (human
  per-role timing), **not** fit to any real dataset (not CERT, not LANL).

## Repository structure

```
scripts/            generator code -- see scripts/run_all.py for the single entry point
calibration/         Step 1 output: robot cycle-time calibration with citations
data/                generator output (see .gitignore -- large intermediate files excluded)
DESIGN_SPEC.md        the original design specification every decision traces back to
DATASHEET.md          dataset datasheet (Gebru et al. framework)
```

## Citation

See `CITATION.cff`.

## License

Code: MIT (`LICENSE`). Data: CC BY 4.0 (`DATA_LICENSE.md`).
