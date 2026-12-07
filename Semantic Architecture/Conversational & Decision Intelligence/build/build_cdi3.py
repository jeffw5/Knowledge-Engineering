"""Build C&DI Solution Architecture v3.0 (markdown) from v2.0 plus the v3 sections.

Usage (from the build folder):
  python3 build_cdi3.py ../CDI_Solution_Architecture_v2.0.md v3_sections.md v3_tail.md v3_addD.md ../CDI_Solution_Architecture_v3.0.md
Then: SG_CONF=sg_conf_cdi3.py python3 <patched sg_format.py> ../CDI_Solution_Architecture_v3.0.md out.docx
"""
import sys

src, secs, tail, addd, out = sys.argv[1:6]
md = open(src, encoding="utf8").read()
S = open(secs, encoding="utf8").read().strip()
T = open(tail, encoding="utf8").read().strip()
D = open(addd, encoding="utf8").read().strip()


def rep(old, new, count=1):
    global md
    assert md.count(old) == count, (old[:80], md.count(old))
    md = md.replace(old, new)


def row(prefix):
    """Return the whole table line that starts with prefix."""
    for line in md.split("\n"):
        if line.startswith(prefix):
            return line
    raise AssertionError(prefix)


rep("Dec 6, 2026 · \\@jeffrey", "Dec 7, 2026 · \\@jeffrey")
rep(row("| Edition |"), "| Edition | The SUDA holon edition, extended to every semantic service |")
rep(row("| Version |"), "| Version | 3.0 Draft, 7 December 2026 |")
rep(row("| Supersedes |"), "| Supersedes | Version 2.0 of 6 December 2026 (SUDA holon for conversation and decision only), which superseded version 1.0 built on the OODA loop |")
m = row("| Master |")
rep(m, m + "\n| Service designs | SKL Semantic Services: Design Frameworks and Agent Catalog (16 Nov 2026); Inbound Semantic Services Architecture v1.0; Processing and Outbound Semantic Services designs (3 Dec 2026). They govern what each service does; this document governs its phase, gate and verdict |")
r2 = row("| 2.0 | 6 Dec 2026 |")
rep(r2, r2 + "\n| 3.0 | 7 Dec 2026 | The SUDA holon extended to every semantic service: intake, curation and publish profiles; every agent and microservice of the inbound, processing and outbound tiers placed in a phase and a gate; six verdicts for evaluate-decision in every tier; consequence classes at design time; the catalog of 20 agents and 60 microservices; the SKL updates (core 0.2.0, taxonomies, shapes, SSOT items, stores, event topics); decisions D50 to D58 |")

CHG = """### 1.4 What changed from version 2.0

Version 2.0 put conversation and decision on the SUDA holon and left the semantic services as they were. Version 3.0 puts the services on the same holon, so that one contract, one verdict set and one trace run from the first byte of a customer's handbook to the answer a worksite employee reads.

| Version 2.0 | Version 3.0 | Why |
|------------------------------------|------------------------------------------|--------------------------------------------|
| SUDA holon for turns, sessions, decisions and streams | Five profiles on one contract: intake, curation, publish, conversation, decision (section 12) | A label, a mapping and a release need the same gates and trace as an answer |
| Inbound, processing and outbound described by the Frameworks catalog | Every one of 20 agents and 60 microservices placed in a phase, a profile and a gate (section 16) | Nothing in the services runs outside a gate |
| evaluate-decision with four verdicts at design time | Six verdicts in every tier; evaluate-decision is the breaker's gate endpoint (D51) | Re-runs and questions at design time had no verdict |
| "Machines propose, people decide" as a rule | Consequence classes at design time: every change of meaning is K3 or K4, so an agent's ceiling is FREEZE (12.5) | The rule is enforced at G-D |
| Route plans in an unspecified format | Approved route plans are SSOT items and the envelope's plan; orchestration agents are the Decide planners (D53) | One planner model for every tier |
| Tier hand-offs described per design | Every hand-off is a trigger rule from one holon's G-A4 to another's Sense (12.7) | One trigger mechanism, one trace across tiers |
| SKL unchanged | Core 0.2.0 additions, new taxonomies, shapes, SSOT items, trace graph and topic naming (section 17) | The holon, its gates and its agents become governed meaning |

## 2. Executive summary"""
rep("## 2. Executive summary", CHG)

EX = """### 2.4 Every semantic service on the same holon

The services that feed the SKL now run on the same holon as the conversations that read from it. An asset arriving from a customer is an intake holon; a candidate label, a mapping or a release is a curation holon; a release going to Visier or Snowflake is a publish holon. Each senses, understands, decides and acts, with the breaker at every gate and one of six verdicts at the end. An agent can propose any change of meaning but cannot release one: the change waits at FREEZE until the person its triage class names approves it. The SKL gains the vocabulary to describe all of this (holons, gates, verdicts, agents, service personas, trigger rules and tolerances), so the architecture is itself governed meaning, released and versioned like any other.

## 3. Conceptual architecture"""
rep("## 3. Conceptual architecture", EX)

r = row("| Adoption on evidence |")
rep(r, r + "\n| One pattern for every tier | Intake, curation and publish run the same contract as conversation and decision; tier gates are checks inside the SUDA gates (section 12) |")

rep("### 4.2 Hosting and invocation",
    "From version 3.0 the inbound, processing and outbound semantic services run on the same contract: sections 12 to 16 place each of their agents and microservices in a profile, a phase and a gate, and section 17 sets out the SKL changes this needs.\n\n### 4.2 Hosting and invocation")

rep("/home/claude/cdi/media/", "media/", md.count("/home/claude/cdi/media/"))

a = md.index("## 12. Decisions, open items and next steps")
b = md.index("## Addendum A. Envelope example")
md = md[:a] + S + "\n\n" + T + "\n\n" + md[b:].rstrip() + "\n\n" + D + "\n"
open(out, "w", encoding="utf8").write(md)
print("written", out, len(md.split()))
