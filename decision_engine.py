"""
Decision Engine v0.2 — Interactive
====================================
A rule-based, multi-criteria decision support tool.
Works for any decision: career, health, finance, personal, or anything else.

User provides everything at runtime:
    - Objective (what you are deciding)
    - Energy level (adapts output advisory)
    - Feasibility threshold (non-negotiable filter)
    - Options (as many as needed)
    - Scores for each option across 5 universal criteria

Scoring criteria (universal — apply to any situation):
    Impact       how much does this move you toward your goal?    (weight: 0.30)
    Feasibility  how realistically can you execute this?           (weight: 0.25, also pre-filter)
    Benefit      practical / financial / personal gain             (weight: 0.20)
    Time         5 = light commitment, 1 = very heavy             (weight: 0.15)
    Risk         subtracted — 1 = safe, 5 = high risk             (weight: 0.10)

Architecture:
    User Input → Completeness Check → Feasibility Filter
    → Scoring Engine → Uncertainty Guard → Energy Advisory → Ranked Output

Author: Mim Thanosawan
Version: 0.2
"""

# ──────────────────────────────────────────────────────
# CONSTANTS
# ──────────────────────────────────────────────────────

VERSION = "0.2"

WEIGHTS = {
    "impact":      0.30,
    "feasibility": 0.25,
    "benefit":     0.20,
    "time":        0.15,   # higher = less time cost = better
    "risk":        0.10,   # subtracted: higher score = more risk = worse
}

CRITERIA = list(WEIGHTS.keys())

CRITERIA_PROMPTS = {
    "impact": (
        "Impact",
        "How much does this move you toward your goal?",
        "1 = very low  |  3 = moderate  |  5 = very high"
    ),
    "feasibility": (
        "Feasibility",
        "How realistically can you execute this given your situation?",
        "1 = unrealistic  |  3 = doable  |  5 = very achievable"
    ),
    "benefit": (
        "Benefit",
        "How much practical, financial, or personal benefit does this give?",
        "1 = minimal  |  3 = moderate  |  5 = high"
    ),
    "time": (
        "Time efficiency",
        "How light is the time commitment? (higher = less time needed)",
        "1 = very time-heavy  |  3 = moderate  |  5 = quick / minimal"
    ),
    "risk": (
        "Risk",
        "How risky is this option? (this score is subtracted — lower is better)",
        "1 = very safe  |  3 = moderate risk  |  5 = high risk"
    ),
}

SEPARATOR  = "─" * 52
SEPARATOR_THIN = "·" * 52


# ──────────────────────────────────────────────────────
# INPUT HELPERS
# ──────────────────────────────────────────────────────

def get_string(prompt: str, allow_empty: bool = False) -> str:
    """Prompt until user provides a non-empty string."""
    while True:
        value = input(prompt).strip()
        if value or allow_empty:
            return value
        print("  ✗ This field cannot be empty. Please try again.")


def get_int(prompt: str, min_val: int, max_val: int) -> int:
    """Prompt until user provides an integer within [min_val, max_val]."""
    while True:
        raw = input(prompt).strip()
        if not raw.isdigit():
            print(f"  ✗ Please enter a whole number between {min_val} and {max_val}.")
            continue
        value = int(raw)
        if min_val <= value <= max_val:
            return value
        print(f"  ✗ Must be between {min_val} and {max_val}.")


def get_yes_no(prompt: str) -> bool:
    """Prompt until user answers y or n."""
    while True:
        raw = input(prompt).strip().lower()
        if raw in ("y", "yes"):
            return True
        if raw in ("n", "no"):
            return False
        print("  ✗ Please enter y or n.")


# ──────────────────────────────────────────────────────
# SECTION 1: USER INPUT — BUILD DECISION CASE
# ──────────────────────────────────────────────────────

def collect_decision() -> dict:
    """
    Interactively collect all decision data from the user.
    Returns a decision_case dict ready for the engine.
    """

    print(f"\n{SEPARATOR}")
    print(f"  DECISION ENGINE v{VERSION}")
    print(f"  Multi-criteria decision support — any situation")
    print(SEPARATOR)

    # — Objective —
    print("\n[ STEP 1 of 4 ]  What are you deciding?\n")
    objective = get_string("  Describe your objective or question:\n  > ")

    # — Energy level —
    print("\n[ STEP 2 of 4 ]  Your current state\n")
    print("  Energy level tells the engine how to adapt its advice.")
    energy = get_int("  Your energy right now (1 = very low, 5 = high): ", 1, 5)

    # — Feasibility threshold —
    print("\n[ STEP 3 of 4 ]  Feasibility filter\n")
    print("  The feasibility filter is a non-negotiable gate.")
    print("  Any option scoring below this threshold is rejected before scoring.")
    print("  Recommended: 3 (moderate minimum). Lower = more permissive.")
    threshold = get_int("  Minimum feasibility score (1–5, default 3): ", 1, 5)

    # — Options —
    print("\n[ STEP 4 of 4 ]  Your options\n")
    num_options = get_int("  How many options do you want to evaluate? (2–10): ", 2, 10)

    options      = []
    option_data  = {}   # { option_name: { criterion: score, "note": str } }

    for i in range(1, num_options + 1):

        print(f"\n{SEPARATOR_THIN}")
        print(f"  OPTION {i} of {num_options}")
        print(SEPARATOR_THIN)

        name = get_string(f"  Name this option:\n  > ")

        # Prevent duplicates
        if name in option_data:
            name = f"{name} ({i})"
            print(f"  (Renamed to '{name}' to avoid duplicate.)")

        options.append(name)
        option_data[name] = {}

        print(f"\n  Now rate '{name}' on each criterion (1–5).\n")

        for criterion in CRITERIA:
            label, description, scale = CRITERIA_PROMPTS[criterion]
            print(f"  ┌ {label}")
            print(f"  │ {description}")
            print(f"  │ {scale}")
            score = get_int(f"  └ Score (1–5): ", 1, 5)
            option_data[name][criterion] = score
            print()

        # Optional note
        has_note = get_yes_no(f"  Add a brief note or reason for '{name}'? (y/n): ")
        if has_note:
            note = get_string("  Note: ", allow_empty=True)
            option_data[name]["note"] = note
        else:
            option_data[name]["note"] = ""

    return {
        "objective":   objective,
        "energy":      energy,
        "threshold":   threshold,
        "options":     options,
        "option_data": option_data,
    }


# ──────────────────────────────────────────────────────
# SECTION 2: GUARDRAILS
# ──────────────────────────────────────────────────────

def completeness_check(case: dict) -> tuple[bool, list]:
    """
    Verify all required keys exist and no option is missing criterion scores.
    Returns (is_valid, list_of_issues).
    """
    required_top = ["objective", "energy", "threshold", "options", "option_data"]
    issues = [k for k in required_top if k not in case]

    if issues:
        return False, issues

    if not case["options"]:
        return False, ["No options provided."]

    for option in case["options"]:
        if option not in case["option_data"]:
            issues.append(f"Missing scores for option: '{option}'")
        else:
            for criterion in CRITERIA:
                if criterion not in case["option_data"][option]:
                    issues.append(f"Missing '{criterion}' score for '{option}'")

    return (len(issues) == 0), issues


def energy_advisory(energy: int) -> str:
    """
    Return context-sensitive advice based on current energy level.
    Adapts the engine's output to be ADHD / fatigue aware.
    """
    if energy <= 2:
        return "LOW ENERGY  →  Prefer low-effort, low-friction options today."
    if energy == 3:
        return "MEDIUM ENERGY  →  Moderate complexity tasks are appropriate."
    return "HIGH ENERGY  →  Good time to take on complex or demanding work."


def uncertainty_flag(ranked: list) -> str | None:
    """
    Return a warning string if the top two scores are too close to call.
    Returns None if the decision is clear.
    """
    if len(ranked) < 2:
        return None
    gap = abs(ranked[0][1] - ranked[1][1])
    if gap < 0.25:
        return (
            f"Top two options are very close "
            f"({ranked[0][1]:.2f} vs {ranked[1][1]:.2f}). "
            f"Consider gathering more information before committing."
        )
    return None


# ──────────────────────────────────────────────────────
# SECTION 3: CONSTRAINT FILTER
# ──────────────────────────────────────────────────────

def apply_feasibility_filter(case: dict) -> tuple[list, list]:
    """
    Non-negotiable gate: reject options whose feasibility score
    falls below the user-set threshold.

    Returns (valid_options, rejected_options).
    """
    threshold = case["threshold"]
    valid     = []
    rejected  = []

    for option in case["options"]:
        score = case["option_data"][option]["feasibility"]
        if score >= threshold:
            valid.append(option)
        else:
            rejected.append((option, score))

    return valid, rejected


# ──────────────────────────────────────────────────────
# SECTION 4: SCORING ENGINE
# ──────────────────────────────────────────────────────

def score_option(scores: dict) -> float:
    """
    Compute weighted total score for one option.

    Formula:
        score = (impact      × 0.30)
              + (feasibility × 0.25)
              + (benefit     × 0.20)
              + (time        × 0.15)   ← higher = less time burden = good
              - (risk        × 0.10)   ← subtracted: more risk = worse
    """
    w = WEIGHTS
    total = (
          scores["impact"]      * w["impact"]
        + scores["feasibility"] * w["feasibility"]
        + scores["benefit"]     * w["benefit"]
        + scores["time"]        * w["time"]
        - scores["risk"]        * w["risk"]
    )
    return round(total, 2)


def rank_options(valid_options: list, option_data: dict) -> list:
    """
    Score all valid options, sort highest to lowest.
    Returns list of (option_name, score) tuples.
    """
    results = {
        option: score_option(option_data[option])
        for option in valid_options
    }
    return sorted(results.items(), key=lambda x: x[1], reverse=True)


# ──────────────────────────────────────────────────────
# SECTION 5: OUTPUT
# ──────────────────────────────────────────────────────

def print_score_breakdown(option: str, scores: dict) -> None:
    """Print a compact per-criterion breakdown for an option."""
    breakdown = (
        f"impact {scores['impact']}  "
        f"feasibility {scores['feasibility']}  "
        f"benefit {scores['benefit']}  "
        f"time {scores['time']}  "
        f"risk {scores['risk']}"
    )
    print(f"         Criteria: {breakdown}")


def print_output(case: dict, valid_options: list, rejected: list, ranked: list) -> None:
    """
    Display full decision output:
        - context summary
        - energy advisory
        - rejected options (with reason)
        - ranked results with scores, breakdowns, and notes
        - uncertainty warning if applicable
        - final recommendation
    """
    print(f"\n{SEPARATOR}")
    print(f"  DECISION ENGINE v{VERSION}  —  RESULTS")
    print(SEPARATOR)
    print(f"  Objective : {case['objective']}")
    print(f"  Energy    : {case['energy']}/5  |  Feasibility threshold: ≥{case['threshold']}")
    print(f"\n  {energy_advisory(case['energy'])}")

    # Rejected options
    if rejected:
        print(f"\n  FILTERED OUT (feasibility below threshold {case['threshold']}):")
        for option, score in rejected:
            print(f"    ✗  {option}  (feasibility score: {score})")

    # Ranked results
    print(f"\n  RANKED OPTIONS:")
    print(f"  {'─'*48}")

    for rank, (option, total_score) in enumerate(ranked, start=1):
        scores = case["option_data"][option]
        note   = scores.get("note", "")
        medal  = {1: "🥇", 2: "🥈", 3: "🥉"}.get(rank, f"#{rank}")

        print(f"\n  {medal}  {option}  —  Score: {total_score}")
        print_score_breakdown(option, scores)
        if note:
            print(f"         Note: {note}")

    # Uncertainty warning
    warning = uncertainty_flag(ranked)
    if warning:
        print(f"\n  ⚠  {warning}")

    # Final recommendation
    print(f"\n  {SEPARATOR}")
    print(f"  ✔  RECOMMENDED:  {ranked[0][0]}")
    if len(ranked) > 1:
        print(f"     Runner-up  :  {ranked[1][0]}")
    print(f"  {SEPARATOR}\n")


# ──────────────────────────────────────────────────────
# SECTION 6: MAIN ENGINE
# ──────────────────────────────────────────────────────

def run_engine(case: dict) -> None:
    """
    Orchestrates the full pipeline:
        completeness check → feasibility filter → scoring → output
    """

    # Guardrail: completeness
    is_valid, issues = completeness_check(case)
    if not is_valid:
        print("\n[ERROR] Decision case has missing data:")
        for issue in issues:
            print(f"  - {issue}")
        return

    print(f"\n{SEPARATOR_THIN}")
    print("  Running engine...")
    print(SEPARATOR_THIN)

    # Guardrail: feasibility filter
    valid_options, rejected = apply_feasibility_filter(case)

    for option, score in rejected:
        print(f"  [FILTER] '{option}' rejected — feasibility {score} < threshold {case['threshold']}")

    if not valid_options:
        print("\n[RESULT] No options passed the feasibility filter.")
        print(f"  All options scored below the threshold of {case['threshold']}.")
        print("  Suggestion: lower the threshold, or reconsider your options.")
        return

    # Score and rank
    ranked = rank_options(valid_options, case["option_data"])

    # Output
    print_output(case, valid_options, rejected, ranked)


# ──────────────────────────────────────────────────────
# ENTRY POINT
# ──────────────────────────────────────────────────────

def main():
    print("\nWelcome to Decision Engine — a structured tool for any decision.")
    print("Rate your options on 5 universal criteria. The engine does the rest.")

    while True:
        case = collect_decision()
        run_engine(case)

        again = get_yes_no("Run another decision? (y/n): ")
        if not again:
            print("\nGood luck with your decision. Exiting.\n")
            break


if __name__ == "__main__":
    main()