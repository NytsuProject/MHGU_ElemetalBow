from __future__ import annotations

import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ROLES = ["shot", "load_up", "trueshot", "weakness_exploit",
         "core_offense", "critical_damage", "coating_access"]


def role_match(elemental: dict, physical: dict) -> dict:
    rows = []
    exact = 0
    mismatch = 0
    progress_gap = 0.0
    for role in ROLES:
        e = elemental["targetSkillEvaluation"][role]
        r = physical["targetSkillEvaluation"][role]
        e_reached, r_reached = bool(e["targetReached"]), bool(r["targetReached"])
        # Equality is strict: both requested tiers must be active at exactly the
        # target tier; a lower tier or over-tier is disclosed as non-equivalent.
        e_exact = e_reached and e["actualThreshold"] == e["targetPoints"]
        r_exact = r_reached and r["actualThreshold"] == r["targetPoints"]
        equivalent = bool(e_exact and r_exact)
        exact += int(equivalent)
        mismatch += int(e_exact != r_exact)
        progress_gap += abs(float(e["progress"]) - float(r["progress"]))
        rows.append({
            "role": role,
            "elemental": {"targetSkillName": e["targetSkillName"],
                          "targetPoints": e["targetPoints"],
                          "actualSkillName": e["actualSkillName"],
                          "actualThreshold": e["actualThreshold"],
                          "status": e["status"], "targetReached": e_reached},
            "physical": {"targetSkillName": r["targetSkillName"],
                         "targetPoints": r["targetPoints"],
                         "actualSkillName": r["actualSkillName"],
                         "actualThreshold": r["actualThreshold"],
                         "status": r["status"], "targetReached": r_reached},
            "equivalentAtRequestedLevel": equivalent,
        })
    return {"rows": rows, "equivalentRoles": exact, "roleCount": len(ROLES),
            "statusMismatchCount": mismatch, "progressGap": round(progress_gap, 6),
            "equivalent": exact == len(ROLES)}


def _build_bonus(build: dict) -> float:
    effects = build["effects"]
    return (float(effects.get("rawFlat", 0)) + float(effects.get("affinity", 0)) / 10
            + 5 * int(bool(effects.get("weaknessExploit")))
            + 3 * int(bool(effects.get("criticalBoost")))
            + 3 * int(bool(effects.get("criticalElement")))
            + 2 * int(bool(effects.get("trueShotUp")))
            + 2 * int(bool(effects.get("loadUp"))))


def _mode_a_rank(elemental: dict, physical: dict, match: dict,
                 shared_budget: int, used_cost: int) -> tuple:
    em, pm = elemental, physical
    return (match["equivalentRoles"], -match["statusMismatchCount"],
            em["fulfilled"] + pm["fulfilled"],
            round(em["coverage"] + pm["coverage"], 6),
            -(em["pointsMissing"] + pm["pointsMissing"]),
            -match["progressGap"], _build_bonus(em) + _build_bonus(pm),
            shared_budget, -used_cost)


def _mode_b_rank(elemental: dict, physical: dict,
                 shared_budget: int, used_cost: int) -> tuple:
    return (elemental["fulfilled"] + physical["fulfilled"],
            min(elemental["fulfilled"], physical["fulfilled"]),
            round(elemental["coverage"] + physical["coverage"], 6),
            -(elemental["pointsMissing"] + physical["pointsMissing"]),
            _build_bonus(elemental) + _build_bonus(physical),
            shared_budget, -used_cost)


def select_pair(elemental_profile: dict, physical_profile: dict,
                mode: str) -> dict:
    best = None
    e_frontier = elemental_profile["candidatesByUsedSlots"]
    p_frontier = physical_profile["candidatesByUsedSlots"]
    common_costs = sorted(set(e_frontier) & set(p_frontier), key=int)
    for cost_text in common_costs:
        cost = int(cost_text)
        for elemental in e_frontier[cost_text]:
            for physical in p_frontier[cost_text]:
                shared_budget = min(int(elemental["availableSlots"]),
                                    int(physical["availableSlots"]))
                if cost > shared_budget:
                    continue
                comparison = role_match(elemental, physical)
                rank = (_mode_a_rank(elemental, physical, comparison, shared_budget, cost)
                        if mode == "A" else
                        _mode_b_rank(elemental, physical, shared_budget, cost))
                if best is None or rank > best[0]:
                    best = (rank, elemental, physical, comparison, shared_budget, cost)
    if best is None:
        raise RuntimeError(f"No equal-used-slot legal candidate pair for {elemental_profile['label']}")
    _, elemental, physical, comparison, shared_budget, cost = best
    equivalent = comparison["equivalent"]
    status = "equivalent" if equivalent else "not_equivalent"
    return {
        "profile": elemental_profile["label"],
        "shotType": elemental_profile["shotType"],
        "element": elemental_profile["element"],
        "comparisonMode": "A_objectives_equivalent" if mode == "A" else "B_best_found_legal",
        "selectionMethod": "highest-ranked pair within retained bounded frontiers",
        "equivalenceStatus": status,
        "equivalenceRule": "all seven role objectives must reach exactly their requested activation tier on both builds",
        "targetComparison": comparison["rows"],
        "equivalentRoleCount": comparison["equivalentRoles"],
        "roleCount": comparison["roleCount"],
        "missingEquivalentRoles": [row["role"] for row in comparison["rows"]
                                   if not row["equivalentAtRequestedLevel"]],
        "sharedSlotBudget": shared_budget,
        "sharedBudgetDefinition": "min(total available equipment slot units in the selected elemental and physical builds)",
        "elementalAvailableSlots": elemental["availableSlots"],
        "physicalAvailableSlots": physical["availableSlots"],
        "availableCapacityDifferenceElementalMinusPhysical": elemental["availableSlots"] - physical["availableSlots"],
        "jewelSlotsUsedElemental": elemental["usedSlots"],
        "jewelSlotsUsedPhysical": physical["usedSlots"],
        "usedSlotDifferenceElementalMinusPhysical": elemental["usedSlots"] - physical["usedSlots"],
        "unusedBudgetElemental": shared_budget - elemental["usedSlots"],
        "unusedBudgetPhysical": shared_budget - physical["usedSlots"],
        "sameUsedSlotBudget": elemental["usedSlots"] == physical["usedSlots"],
        "elemental": elemental,
        "physical": physical,
    }


def build_pairs(real_data: dict) -> dict:
    profiles = {row["label"]: row for row in real_data["profiles"]}
    elemental = [row for row in real_data["profiles"] if row["kind"] == "elemental"]
    pairs = []
    for profile in elemental:
        physical = profiles[f"Raw/{profile['shotType']}"]
        pairs.append({
            "profile": profile["label"], "shotType": profile["shotType"],
            "element": profile["element"],
            "modeA": select_pair(profile, physical, "A"),
            "modeB": select_pair(profile, physical, "B"),
        })
    heavy = profiles["Raw/Heavy"]["bestFoundLegalCandidate"]
    return {
        "status": "tier_aware_equal_used_slot_pair_frontier_v2",
        "inputOptimizer": real_data["optimizer"],
        "modeA": {
            "name": "Objetivos equivalentes",
            "rule": "paired skill roles must activate the exact requested threshold on both sides; all seven roles are required for equivalent status",
            "pairCount": len(pairs),
            "pairs": [{"profile": p["profile"], **p["modeA"]} for p in pairs],
        },
        "modeB": {
            "name": "Mejor build legal encontrada",
            "rule": "each side is ranked by its own seven target tiers under the same used jewel-slot count; skill identity is not claimed equivalent",
            "pairCount": len(pairs),
            "pairs": [{"profile": p["profile"], **p["modeB"]} for p in pairs],
        },
        "rawHeavy": {
            "label": "Raw/Heavy", "status": "standalone_no_elemental_pair",
            "candidate": heavy,
        },
        "limits": {
            "sharedBudget": "computed from the selected pair's actual available slot units, not from the old greedy decoration spend",
            "equalSpend": "mode A and mode B require the same jewel size cost on both builds; if impossible no pair is selected",
            "nonOptimality": "pair selection is limited to the candidate frontiers retained by the bounded optimizer",
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Pair tier-aware builds at equal used-slot cost.")
    parser.add_argument("--input", type=Path, default=ROOT / "audit_v03_v2" / "real_builds_v2.json")
    parser.add_argument("--output", type=Path, default=ROOT / "audit_v03_v2" / "equal_slot_builds_v2.json")
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(f"Refusing to overwrite {args.output}")
    data = json.loads(args.input.read_text(encoding="utf-8"))
    result = build_pairs(data)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    complete = sum(p["equivalenceStatus"] == "equivalent" for p in result["modeA"]["pairs"])
    print(f"Wrote {args.output}: {len(result['modeA']['pairs'])} elemental pairs; "
          f"{complete} fully equivalent in mode A; mode B evaluated independently.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

