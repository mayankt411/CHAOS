# Fault Awareness and Alarm Persistence Simulator

**A Human-Factors Experimental Process-Monitoring Research Workstation**  
*Designed for University Final-Year Engineering & HCI Research*

---

## 1. Project Purpose & Research Question

This simulator serves as an experimental research instrument investigating the cognitive human-factors question:

> **"When does keeping a cue after a fault has cleared improve awareness, and when does it cause confusion between a continuing fault, a recovered fault and a new recurrence?"**

The experiment examines whether distinct visual alarm representation paradigms affect:
1. **Detection of a new fault** (response latency via Spacebar).
2. **Recognition that a fault has recovered** (comprehension questions).
3. **Recognition of a continuing fault** (distinguishing ongoing abnormalities from cleared events).
4. **Recognition of a separate second fault** (identifying recurrences while a previous cue is retained).
5. **False alarm reporting** (misinterpreting cleared cues or normal operation as active faults).
6. **Concurrent cognitive load & divided attention** (continuous manual cursor pursuit error).

---

## 2. Experimental Display Conditions

All three conditions share the exact same underlying process model, pressure dynamics, normal operating range (4.0–6.0 bar), fault levels (~7.5 bar), target pursuit trajectory, response deadlines, and comprehension questions. **The only difference is visual fault information layout:**

- **Condition A (Immediate Cue Removal):**
  - Fault cue is visible **only** while the process is abnormal.
  - Upon fault recovery, the cue vanishes immediately.
  - No visual history of previous events is retained.

- **Condition B (Retained Alarm Indicator):**
  - Uses a single alarm indicator box.
  - Active fault: Displayed in unmistakable high-priority **Red** (`ACTIVE`).
  - Upon fault recovery: Transitions to a clearly distinguished **Amber** (`CLEARED / RECOVERED`) state.
  - Cue remains visible for the configured retention duration ($0.0$, $1.5$, $3.0$, or $6.0$ seconds) before fading.
  - If a second fault occurs while the cleared cue is visible, it immediately transitions back to active Red with a distinct event identifier.

- **Condition C (Separate Current Status & Recent History):**
  - Top box: Dedicated **Current Process Status** (`NORMAL` in restrained green vs `ABNORMAL` in red).
  - Bottom box: Dedicated **Recent Event History** (`CLEARED / RECOVERED` in amber during retention).
  - *Strict Experimental Control:* Displays identical semantic information and styling to Condition B without extra counters, timestamps, or warnings.

---

## 3. Scripted Scenarios

1. **Scenario 1 (No Fault):** Process remains within normal limits ($4.0 - 6.0$ bar) throughout. Measures baseline tracking and false reports.
2. **Scenario 2 (Single Brief Fault):** Process exceeds threshold ($7.5$ bar) for $1.5$ seconds, recovers, and enters retention. Measures detection and recovery awareness.
3. **Scenario 3 (One Continuing Fault):** Process becomes abnormal and remains abnormal across the trial until explicit scheduled recovery. Measures recognition of ongoing abnormalities.
4. **Scenario 4 (Two Brief Faults with Recurrence):** Fault 1 ($1.5$s) recovers, followed by a controlled normal interval ($2.0$s, $5.0$s, or $9.0$s), followed by Fault 2 ($1.5$s). Measures recognition of recurrence when previous cleared cues are visible.

---

## 4. Architecture & Directory Structure

```
Fault_Awareness_Simulator/
│
├── main.py                     # Application entry point & Pygame loop
├── config.py                   # Central configuration, themes, & parameters
├── requirements.txt            # Python dependencies
├── README.md                   # Complete documentation & user guide
│
├── core/
│   ├── experiment_controller.py# Orchestrates states, clocks, and subsystems
│   ├── event_engine.py         # Real-time monotonic scheduler & event dispatcher
│   ├── process_model.py        # Physical pressure vessel simulation (decoupled)
│   ├── cue_manager.py          # Visual alarm state machine & retention timers
│   ├── response_manager.py     # Spacebar scoring, latency, & question validation
│   └── tracking_task.py        # Continuous pursuit math & instantaneous Euclidean error
│
├── interface/
│   ├── theme.py                # Industrial HMI color palette & typography
│   ├── gauge.py                # Circular calibrated pressure dial with digital readout
│   ├── display_conditions.py   # Renderers for Conditions A, B, and C
│   ├── tracking_area.py        # Manual pursuit tracking arena with alignment reticle
│   ├── question_screen.py      # Pre-pause comprehension dialogs (Q1 & Q2)
│   ├── configuration_screen.py # Experiment setup & researcher control workstation
│   └── status_components.py    # Top metadata bar & researcher diagnostic overlay
│
├── logging_system/
│   └── event_logger.py         # Sub-second CSV logging (events, tracking, responses, summary)
│
├── scenarios/
│   └── scenario_definitions.py # Deterministic scenario event generators
│
├── data/
│   ├── logs/                   # High-resolution events, responses, and ~30Hz tracking CSVs
│   ├── configurations/         # Saved JSON/experimental configurations
│   └── exports/                # Trial summary CSV exports (Excel compatible)
│
└── tests/
    └── test_validation_suite.py# 22 automated unit & timing validation tests
```

---

## 5. Installation & Execution Instructions

### Prerequisites
- Python 3.11 or later.
- Windows, macOS, or Linux.

### Installation
Open PowerShell or Terminal and navigate to the project directory:
```powershell
cd C:\Users\Mayan\.gemini\antigravity\scratch\Fault_Awareness_Simulator
pip install -r requirements.txt
```

### Launching the Application
Launch the simulator desktop workstation:
```powershell
python main.py
```

### Running the Automated Validation Suite
Execute the 22 automated tests covering all scenarios, timing matrices, retention conditions, and logging integrity:
```powershell
python -m unittest discover -s tests -p "test_*.py"
```

---

## 6. How to Run an Experimental Session

1. **Configuration Screen:**
   - Enter **Participant ID** (e.g. `P001`) and **Trial ID** (e.g. `T01`).
   - Select **Display Condition** (`A`, `B`, or `C`).
   - Select **Scenario** (`1`, `2`, `3`, or `4`).
   - Configure **Retention Duration** (`0.0s`, `1.5s`, `3.0s`, `6.0s`).
   - Configure **Recurrence Interval** (`2.0s`, `5.0s`, `9.0s`).
   - Toggle **Researcher Validation Mode** if live diagnostic overlays are desired.
   - Click **START FORMAL TRIAL** (or run a Practice Session).

2. **Participant Instructions:**
   - Participant reads protocol instructions.
   - Press **SPACEBAR** or click to begin.

3. **Active Trial:**
   - Participant uses mouse to pursue the cyan moving target inside the tracking arena.
   - Participant presses **SPACEBAR** immediately upon detecting an abnormal fault.
   - In Researcher Mode, press **D** to toggle the diagnostic overlay.

4. **Pause Comprehension Questions:**
   - The process display is obscured.
   - Participant answers Question 1: *"Was the process normal or abnormal immediately before the pause?"* (`[1] NORMAL` or `[2] ABNORMAL`).
   - Participant answers Question 2: *"How many separate fault episodes occurred: zero, one or two?"* (`[0] ZERO`, `[1] ONE`, or `[2] TWO`).
   - Experimental clock and tracking pause during answering and resume seamlessly afterwards.

5. **Trial Completion & Data Review:**
   - Summary statistics display detection latencies, tracking accuracy, and question scores.
   - Data files are automatically written to `data/logs/` and `data/exports/`.

---

## 7. Logging & Data Structures

Four separate CSV files are generated per trial:

1. `*_events.csv`: Monotonic timestamps of `TRIAL_START`, `FAULT_ONSET`, `FAULT_RECOVERY`, `CUE_DISAPPEARED`, `PAUSE_STARTED`, `TRIAL_COMPLETED`.
2. `*_tracking.csv`: Logged at ~30 Hz recording `timestamp_s`, `mouse_x`, `mouse_y`, `target_x`, `target_y`, `tracking_error_px`, `process_state`.
3. `*_responses.csv`: Every Spacebar press, assigned fault ID, response latency, within-deadline flag, false alarm flag, question responses, and correctness.
4. `*_summary.csv`: Trial summary metrics (mean detection latency, tracking error during normal vs fault states, detection counts, question accuracies).
