from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import build_optimizer as bo
import damage_model_v2 as dm


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Tier-aware, bounded MHGU bow build search.")
    parser.add_argument("--weapon-db", type=Path, required=True)
    parser.add_argument("--gear-db", type=Path, required=True)
    parser.add_argument("--beam-width", type=int, default=bo.ARMOR_BEAM_WIDTH)
    parser.add_argument("--armor-candidates", type=int, default=bo.ARMOR_CANDIDATES)
    parser.add_argument("--jewel-beam", type=int, default=bo.JEWEL_BEAM_PER_COST)
    parser.add_argument("--output", type=Path, default=ROOT / "audit_v03_v2" / "real_builds_v2.json")
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(f"Refusing to overwrite {args.output}")
    if min(args.beam_width, args.armor_candidates, args.jewel_beam) <= 0:
        parser.error("Search widths must be positive integers")
    data = bo.load_optimizer_data(args.weapon_db, args.gear_db)
    profiles = []
    definitions = bo.profile_definitions(data)
    for index, profile in enumerate(definitions, start=1):
        print(f"[{index}/{len(definitions)}] Searching {profile['label']}", flush=True)
        profiles.append(bo.optimize_profile(
            profile, data, beam_width=args.beam_width,
            armor_limit=args.armor_candidates, jewel_beam=args.jewel_beam,
        ))
    output = {
        "status": "tier_validated_bounded_search_no_global_optimality_claim",
        "optimizer": "tier-aware diverse armor beam plus bounded jewel-placement frontier v2",
        "talismanTablePresent": False,
        "talismanUse": "none; no talisman is invented or treated as an absolute-best G-rank build",
        "inputDatabases": {
            "weaponDb": {"sha256": sha256(args.weapon_db), "readOnly": True},
            "gearDb": {"sha256": sha256(args.gear_db), "readOnly": True},
        },
        "searchLimits": {"armorBeamWidth": args.beam_width,
                         "armorCandidateFrontier": args.armor_candidates,
                         "jewelBeamPerCost": args.jewel_beam,
                         "profileCandidatesPerUsedSlotCost": bo.PROFILE_CANDIDATES_PER_COST,
                         "optimalityProven": False},
        "targetEvaluation": {
            "source": "habilidades_activadas table in the local gear catalog",
            "fulfilled": "count of objectives whose activated threshold reaches the requested threshold",
            "coverage": "sum of capped point progress divided by target points; lower tiers receive partial credit only",
            "statuses": ["reached", "lower_tier", "inactive", "unavailable"],
            "fields": ["targetTreeId", "targetPoints", "targetSkillName", "actualPoints",
                       "actualThreshold", "actualSkillName", "targetReached", "pointsMissing", "status"],
        },
        "craftFilters": {
            "armor": "five G-rank, gender-neutral, non-event/non-arena/non-JP-exclusive pieces with recipe rows",
            "jewels": "only decorations with local recipe rows",
            "slotPlacement": "each jewel is assigned to a specific equipment piece and must fit its remaining slot capacity",
        },
        "profiles": profiles,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for profile in profiles:
        best = profile["bestFoundLegalCandidate"]
        print(f"{profile['label']}: {len(profile['candidatesByUsedSlots'])} used-slot budgets; "
              f"best found {best['fulfilled']}/7 goals at {best['usedSlots']}/{best['availableSlots']} slots")
    print(f"Wrote {args.output}; {len(profiles)} profiles, no global optimality claim.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

