Build a synthetic dataset generator for a research project called BPHAC (Behaviour-Policy 
Hybrid Access Control) — a human-robot collaborative manufacturing access-control system. 
Work through the tasks below IN ORDER. After each task, run its acceptance test and show 
me the result before moving to the next one. Ask me before changing any schema, taxonomy, 
or scenario definition below. Python 3.11+. Allowed dependencies: numpy, pandas, scipy, 
matplotlib, pybullet. Everything must be reproducible from one fixed random seed.

============================================================
THE CORE IDEA
============================================================
We need a dataset of access-log records from a virtual factory, where robots and humans 
both request access to resources (sensors, actuators, databases, zones). The dataset will 
be used to train and test an anomaly-detection system, so every record needs a correct 
ground-truth label (normal or anomalous, and why).

The most important design rule: NOTHING IS INVENTED. Every log record must come out of an 
agent actually "doing its job" in a simulation — never sampled from a made-up probability 
table. Robot timing must come from an actual physics simulation. Human timing must be 
calibrated to realistic, published patterns of human activity (bursty sessions, long-tailed 
gaps — not simple bell-curve randomness). This is what makes the dataset defensible as 
"synthetic but grounded in reality" rather than arbitrary.

============================================================
STEP 1 (do this first) — Physics-based robot timing calibration
============================================================
Use PyBullet (pip install pybullet, includes pybullet_data with example robot models — 
no ROS/Gazebo needed). For each of these 4 robot types, build the simplest physics scene 
that matches its job, and run its task cycle 200–500 times with small randomized starting 
conditions, to measure how long a cycle REALLY takes (with natural variation):
  - assembly_robot: arm picks up an object, places it, retracts
  - transport_robot: simple base movement between two points
  - inspection_robot: move to a viewpoint, dwell, move back
  - camera_robot: same as inspection but shorter dwell
Fit a distribution (try truncated-normal and gamma, keep whichever fits better) to each 
type's timing samples. Save these fitted parameters to calibration/robot_calibration.json 
with a "source": "pybullet_physics_sim" tag. If PyBullet setup takes more than half a day 
to get working, fall back to reasonable published industrial-robot cycle-time figures 
instead, tag the source as "literature_typical", and tell me.

============================================================
STEP 2 — The agent population and their profiles
============================================================
Create 40 robots + 25 humans + 2 safety-critical PLCs:
  Robots: 16 assembly_robot, 10 camera_robot, 8 inspection_robot, 6 transport_robot
  Humans: 14 operator, 8 technician, 3 supervisor

Each agent gets a profile with these fields:
SHARED (both humans and robots):
  entity_id, entity_type (human/robot), subtype (the specific role/type), home_zone,
  shift, authorized_resources (list — what they're PERMITTED to touch, like a real 
  role-based permission list), typical_resources (a NARROWER list — what they ACTUALLY 
  use day to day; must be a subset of authorized_resources), safety_critical (true/false)
ROBOT-ONLY:
  task_program (an ORDERED list of steps it repeats, e.g. ["read_sensor","execute_actuator",
  "read_sensor","write_log"] — NOT a probability table), cycle_time (from Step 1's 
  calibration file), mobility (fixed/mobile), fault_rate
HUMAN-ONLY:
  work_pattern (shift_routine / work_order_driven / rounds_and_approvals — matching 
  operator/technician/supervisor respectively), certification_level, experience_years, 
  absence_rate

IMPORTANT: authorized_resources vs typical_resources must genuinely differ (typical is a 
real subset, not identical to authorized) — this split is what later makes some attacks 
invisible to simple role-based checks but visible to behavior, which is the whole point 
of this research.

Do NOT include a hand-authored "predictability" label — that should only ever be computed 
afterward from the generated data, never assigned upfront.

============================================================
STEP 3 — Build the plant and run the simulation (use SimPy)
============================================================
Install simpy. Build:
  - Zones and resources (sensors, actuators, tools, databases, per zone)
  - A shift schedule: production active 06:00–22:00, with idle/changeover states, 
    occasional emergency-stop (e_stop) periods
  - A fault process: random equipment faults during active production (~2-4/day), each 
    creating a work order for a technician

Then run each agent as an actual simulated actor over 28 simulated days:
  - Robots: repeat their task_program cyclically while production is active, using the 
    Step-1 calibrated timing, with small jitter (truncated so gaps are never negative), 
    occasional retries, and legitimate off-pattern access when responding to a fault
  - Humans: operators follow shift routines (start-of-shift checks, periodic access, 
    lunch break, end-of-shift handover); technicians respond to fault work orders; 
    supervisors do rounds + occasionally cover another shift (a benign irregularity)
  - Human timing: use bursty, log-normal-style intra-session gaps with long inter-session 
    gaps (NOT simple bell-curve/Gaussian gaps) — calibrate to realistic published patterns 
    of human computer-access behavior (sessions clustered in bursts, long idle periods 
    between), the same general shape found in real insider-threat and authentication 
    research (e.g., CERT and LANL datasets in the literature)
  - Include benign irregularities that LOOK unusual but aren't attacks: shift swaps, 
    fat-finger access to an adjacent resource, day-of-week effects — label these 
    is_anomaly=False, anomaly_type="benign_irregular"

Every event becomes one row with these columns (exact names):
log_id, timestamp, session_id, user_id, agent_type, robot_type, human_role, action, 
resource, resource_type, human_present, emergency_flag, location, previous_action, 
is_anomaly, anomaly_type, scenario_id, production_state, shift_id, correlation_id

Target: 50,000–100,000 rows over the 28 days. Split by TIME (not randomly): days 1-14 
train (normal only), days 15-21 validation, days 22-28 test.

============================================================
STEP 4 — Inject anomalies (a SEPARATE step/module, run after Step 3)
============================================================
Inject these into validation/test period only, each mapped to a real security incident:
  A1 compromised robot: valid robot id, commands OUTSIDE its normal task_program 
     sequence, during active production (like Stuxnet — valid credentials, wrong behavior)
  A2 cross-zone: robot accesses a zone outside its normal permitted zones
  A3 frequency spike: request gaps collapse (e.g. divide by 10), resource enumeration
  A4 stolen human credentials: one user's records replaced by a DIFFERENT agent's 
     behavior pattern (timing/resources/actions) under the original user's id
  A5 insider misuse: legitimate human, permitted resources, but wrong pattern 
     (off-shift + unusual resource combo + elevated modify rate)
  A6 off-shift access: human accesses outside their working hours
  A7 coordinated attack (NEW, most important, inject only 15-25 of these): a PAIR of 
     records — a human anomaly (A4/A5-style) and a robot anomaly (A1-style) in the SAME 
     zone within 120 seconds of each other. Give both records in a pair the SAME 
     correlation_id (a fresh unique id per pair). This represents an insider enabling a 
     technical attack (like Triton/Stuxnet's real pattern).

CRITICAL RULE: A1, A4, and A7 anomalies must use resources that ARE in the agent's 
authorized_resources list (so a simple role-check sees nothing wrong) — the anomaly must 
be about SEQUENCE, TIMING, or WHO's really acting, not about touching a forbidden 
resource. This is what proves these attacks are invisible to basic role-based access 
control but visible to behavior-based detection — the central argument of this research.

CRITICAL RULE: correlation_id must NEVER be usable as an input feature for detection 
later — it exists purely so we (the researchers) can check whether a detector correctly 
identifies the pair. Just make sure it's clearly documented as ground-truth-only.

============================================================
STEP 5 — Safety Override scenarios (scripted by hand, not statistical)
============================================================
Add 2 safety-critical PLCs to the population (safety_critical=true). Create these 6 named 
scenarios, each instantiated 20+ times with varied timing:
  S1: safety PLC reads emergency sensor during e_stop, no supervisor present, production 
      active -> expected outcome: OVERRIDE (allow + alert + flag for mandatory review)
  S2: same as S1 but supervisor IS available -> expected: ESCALATE (ask a human)
  S3: same as S1 but production is idle (not active) -> expected: DENY
  S4: a non-safety-critical robot has an anomaly during e_stop -> expected: DENY
  S5: safety PLC anomaly targets a NON-safety resource (e.g. an inventory database) 
      -> expected: DENY (this tests that an attacker can't abuse the override)
  S6: a human requests a safety-critical resource during an emergency -> expected: 
      normal pipeline, not an override (override is for devices only)
Save scenario_expectations.csv (scenario_id, instance, expected_outcome) as the answer key.

============================================================
STEP 6 — Validate everything
============================================================
Write a check that verifies: no negative time gaps anywhere; zero anomalies in the 
training split; every anomaly class present in roughly the right proportion; every 
correlation_id appears on exactly 2 rows (one human + one robot, same zone, within 120s); 
robot cycle times show real periodicity; human timing shows realistic burstiness; A1/A4/A7 
records really do use only authorized resources (spot check this explicitly). Print a 
clear pass/fail report. Save the dataset, the calibration file, the agent profiles, and 
the scenario expectations file to a data/ folder.

Start with Step 1 now.