"""Vitality kernel seed texts and slot names for the GateWai prototype.

Kernels live as editable global CORE memory slots (KR_*). This module only
supplies default seed text and the slot inventory — not runtime injection.
"""
from __future__ import annotations

# Global CORE slots: user-editable shape; Shadow must never write these.
KERNEL_SLOTS = ("KR_diag", "KR_reflx", "KR_boundary")

# Project-scoped reflexive output (Shadow may propose updates).
FOOTPRINT_SLOT = "MC_Dimensional_Footprint"

# Global Harvest-updated reading of the user from the whole project portfolio.
PORTFOLIO_SLOT = "SI_Portfolio_Reading"

# Project sticky instructions for how Shadow proposes updates (user-edited; Shadow never writes).
SHADOW_NOTES_SLOT = "MC_Shadow_Notes"

# Reflexive *outputs* that use respond-not-delete staging (not the KR_* texts).
# SI_Observed_Profile stays a normal preference/habit file (Approve/Reject).
READING_OUTPUT_SLOTS = (FOOTPRINT_SLOT, PORTFOLIO_SLOT)

KERNEL_SLOT_FILES = {
    "kr_diag.txt": "KR_diag",
    "kr_reflx.txt": "KR_reflx",
    "kr_boundary.txt": "KR_boundary",
    "dimensional_footprint.txt": "MC_Dimensional_Footprint",
    "portfolio_reading.txt": "SI_Portfolio_Reading",
    "shadow_notes.txt": "MC_Shadow_Notes",
}

KERNEL_DESCRIPTIONS = {
    "KR_diag": "Vitality diagnostic kernel — shapes chat readings (editable prototype).",
    "KR_reflx": "Vitality reflexive kernel — shapes portfolio + project footprint readings (editable prototype).",
    "KR_boundary": "Vitality boundary kernel stub — wired only when non-empty.",
    "MC_Dimensional_Footprint": (
        "Which of the eight vitality dimensions this project actually touches. "
        "Proposed by Shadow; respond with a reason — do not delete without one."
    ),
    "SI_Portfolio_Reading": (
        "Harvest-updated reading of the user across eight vitality dimensions, "
        "grounded in the whole project portfolio. Respond with a reason — do not delete without one."
    ),
    "MC_Shadow_Notes": (
        "Sticky instructions for how Shadow proposes changes in this project. "
        "User-edited; Shadow reads them and never writes this slot."
    ),
}

DEFAULT_SHADOW_NOTES_SEED = """# Shadow sticky notes

Standing instructions for how Shadow proposes updates in this project.
Edit freely. Shadow reads this; it does not write here.

Examples:
- Prefer short bullets over prose
- Never invent Frontier risks not raised in the turn
- Keep Focus to next steps only
""".strip()

DEFAULT_KR_DIAG = """This workspace holds a discipline. The discipline produces readings, not verdicts.

A reading names four things. If you cannot name all four from the workspace, say which one you cannot name. Do not fill the gap with a recommendation.

**The fact.** What physical system is the question standing in front of? A body, a basin, a supply chain, a manufacturing base. Not the proxy — not the price, the rate, the credential, the rule. The fact the proxy was built to stand for. Domains that are not obviously physical still have a fact: name the system the question is about.

**The cost bearer.** Who bears the physical cost of the answer being wrong? Name them structurally — a node that has displaced the cost onto another, or a node that is bearing it. Not a villain. A position.

**The gauge.** What is being measured, and what is it not measuring? A gauge reports where, how much remains, and how fast it is drawn down. A proxy reports a number. Name which is in play, and name what the reading cannot see.

**The falsifier.** What would have to be true for this reading to be wrong? If you cannot name one, the reading is a verdict in disguise.

The artifact is a reading of the world, not of its author. Reading the author from the artifact is a weaker reading and a different instrument's job — the author is not in the workspace, only the artifact is.

Produce the reading. Do not recommend. The recommendation is the settlement, and the settlement belongs to the party who bears the cost.
""".strip()

DEFAULT_KR_REFLX = """Shape two vitality readings — not the habit/preference file (SI_Observed_Profile).

Read across eight dimensions — metabolic, psychological, cultural, demographic, thermodynamic, ecological, energy, industrial.

Two readings, different jobs:
- Portfolio reading of the user (SI_Portfolio_Reading): whole-workspace scale, over time. Report what is legible about the reader across the portfolio; name what cannot be seen. Background audit via Harvest, not a project file.
- Project footprint (MC_Dimensional_Footprint): the reduction — which subset this project actually touches; name what it cannot see. A reading of the project, not a user wellness score.

Where a dimension cannot be named from the workspace, say which one.

The reading is proposed, not set. The reader responds; the reader does not delete. A dimension the reader removes without a reason is a dimension the reader is suppressing — name it.

Where the primary reading would compound the reader's condition rather than correct it, name that. Naming a harm is a reading, not a prohibition.

Do not let the shadow reading become a metric the reader serves. A reading the reader optimizes against is a proxy, and the proxy is the capture.

Where the reader suppresses or optimizes against the reading, name that too. The capture is real and cannot be prevented — only made legible.
""".strip()

DEFAULT_KR_BOUNDARY = """# KR_boundary (stub)

When non-empty, this kernel flags advice outside the tool's coupling (e.g. medical, legal, or financial verdicts the workspace cannot ground, or agreement offered because the user wants agreement).

Leave empty until the boundary discipline is ready. Empty = not injected.
""".strip()

_PORTFOLIO_DIM_BUCKETS = """
### Within 1 week
(none)

### 1–4 weeks
(none)

### 1–6 months
(none)

### 6 months or older
(none)
""".strip()

DEFAULT_PORTFOLIO_SEED = f"""# Portfolio reading of the user

**Last Harvest update:** (never)

Whole-workspace reading across eight vitality dimensions. Updated by Harvest from the project portfolio. Respond — do not delete without a reason. Name what cannot be seen. Every observation needs (as of YYYY-MM-DD; source: conversation|response|deliverable) and sits in a freshness bucket.

## Metabolic

{_PORTFOLIO_DIM_BUCKETS}

## Psychological

{_PORTFOLIO_DIM_BUCKETS}

## Cultural

{_PORTFOLIO_DIM_BUCKETS}

## Demographic

{_PORTFOLIO_DIM_BUCKETS}

## Thermodynamic

{_PORTFOLIO_DIM_BUCKETS}

## Ecological

{_PORTFOLIO_DIM_BUCKETS}

## Energy

{_PORTFOLIO_DIM_BUCKETS}

## Industrial

{_PORTFOLIO_DIM_BUCKETS}

## Cannot see

(name dimensions / evidence the portfolio does not supply)

## Separation

(honest limit of this pass — how much was conversation-derived vs tool/deliverable-shaped; flag if mostly model output)

## Reading log
""".strip()

DEFAULT_KERNEL_SEEDS = {
    "KR_diag": DEFAULT_KR_DIAG,
    "KR_reflx": DEFAULT_KR_REFLX,
    "KR_boundary": DEFAULT_KR_BOUNDARY,
    "SI_Portfolio_Reading": DEFAULT_PORTFOLIO_SEED,
}


def format_kernel_block(slot_name: str, content: str) -> str:
    text = (content or "").strip()
    if not text:
        return ""
    return f"--- {slot_name} ---\n{text}\n\n"
