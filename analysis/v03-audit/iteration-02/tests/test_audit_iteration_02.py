from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1]
PROJECT = PACKAGE.parents[2]
sys.path.insert(0, str(PACKAGE))
sys.path.insert(0, str(PACKAGE / "scripts"))
sys.path.insert(0, str(PROJECT))

import build_optimizer as bo
import damage_model as original_dm
import damage_model_v2 as dm
from match_build_slot_budgets_v2 import role_match, select_pair
from generate_results_v2 import base_request


def attack_target() -> dict:
    rows = [
        {"threshold": 10, "id": 31, "name": "Ataque +1", "nameEn": "Attack Up (S)"},
        {"threshold": 15, "id": 30, "name": "Ataque +2", "nameEn": "Attack Up (M)"},
        {"threshold": 20, "id": 29, "name": "Ataque +3", "nameEn": "Attack Up (L)"},
    ]
    return {
        "attack": {"role": "attack", "treeId": 18, "targetPoints": 15,
                   "targetSkillId": 30, "targetSkillName": "Ataque +2",
                   "targetSkillNameEn": "Attack Up (M)",
                   "targetEffect": {"kind": "raw_flat", "value": 15},
                   "positiveSkillTiers": rows, "negativeSkillTiers": []},
    }


class ObjectiveTierTests(unittest.TestCase):
    def test_attack_plus_one_does_not_meet_attack_plus_two(self):
        result = bo.evaluate_targets({18: 10}, attack_target(), [])
        item = result["targetSkillEvaluation"]["attack"]
        self.assertEqual(item["status"], "lower_tier")
        self.assertFalse(item["targetReached"])
        self.assertEqual(result["fulfilled"], 0)
        self.assertEqual(item["actualSkillNameEn"], "Attack Up (S)")
        self.assertEqual(item["actualThreshold"], 10)
        self.assertEqual(item["pointsMissing"], 5)

    def test_attack_plus_two_meets_target_and_reports_its_effect(self):
        result = bo.evaluate_targets({18: 15}, attack_target(), [])
        item = result["targetSkillEvaluation"]["attack"]
        self.assertEqual(item["status"], "reached")
        self.assertTrue(item["targetReached"])
        self.assertEqual(item["actualSkillNameEn"], "Attack Up (M)")
        self.assertEqual(item["actualEffect"], {"kind": "raw_flat", "value": 15})
        self.assertEqual(result["fulfilled"], 1)

    def test_inactive_skill_gets_no_fulfillment_or_coverage(self):
        result = bo.evaluate_targets({18: 9}, attack_target(), [])
        item = result["targetSkillEvaluation"]["attack"]
        self.assertEqual(item["status"], "inactive")
        self.assertFalse(item["targetReached"])
        self.assertEqual(item["actualSkillName"], None)
        self.assertEqual(result["fulfilled"], 0)
        self.assertEqual(item["progress"], 0.6)

    def test_tree_with_multiple_thresholds_selects_actual_tier(self):
        targets = attack_target()
        low = bo.evaluate_targets({18: 13}, targets, [])["targetSkillEvaluation"]["attack"]
        mid = bo.evaluate_targets({18: 18}, targets, [])["targetSkillEvaluation"]["attack"]
        high = bo.evaluate_targets({18: 20}, targets, [])["targetSkillEvaluation"]["attack"]
        self.assertEqual((low["actualThreshold"], low["actualSkillNameEn"]), (10, "Attack Up (S)"))
        self.assertEqual((mid["actualThreshold"], mid["actualSkillNameEn"]), (15, "Attack Up (M)"))
        self.assertEqual((high["actualThreshold"], high["actualSkillNameEn"]), (20, "Attack Up (L)"))

    def test_optimizer_ranks_target_tier_above_lower_tier(self):
        targets = attack_target()
        low = bo.ArmorState((10,), (0, 0, 0, 0, 0), 100, (1, 2, 3, 4, 5))
        reached = bo.ArmorState((15,), (0, 0, 0, 0, 0), 80, (6, 7, 8, 9, 10))
        self.assertGreater(bo._armor_rank(reached, targets, [], (18,), 0),
                           bo._armor_rank(low, targets, [], (18,), 0))


class PairAndSlotTests(unittest.TestCase):
    @staticmethod
    def _pair_build(label: str, lower_role: str | None = None) -> dict:
        details = {}
        for role in ("shot", "load_up", "trueshot", "weakness_exploit",
                     "core_offense", "critical_damage", "coating_access"):
            target_points = 15 if role in {"core_offense", "coating_access"} else 10
            reached = role != lower_role
            threshold = target_points if reached else 10
            details[role] = {"targetSkillName": f"{role} target", "targetPoints": target_points,
                             "actualSkillName": f"{role} tier", "actualThreshold": threshold,
                             "status": "reached" if reached else "lower_tier",
                             "targetReached": reached,
                             "progress": 1.0 if reached else threshold / target_points}
        return {"label": label, "targetSkillEvaluation": details,
                "availableSlots": 6, "usedSlots": 3, "fulfilled": sum(x["targetReached"] for x in details.values()),
                "coverage": sum(x["progress"] for x in details.values())/7,
                "pointsMissing": 0 if lower_role is None else 5, "effects": {}}

    def test_pair_match_does_not_call_lower_tier_equivalent(self):
        elemental = self._pair_build("Rapid/Fuego")
        raw_lower = self._pair_build("Raw/Rapid", "core_offense")
        result = role_match(elemental, raw_lower)
        self.assertFalse(result["equivalent"])
        self.assertEqual(result["equivalentRoles"], 6)
        self.assertIn("core_offense", [x["role"] for x in result["rows"]
                                       if not x["equivalentAtRequestedLevel"]])

    def test_pair_selector_prefers_exact_tiers_and_equal_slot_spend(self):
        elemental = self._pair_build("Rapid/Fuego")
        raw_lower = self._pair_build("Raw/Rapid", "core_offense")
        raw_exact = self._pair_build("Raw/Rapid")
        e_profile = {"label": "Rapid/Fuego", "shotType": "Rapid", "element": "Fuego",
                     "candidatesByUsedSlots": {"3": [elemental]}}
        p_profile = {"label": "Raw/Rapid", "shotType": "Rapid", "element": None,
                     "candidatesByUsedSlots": {"3": [raw_lower, raw_exact]}}
        selected = select_pair(e_profile, p_profile, "A")
        self.assertEqual(selected["equivalenceStatus"], "equivalent")
        self.assertEqual(selected["physical"]["targetSkillEvaluation"]["core_offense"]["actualThreshold"], 15)
        self.assertEqual(selected["jewelSlotsUsedElemental"], selected["jewelSlotsUsedPhysical"])
        self.assertLessEqual(selected["jewelSlotsUsedElemental"], selected["sharedSlotBudget"])

    def test_jewel_sizes_must_fit_the_equipment_slot_capacity(self):
        slots = {"weapon": 1, "helmet": 2, "chest": 0}
        valid = bo.validate_slot_placements(slots,
            [{"jewelId": 1, "equipment": "helmet"}], {1: 2})
        invalid = bo.validate_slot_placements(slots,
            [{"jewelId": 1, "equipment": "weapon"}], {1: 2})
        self.assertTrue(valid["legal"])
        self.assertEqual(valid["usedSlots"], 2)
        self.assertFalse(invalid["legal"])


class DamageAndSensitivityTests(unittest.TestCase):
    @staticmethod
    def _active(tree: int, threshold: int, name: str, name_en: str) -> dict:
        return {"treeId": tree, "threshold": threshold, "name": name,
                "nameEn": name_en, "points": threshold}

    def test_actual_element_skill_tier_changes_element_damage(self):
        one = dm._derive_effects([self._active(27, 10, "Ataque fuego +1", "Fire Atk +1")], {}, [])
        two = dm._derive_effects([self._active(27, 15, "Ataque fuego +2", "Fire Atk +2")], {}, [])
        self.assertAlmostEqual(dm._element_from_skills(100, one, "Fuego"), 109)
        self.assertAlmostEqual(dm._element_from_skills(100, two, "Fuego"), 116)

    def test_c4_retype_applies_to_raw_and_elemental_without_changing_level(self):
        bows = [
            {"carga3_tipo": "Rapid", "carga3_nivel": 3, "carga4_tipo": "Pierce", "carga4_nivel": 4,
             "elemento": "Fuego", "elemento_valor_final": 30, "raw": 300, "elemento_valor": 30},
            {"carga3_tipo": "Rapid", "carga3_nivel": 3, "carga4_tipo": "Pierce", "carga4_nivel": 4,
             "elemento": "Ninguno", "elemento_valor_final": 0, "raw": 350, "elemento_valor": 0},
        ]
        for bow in bows:
            retyped = dm._shot_record(bow, 4, "rebalance", {"retypeC4": True})
            original = dm._shot_record(bow, 4, "rebalance", {"retypeC4": False})
            self.assertEqual((retyped["shotType"], retyped["shotLevel"]), ("Rapid", 4))
            self.assertEqual(retyped["mvs"], dm.SHOT_MVS["Rapid"][4])
            self.assertEqual((original["shotType"], original["shotLevel"]), ("Pierce", 4))
            self.assertEqual(original["mvs"], dm.SHOT_MVS["Pierce"][4])

    def test_power_shot_uses_next_charge_and_explicit_config_has_no_state_leak(self):
        bow = {"carga3_tipo": "Rapid", "carga3_nivel": 3,
               "carga4_tipo": "Pierce", "carga4_nivel": 4}
        on_first = dm._shot_record(bow, 4, "rebalance", {"retypeC4": True})
        off = dm._shot_record(bow, 4, "rebalance", {"retypeC4": False})
        on_again = dm._shot_record(bow, 4, "rebalance", {"retypeC4": True})
        sequence = dm._sequence(bow, 3, 4, "power", "rebalance", {"retypeC4": True})
        self.assertEqual([x["charge"] for x in sequence], [3, 4])
        self.assertEqual(sequence[1]["shotType"], "Rapid")
        self.assertEqual(sequence[1]["shotLevel"], 4)
        self.assertEqual(on_first, on_again)
        self.assertEqual(off["shotType"], "Pierce")

    def test_sensitivity_artifacts_recalculate_75_matchups_per_mode_and_config(self):
        path = PACKAGE / "audit_v03_v2" / "sensitivity_v2.json"
        if not path.exists():
            self.skipTest("Generated sensitivity artifact is not present")
        result = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(result["comparisonCount"], 11 * 2 * 75)
        self.assertEqual(result["comparisonsPerConfigurationPerBuildMode"], 75)
        for config in result["configurations"]:
            for mode in ("A", "B"):
                count = sum(row["configuration"]["name"] == config["name"]
                            and row["buildMode"] == mode for row in result["comparisons"])
                self.assertEqual(count, 75)
        self.assertTrue(all(row["sameConfigurationAppliedToBoth"]
                            for row in result["comparisons"]))

    def test_generated_builds_have_five_craftable_pieces_and_legal_jewel_placements(self):
        path = PACKAGE / "audit_v03_v2" / "real_builds_v2.json"
        if not path.exists():
            self.skipTest("Generated build artifact is not present")
        result = json.loads(path.read_text(encoding="utf-8"))
        for profile in result["profiles"]:
            candidate = profile["bestFoundLegalCandidate"]
            self.assertEqual(len(candidate["pieces"]), 5)
            self.assertTrue(all(piece["recipeRows"] > 0 for piece in candidate["pieces"]))
            self.assertTrue(all(jewel["recipeRows"] > 0 for jewel in candidate["jewels"]))
            sizes = {int(jewel["id"]): int(jewel["size"]) for jewel in candidate["jewels"]}
            check = bo.validate_slot_placements(candidate["slotsByEquipment"],
                                                 candidate["jewelPlacements"], sizes)
            self.assertTrue(check["legal"], check["errors"])
            self.assertEqual(check["usedSlots"], candidate["usedSlots"])

    def test_pair_artifact_has_both_modalities_and_equal_spend(self):
        path = PACKAGE / "audit_v03_v2" / "equal_slot_builds_v2.json"
        if not path.exists():
            self.skipTest("Generated pair artifact is not present")
        result = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(len(result["modeA"]["pairs"]), 15)
        self.assertEqual(len(result["modeB"]["pairs"]), 15)
        for mode in ("modeA", "modeB"):
            for pair in result[mode]["pairs"]:
                self.assertTrue(pair["sameUsedSlotBudget"])
                self.assertEqual(pair["jewelSlotsUsedElemental"], pair["jewelSlotsUsedPhysical"])
                self.assertLessEqual(pair["jewelSlotsUsedElemental"], pair["sharedSlotBudget"])

    def test_v03_defaults_match_original_model_for_all_nineteen_profiles(self):
        path = PACKAGE / "audit_v03_v2" / "real_builds_v2.json"
        weapon_db, gear_db = PROJECT / "DB" / "mhgu_elemental_bow.sqlite", PROJECT / "DB" / "mhgu_armaduras_joyas.sqlite"
        if not path.exists() or not weapon_db.is_file() or not gear_db.is_file():
            self.skipTest("Input databases or generated build artifact are not present")
        old_catalogs = original_dm.load_catalogs()
        new_catalogs = dm.load_catalogs(weapon_db, gear_db)
        real = json.loads(path.read_text(encoding="utf-8"))
        keys = ("comboRaw", "comboElement", "comboDamage", "testRaw", "testElement",
                "testDamage", "coating", "coatingCapacity", "maxCharge")
        for profile in real["profiles"]:
            build = profile["bestFoundLegalCandidate"]
            monster = int(profile.get("monsterId") or 65)
            zone = int(profile.get("zoneId") or 240)
            request = base_request(build, monster, zone)
            old = original_dm.simulate(request, old_catalogs)
            new = dm.simulate(request, new_catalogs, dm.V03_CONFIG)
            for variant in ("original", "rebalance"):
                for key in keys:
                    self.assertEqual(old[variant][key], new[variant][key],
                                     (profile["label"], variant, key))


if __name__ == "__main__":
    unittest.main(verbosity=2)

