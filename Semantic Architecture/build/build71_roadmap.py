"""Add the phased adoption roadmap to Semantic Architecture v7.1 (no new version).

Reads v71_base.md (written by build71.py) and writes v71.md. It replaces the all-at-once reading of D46 with a phased adoption roadmap proposed to IT: governed metrics
first on the fabric, both paths measured side by side, and a gate per question type where IT decides.
"""
import re
import shutil
from PIL import Image

W = "/home/claude/hsga/work/"
FIGS = "/home/claude/hsga/figs/"
s = open(W + "v71_base.md", encoding="utf8").read()


def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit(f"expected {count} of {old[:90]!r}, found {n}")
    s = s.replace(old, new)


def img(name, caption):
    shutil.copy(FIGS + name, W + "media/" + name)
    w, h = Image.open(FIGS + name).size
    return f'![](media/{name}){{width="5.833333333333333in" height="{5.833333333333333 * h / w:.4f}in"}}\n\n*{caption}*'


# ---------------------------------------------------------------- title and document control
rep("built, and moves the engineering views of the Semantic Architecture Explorer into Addendum G so the Explorer can be built from it too.",
    "built, and moves the engineering views of the Semantic Architecture Explorer into Addendum G so the Explorer can be built from it too. "
    "It also replaces the all-at-once move of Cortex to the execution layer with a phased adoption roadmap proposed to "
    "IT: governed metrics first, both paths measured side by side, and a gate per question type at which IT "
    "decides (section 16.25).")
cur = [l for l in s.split("\n") if l.startswith("| Current version | 7.1,")][0]
rep(cur, cur.replace("four statements left over from 6.2 are corrected (section 2).",
                     "four statements left over from 6.2 are corrected (section 2); and the move from Cortex Agents to the "
                     "fabric is phased in one question type at a time, starting with governed metrics, measured side by side "
                     "and decided by IT at gates (section 16.25, D49)."))
rep("at the D46 gate on Cortex as the execution layer,", "at each fabric adoption gate (F1 to F4, section 16.25),")

# ---------------------------------------------------------------- version history and change list
row71 = [l for l in s.split("\n") if l.startswith("| 7.1 | 2026-12-06 |")][0]
ADD = ("Adds section 16.25, a phased adoption roadmap for moving governed questions from Cortex Agents to the fabric, "
       "written to work with IT: governed metrics move first while Cortex Agents keep serving every other question; both "
       "paths run side by side and are measured on latency, first-pass yield, cost per resolved conversation and answer "
       "agreement on the gold set; at each gate IT decides per question type; a moved type can be moved back by "
       "configuration; exploratory analysis stays on Cortex Agents. Adds Figure 27, D49 and SU-14 and refines D46 and SU-11. ")
assert row71.count("No invariant, asset type") == 1
rep(row71, row71.replace("No invariant, asset type", ADD + "No invariant, asset type"))
rep("### Changes in 7.1 that alter earlier statements\n\n",
    "### Changes in 7.1 that alter earlier statements\n\n"
    "-   **D46 is phased, measured and decided by IT.** 7.0 describes Cortex as the execution layer under the "
    "fabric as the architecture, adopted in phases. From 7.1 that is the target state only. Until IT moves a question "
    "type at a gate, Cortex Agents keep serving it as they do today (section 16.25, D49).\n"
    "-   **Governed metrics first.** The first and only question type in scope before gate F1 is the governed metric. "
    "Every other question type stays on Cortex Agents.\n"
    "-   **Exploratory analysis is not a candidate.** It stays on Cortex Agents and Cortex Analyst at every gate.\n")

# ---------------------------------------------------------------- 16.1, 16.13, 16.24 consistency
rep("and Cortex AI SQL functions for extraction at design time (16.13, D46).",
    "and Cortex AI SQL functions for extraction at design time (16.13, D46). This is the target state. It is reached one "
    "question type at a time, starting with governed metrics; until IT moves a type at a gate, Cortex Agents keep "
    "serving it (16.25, D49).")
rep("For governed questions the fabric reasons once and Snowflake executes close to the data.",
    "This is the target state, reached one question type at a time (16.25). For each governed question type that IT "
    "has moved at a gate, the fabric reasons once and Snowflake executes close to the data.")
rep("4. **Phased adoption.** Governed metrics move first; both paths run in parallel on the gold set; further question types move only when SU-10 to SU-12 support it at a gate (D46).",
    "4. **Phased adoption.** Governed metrics move first; both paths run side by side on the same questions; further "
    "question types move only when the measurements support it at a gate, and IT decides (16.25, D49).")
rep("| Compass (governed questions) | The Compass experience calls the fabric's front door directly, or through a thin Cortex agent that passes the turn through unchanged; Cortex works for the fabric as the execution layer (below) |",
    "| Compass (governed questions) | Until a gate moves a question type, Cortex Agents serve it as today. For a moved type, the Compass experience calls the fabric's front door directly, or through a thin Cortex agent that passes the turn through unchanged; Cortex works for the fabric as the execution layer (below, 16.25) |")
a = s.index("*Amended in 7.0:* shadow mode also baselines first-pass yield per gate (SU-01).")
b = s.index("\n", a)
s = s[:a] + ("*Amended in 7.0 and 7.1:* shadow mode also baselines first-pass yield per gate (SU-01). A decision-holon "
             "phase follows M4 for consequence classes K0 to K2 only. The move of governed questions from Cortex Agents "
             "to the fabric follows its own roadmap, gates F1 to F4 in section 16.25, where IT decides each step.") + s[b:]

# ---------------------------------------------------------------- measures
rep("| SU-11 | Cost per resolved conversation (T-V4) by path: native Cortex agent against fabric with Cortex as worker | Fabric path no higher than native at the D46 gate | Run-cost and resolution events |",
    "| SU-11 | Cost per resolved conversation (T-V4) by path and question type: native Cortex agent against fabric with Cortex as worker | Fabric path no higher than native at each adoption gate (16.25) | Run-cost and resolution events; Snowflake query tags |")
rep("| SU-13 | Queries run under a persona role rather than a service identity | 100% (hard gate) | Snowflake query history |",
    "| SU-13 | Queries run under a persona role rather than a service identity | 100% (hard gate) | Snowflake query history |\n"
    "| SU-14 | First-pass yield by path and question type during a side-by-side run: answers released with no retry, regeneration, correction or reviewer change | Fabric path no lower than native at each adoption gate (16.25) | Gate events (fabric); agent run and feedback logs (native) |")

# ---------------------------------------------------------------- decision register
d46 = [l for l in s.split("\n") if l.startswith("| D46 |")][0]
rep(d46, d46.replace("| Architecture decision for IT; amends the 6.2 owner statement on Compass (16.1, 17.4) |",
                     "| Architecture decision for IT; amends the 6.2 owner statement on Compass (16.1, 17.4); target state only from 7.1, reached by D49 |"))
d48 = [l for l in s.split("\n") if l.startswith("| D48 |")][0]
rep(d48, d48 + "\n| D49 | Phased adoption of D46, proposed to IT: governed metrics move first; the native and fabric paths run "
    "side by side on the same questions and are measured on latency, first-pass yield, cost per resolved conversation and "
    "gold-set agreement; at each gate (F1 to F4) IT decides per question type whether it moves; a moved type can be "
    "moved back by configuration; exploratory analysis stays on Cortex Agents | Proposed | Owner statement of 6 Dec "
    "2026 (7.1); IT decides at each gate; section 16.25 |")
rep("Decisions D32 to D47 are recorded in the decision register (section 13.3).",
    "Decisions D32 to D47, and D49 from 7.1, are recorded in the decision register (section 13.3).")
rep("| IT and analytics teams read D46 as removing a platform they chose | Phased adoption with side-by-side evidence; Cortex Agents kept for exploration; IT holds the gate decision |",
    "| IT and analytics teams read D46 as removing a platform they chose | One question type at a time, starting with governed metrics; side-by-side evidence; Cortex Agents kept for everything not yet moved and for exploration; IT holds every gate decision (16.25, D49) |")

# ---------------------------------------------------------------- section 17 and Addendum G
rep("Cortex Agents remain for analysts' exploratory self-service. This section describes what the SKL supplies to Snowflake",
    "Cortex Agents remain for analysts' exploratory self-service. This is the target state; until IT moves a question "
    "type at a gate, Cortex Agents keep serving it (16.25). This section describes what the SKL supplies to Snowflake")
rep("The 6.2 Explorer described Cortex Agents as the place Compass runs. Under D46 each Cortex component takes the role below;",
    "The 6.2 Explorer described Cortex Agents as the place Compass runs. Under D46, as each question type moves at a gate "
    "(16.25), each Cortex component takes the role below;")

# ---------------------------------------------------------------- new section 16.25
NEW = f"""
### 16.25 Phased adoption with IT: replacing piece by piece

Added in version 7.1. The fabric replaces the Cortex Agents orchestrator for governed questions one question type at a time, never all at once. Each step starts with the smallest, most deterministic piece, runs both paths side by side on the same questions, and moves a question type only when the measurements support it. IT makes every move decision. The result for IT is evidence, not a reversal of a platform choice, and the decision stays with IT at every step.

{img("fig27.png", "Figure 27. Phased adoption. Each question type keeps its Cortex Agents path until IT moves it at a gate; exploratory analysis stays on Cortex Agents throughout. Dates are proposed.")}

#### Principles

1. **Replace piece by piece.** One question type at a time, starting with governed metrics, where the fabric's advantage is easiest to test: the answer is the result of compiled metric SQL against a semantic view, so both paths can be compared exactly.
2. **Everything else stays where it is.** While a question type is being tested, and for every type not yet moved, Cortex Agents keep serving users as they do today.
3. **Evidence before change.** Both paths answer the same questions under the same persona roles against the same semantic views, and are measured the same way. No question type moves on argument alone.
4. **IT decides.** At each gate IT decides, per question type, whether it moves, stays or is tested again. The architecture team supplies the fabric path and the measurements; the governance council records the decision.
5. **Reversible.** The serving path per question type is a configuration item (an SSOT parameter owned by IT), so moving or reverting a type is a configuration change, not a release. A moved type that degrades under SPC returns to Cortex Agents until the cause is fixed.
6. **Exploratory analysis stays on Cortex Agents.** Open-ended analysis (class C7) is where a planning model adds value. It is not a candidate at any gate. Its results stay a lower trust class, and an exploratory agent that needs a governed decision calls invoke-decision (Figure 25).

#### Step 1: governed metrics only

The fabric runs the compiled metric SQL against the semantic views, under the asking persona's SKL\\_P\\_ role, for questions that resolve to a published metric (analytics lane, classes C1 and C2 with a metric card). Cortex Agents keep serving everything else: content and policy questions, rules and eligibility, clarification, multi-turn sessions, decisions, Vee and exploratory analysis.

| Prerequisite | Owner | Done when |
|------------------------------|------------------------|----------------------------------------------|
| Semantic views for the MVP1 metrics compiled from an SKL release | Architecture, with IT data platform | Parity tests pass (17.5 stage 3); read-back clean |
| Persona roles on every fabric query | IT security, with architecture | SU-13 at 100% in test |
| Interactive warehouse for fabric queries | IT data platform | Multi-cluster warehouse sized; result cache in use |
| Cost attribution by path | IT data platform | Query tags separate native and fabric warehouse credits, Cortex token use and Search |
| Gold set labelled by question type and path | Domain SMEs | Every gold-set question carries its question type and expected answer |
| Serving switch per question type | IT, with architecture | SSOT parameter in place; default "native" for every type |

#### Step 2: run both side by side

During a side-by-side run, Compass sends each turn of the type under test to its serving path, which stays Cortex Agents by default, and a copy to the other path, which answers in shadow. Users see only the serving path's answer. The gold set runs through both paths at least weekly. The run lasts at least four weeks, or until each question type under test has enough cases that the 95% Wilson interval on agreement is narrower than the difference IT says matters.

| Measure | How it is measured on both paths | Measure ID |
|------------------------------|------------------------------------------------------------|--------------|
| Latency | 95th percentile end to end, and per worker call; against RT-14 (2 s search, 8 s assembled answer) | RT-14, SU-10 |
| First-pass yield | Share of answers released with no retry, regeneration, correction or reviewer change | SU-01, SU-14 |
| Cost per resolved conversation | Warehouse credits, Cortex and model tokens and Search cost, divided by conversations resolved without hand-off | SU-11 |
| Answer agreement on the gold set | Each path's accuracy against the expected answer; every disagreement between paths adjudicated by an SME | SU-12, RT-06 |
| Hard gates (both paths) | Entitlement violations; queries under a persona role; ungrounded releases | RT-10 = 0, SU-13 = 100%, SU-05 = 0 |

#### Step 3: decide at a gate

At each gate the measurements are presented per question type, with their intervals and n, and IT decides. The proposed criteria for moving a type are below; IT confirms or changes them before gate F1.

| Criterion | Proposed threshold to move a question type |
|------------------------------|------------------------------------------------------------|
| Answer agreement and accuracy | Fabric accuracy on the gold set no lower than native; every disagreement adjudicated; no error class on the fabric path that the native path does not have |
| Latency | Fabric 95th percentile within RT-14 and no more than 10% above native |
| First-pass yield | Fabric no lower than native (SU-14) |
| Cost per resolved conversation | Fabric no higher than native (SU-11) |
| Hard gates | Met on both paths throughout the run |

The outcomes at a gate are: **move** (the serving switch for that type changes to the fabric; the native path stays available as the fallback), **stay** (no change; the reason is recorded), or **test again** (a longer or changed run, for example after a fix). A move is reviewed again at the next gate.

#### Gates and candidate question types

| Gate | Proposed date | Question types tested | Stays on Cortex Agents |
|----------|------------------|------------------------------------------|------------------------------------------|
| F1 | 8 Mar 2027 (with delivery gate G1) | Governed metrics (C1, C2 in the analytics lane) | Everything else |
| F2 | 3 May 2027 (with G2) | Governed rules answers: eligibility and policy answered through decision-api with citations | Content, sessions, decisions, exploration |
| F3 | 24 May 2027 (with G3) | Multi-domain and session-bound governed questions (C3, C6) | Decisions, exploration |
| F4 | Set by IT at F3 | Decisions for consequence classes K0 to K2 (case holons) | K3 and K4 stay held for a person; exploration |
| None | Not a candidate | Exploratory analysis (C7) | Always on Cortex Agents and Cortex Analyst |

The side-by-side run for F1 is proposed from 1 February to 5 March 2027, after the HR 360 proof of capability (M4, 22 January 2027). Each later run starts after the gate before it. All dates are proposed; IT sets them.

#### Roles

| Role | Responsibility |
|------------------------------|------------------------------------------------------------|
| IT architecture lead | Decides at every gate; owns the serving switch and the criteria |
| IT data platform | Warehouses, roles, query tags and the Cortex Agents path |
| Semantic architecture | The fabric path, compiled views, the measurement pack for each gate |
| Domain SMEs | Gold-set answers; adjudication of every disagreement |
| Governance council | Records each gate decision in the decision register (D49) |
"""
anchor = "\n## 17. Downstream integration: the SKL as provider"
assert s.count(anchor) == 1
s = s.replace(anchor, NEW.rstrip() + "\n" + anchor)

open(W + "v71.md", "w", encoding="utf8").write(s)
print("v71.md", len(s))
