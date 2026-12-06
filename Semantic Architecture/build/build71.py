"""Build Semantic Architecture v7.1 (markdown) from the assembled v7.0 master and Addendum G."""
import re
import shutil
from PIL import Image

W = "/home/claude/hsga/work/"
FIGS = "/home/claude/hsga/figs/"
WB = "https://claude.ai/artifact/RxDFsfMMn32wG3J5spC3bu"
WT = "https://claude.ai/artifact/Q8ecGLiZZrvwHR3Q6bge63"
EX = "https://claude.ai/artifact/CyyiC8nVMg3oKxdLGduZwK"

s = open(W + "v70.md", encoding="utf8").read()


def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit(f"expected {count} of {old[:80]!r}, found {n}")
    s = s.replace(old, new)


def img(name, caption):
    shutil.copy(FIGS + name, W + "media/" + name)
    w, h = Image.open(FIGS + name).size
    return f'![](media/{name}){{width="5.833333333333333in" height="{5.833333333333333 * h / w:.4f}in"}}\n\n*{caption}*'


# ---- title and document control
rep("# Holonic Semantic Governance Architecture (HSGA): Version 7.0",
    "# Semantic Architecture: Version 7.1")
rep("This is version 7.0, issued 2026-12-06, of the HSGA architecture.",
    "This is version 7.1, issued 2026-12-06, of the Semantic Architecture, titled the Holonic Semantic Governance "
    "Architecture (HSGA) up to version 7.0.")
rep("adds triggers from change events and the review, sign-off and recursive learning loops with the circuit breaker.",
    "adds triggers from change events and the review, sign-off and recursive learning loops with the circuit breaker. "
    "Version 7.1 renames the document Semantic Architecture, makes it the master from which the companion pages are "
    "built, and moves the engineering views of the Semantic Architecture Explorer into Addendum G so the Explorer can be built from it too.")
rep("| Document | Holonic Semantic Governance Architecture (HSGA) |",
    "| Document | Semantic Architecture (titled Holonic Semantic Governance Architecture, HSGA, up to version 7.0). "
    "The body keeps HSGA as the name of the architecture where section, decision and risk references depend on it. |")
rep("| Current version | 7.0, issued 2026-12-06. A major change on 6.2:",
    "| Current version | 7.1, issued 2026-12-06. A minor change on 7.0: the document is renamed and becomes the master "
    "for the companion pages; Addendum G adds the system views from the Explorer; four statements left over "
    "from 6.2 are corrected (section 2). Version 7.0 was a major change on 6.2:")
rep("| Supersedes | v6.2 (2026-12-04), which superseded",
    "| Supersedes | v7.0 (2026-12-06), which superseded v6.2 (2026-12-04), which superseded")
companion = [l for l in s.split("\n") if l.startswith("| Companion |")][0]
rep(companion,
    f"| Companion | This document is the master. The [Semantic Architecture Walkthrough]({WT}) (file: Semantic "
    f"Architecture Walkthrough.html), a guided overview for business and technical readers, and the [Semantic "
    f"Architecture Explorer]({EX}) (file: Semantic Architecture Explorer.html), the interactive engineering "
    f"reference, are built from this document: each is stamped with its version and cites its sections. This "
    f"document, its PDF edition and the Explorer are in the Reference group of the [KE Workbench]({WB}). |")

# ---- version history
rep("Version 7.0 is the newest row; add each later version above it.",
    "Version 7.1 is the newest row; add each later version above it.")
hist_hdr = "| 7.0 | 2026-12-06 | Major (proposed; council to confirm, D32) |"
row71 = ("| 7.1 | 2026-12-06 | Minor | Renames the document Semantic Architecture (titled HSGA up to 7.0). Makes this "
         "document the master: companion pages are built from it, carry its version and cite its sections, and any "
         "change reaches this document first (section 14.3, D48). Publishes this document, its PDF edition and the "
         "Semantic Architecture Explorer in the Reference group of the KE Workbench; the Walkthrough and the "
         "Explorer are rebuilt from 7.1. Adds Addendum G, system views ported from the Explorer and "
         "redrawn for 7.x: three data flows, four sequence diagrams, the interface map and catalog, Cortex as the "
         "execution layer, dbt and its semantic layer, and a map from each Explorer page to its section in this document (Figures 19 "
         "to 26). Corrects four statements left over from 6.2: the opening of section 17 on Compass, the Cortex row "
         "in 17.2, evaluation through the fabric at release stage 6 in 17.5, and the role-header mitigation in "
         "17.9. No invariant, asset type, naming rule or service contract changes. | Semantic Architecture "
         "Explorer and Walkthrough (v6.2 pages, 5 Dec 2026); owner statements of 6 Dec 2026 |\n")
rep(hist_hdr, row71 + hist_hdr)
rep("### Changes in 7.0 that alter earlier statements",
    "### Changes in 7.1 that alter earlier statements\n\n"
    "-   **Name.** The document is the Semantic Architecture. Earlier versions, decisions and cited titles keep the "
    "name HSGA, and so does the body where a reference depends on it.\n"
    "-   **Companion pages.** 6.0 to 7.0 list two companion pages that mirror this document. From 7.1 the "
    "Walkthrough (guided overview) and the Explorer (engineering reference) are built from this document, and the "
    "Explorer's engineering views are also in Addendum G. A companion page states nothing this document does not.\n"
    "-   **Section 17 residue.** The 7.0 amendments to section 17 (16.13) are now applied in its text: section 17 "
    "no longer opens with Compass as the agentic fabric built on Cortex, the 17.2 Cortex row reads as exploratory "
    "self-service, release stage 6 evaluates through the fabric, and the fabric sets the persona's role on every "
    "query.\n\n"
    "### Changes in 7.0 that alter earlier statements")

# ---- 14.3 keep in step
rep("-   The Semantic Architecture Walkthrough (formerly HSGA Architecture Walkthrough) and the Semantic Architecture "
    "Explorer (formerly HSGA Explorer), which mirror sections 4 to 13 and, from version 6.0, section 16.",
    "-   **Master first.** This document is the master. The Semantic Architecture Walkthrough and the Semantic "
    "Architecture page of the KE Workbench are built from it: every fact, decision number, verdict and figure on "
    "them comes from here, each page shows the version and date it was built from, and each section cites the "
    "section it comes from. A change reaches this document first and the pages are rebuilt, not edited by hand. "
    "Content a page needs that this document lacks is added here first. The Walkthrough is the guided overview "
    "and the Explorer the interactive engineering reference; neither repeats the other's job.")
rep("The companion pages (architecture and roadmap) are to be brought in step with 7.0, including the spelling Visier.",
    "The companion page (the Walkthrough) is built from 7.1, including the spelling Visier (section 14.3).")

# ---- section 17 residue
rep("**Compass runs on Snowflake.** Compass is the agentic fabric built with Snowflake Cortex. Cortex Agents execute "
    "its questions (text to SQL on semantic views, Cortex Search, tool calls) and it reaches governed meaning only "
    "through the MCP layer. This section describes what the SKL supplies to that platform and how it keeps the "
    "result governed.",
    "**Compass, the fabric and Snowflake.** Compass is the experience. Its governed questions run as holons on the "
    "semantic architecture fabric, and Snowflake executes them close to the data: compiled metric SQL on semantic "
    "views, Cortex Search for retrieval, Cortex Analyst for exploratory questions only (16.13, D46). Cortex Agents "
    "remain for analysts' exploratory self-service. This section describes what the SKL supplies to Snowflake and "
    "the other consumers and how it keeps the result governed. (Corrected in 7.1; 6.2 stated that Compass is the "
    "agentic fabric built with Snowflake Cortex.)")
rep("| Cortex Agents (Compass)    | Agent specifications, generated instructions and profile, run-time tools that call the facade                    | CI/CD and pull   |",
    "| Cortex Agents (exploratory self-service) | Agent specifications, generated instructions and profile, run-time tools that call the facade, including invoke-decision | CI/CD and pull   |")
rep("| Evaluate                 | Golden questions run through the Cortex agent; MTBH thresholds gate promotion;",
    "| Evaluate                 | The gold and red-team sets run through submit-turn on the fabric against non-production workers; MTBH, the escape rate and probe potency gate promotion (16.15);")
rep("| Compass sets `X-Snowflake-Role` on every call; test multi-persona users in the evaluation set |",
    "| The fabric sets the persona's role on every query, and exploratory agents set `X-Snowflake-Role`; test multi-persona users in the evaluation set |")

# ---- decision register
d47 = [l for l in s.split("\n") if l.startswith("| D47 |")][0]
rep(d47, d47 + "\n| D48 | This document is the master; the Walkthrough (guided overview) and the Explorer (engineering "
    "reference) are built from it; this document, its PDF edition and the Explorer sit in the KE Workbench "
    "Reference group; the document is renamed Semantic Architecture from 7.1 | Proposed | Owner statement of 6 Dec 2026 (7.1); council to confirm; section 14.3, Addendum G |")

# ---- sources
rep("Version 7.0 draws on these thirteen documents:",
    "Version 7.1 adds no source documents; Addendum G ports the system views of the Semantic Architecture "
    "Explorer. Version 7.0 draws on these thirteen documents:")

# ---- Addendum G
g = open(W + "g.md", encoding="utf8").read()
g = re.sub(r"^FIGURE:([^:]+):(.+)$", lambda m: img(m.group(1), m.group(2)), g, flags=re.M)
s = s.rstrip() + "\n\n" + g.strip() + "\n"

leftover = [m for m in ("Version 7.0 is the newest", "HSGA): Version 7.0") if m in s]
assert not leftover, leftover
open(W + "v71_base.md", "w", encoding="utf8").write(s)
print("v71_base.md", len(s))
