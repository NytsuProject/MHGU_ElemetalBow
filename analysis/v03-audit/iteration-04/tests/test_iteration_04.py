from __future__ import annotations

import copy
import csv
import json
import sys
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

import damage_model_v4 as dm
import run_iteration_04 as runner
from simulation_helpers_v4 import base_request, zone_overrides


class ConfigTests(unittest.TestCase):
    def setUp(self) -> None:
        self.bow = {
            "id_nivel": 42, "raw": 300, "elemento": "Fuego", "elemento_valor": 30,
            "elemento_valor_final": 30, "rareza": 5, "carga3_tipo": "Rapid",
            "carga3_nivel": 4, "carga4_tipo": "Heavy", "carga4_nivel": 5,
            "power_1": True, "power_2": True, "elemento_1": False, "elemento_2": False,
        }

    def test_scoped_layers_apply_in_documented_order(self):
        config = {
            "rawFactor": 0.70,
            "byFamily": {"Rapid": {"rawFactor": 0.80}},
            "byStage": {"Alto_rango_proxy": {"rawFactorDelta": 0.05}},
            "byElement": {"Fuego": {"rawFactor": 0.85}},
            "byProfile": {"Rapid/Fuego": {"rawFactorDelta": -0.10}},
            "byWeaponId": {"42": {"rawFactor": 0.90}},
        }
        resolved = dm._resolved_config(config, self.bow)
        self.assertAlmostEqual(resolved["rawFactor"], 0.90)

    def test_config_resolution_does_not_mutate_input(self):
        config = {"byFamily": {"Rapid": {"rawFactorDelta": 0.10}}}
        original = copy.deepcopy(config)
        dm._resolved_config(config, self.bow)
        self.assertEqual(config, original)

    def test_family_raw_factor_changes_elemental_but_not_raw_bow(self):
        elemental = dm._variant_weapon(self.bow, "rebalance", {"rawFactor": 0.85})
        raw_bow = {**self.bow, "elemento": "Ninguno", "elemento_valor": 0,
                   "elemento_valor_final": 0}
        raw = dm._variant_weapon(raw_bow, "rebalance", {"rawFactor": 0.85})
        self.assertEqual(elemental["raw"], 255)
        self.assertEqual(raw["raw"], 300)

    def test_element_offset_changes_only_element_value(self):
        baseline = dm._variant_weapon(self.bow, "rebalance", {"elementOffset": 0.0})
        increased = dm._variant_weapon(self.bow, "rebalance", {"elementOffset": 0.20})
        self.assertEqual(baseline["elemento_valor"], 53)
        self.assertEqual(increased["elemento_valor"], 59)
        self.assertEqual(baseline["raw"], increased["raw"])

    def test_capacity_and_coating_switch_are_explicit(self):
        config = {"elementCoatingCapacity": 50, "elementCoatingEnabled": False}
        weapon = dm._variant_weapon(self.bow, "rebalance", config)
        self.assertFalse(weapon["elemento_1"])
        self.assertFalse(weapon["elemento_2"])
        self.assertEqual(dm._summarize_capacity("element2", "rebalance", config, weapon), 50)

    def test_c4_retype_preserves_level_for_both_components(self):
        retyped = dm._shot_record(self.bow, 4, "rebalance", {"retypeC4": True})
        original = dm._shot_record(self.bow, 4, "rebalance", {"retypeC4": False})
        self.assertEqual((retyped["shotType"], retyped["shotLevel"]), ("Rapid", 5))
        self.assertEqual((original["shotType"], original["shotLevel"]), ("Heavy", 5))

    def test_charge_level_delta_is_clamped(self):
        high = dm._shot_record(self.bow, 3, "rebalance", {"chargeLevelDeltas": {"3": 9}})
        low = dm._shot_record(self.bow, 3, "rebalance", {"chargeLevelDeltas": {"3": -9}})
        self.assertEqual(high["shotLevel"], 5)
        self.assertEqual(low["shotLevel"], 1)

    def test_disabled_element_coatings_cannot_be_restored_by_skill(self):
        weapon = {**self.bow, "elemento_1": False, "elemento_2": False,
                  "rebalanceClass": "elemental"}
        options = dm._available_coatings(weapon, {}, {61: 15}, "rebalance", allow_element=False)
        self.assertFalse(any(name.startswith("element") for name in options))


class RunnerContractTests(unittest.TestCase):
    def test_metrics_accepts_incomplete_search_rows(self):
        result = runner.metrics([
            {"profile": "Rapid/Fuego", "family": "Rapid", "weaknessBand": "moderada",
             "elementVsRawPct": 7.5, "elementWins": True},
            {"profile": "Spread/Agua", "family": "Spread", "weaknessBand": "clara",
             "elementVsRawPct": -1.0, "elementWins": False},
        ])
        self.assertEqual(result["n"], 2)
        self.assertEqual(result["wins"], 1)
        self.assertIsNone(result["physicalContributionPP"])
        self.assertEqual(result["family"]["Rapid"]["n"], 1)

    def test_comparison_identity_distinguishes_fixed_route_and_sensitivity_variants(self):
        row = {"package": "test", "scenario": "target_fixed", "buildMode": "B",
               "stage": "G_builds", "profile": "Rapid/Fuego", "monsterId": 65,
               "hitzoneId": 240, "charge": 3, "sensitivityVariant": "C3"}
        runner.ensure_unique_comparisons([row, {**row, "scenario": "target_route"}])
        runner.ensure_unique_comparisons([row, {**row, "sensitivityVariant": "C3_plus1"}])
        with self.assertRaises(ValueError):
            runner.ensure_unique_comparisons([row, dict(row)])

    def test_shot_variants_inherit_each_package_without_mutating_it(self):
        config = {"rawFactor": 0.70, "retypeC4": True}
        variants = {name: cfg for name, cfg, _ in runner.shot_variant_configs(config)}
        self.assertEqual(variants["C1"]["rawFactor"], 0.70)
        self.assertFalse(variants["C4_unretyped"]["retypeC4"])
        self.assertEqual(variants["C3_plus1"]["chargeLevelDeltas"], {"3": 1})
        self.assertEqual(config, {"rawFactor": 0.70, "retypeC4": True})


class RecoveryDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.catalogs = dm.load_catalogs(runner.WEAPON_DB, runner.GEAR_DB)
        cls.pairs_data = json.loads(runner.PAIRS_V02.read_text(encoding="utf-8"))
        cls.profile_pairs = {pair["profile"]: pair for pair in cls.pairs_data["modeB"]["pairs"]}
        cls.csv_rows = runner.read_csv(runner.CSV_V03)

    def test_targets_come_from_iteration_02_mapping(self):
        expected = {
            "Rapid/Fuego": (65, 240), "Rapid/Agua": (96, 644),
            "Rapid/Hielo": (113, 877), "Rapid/Trueno": (40, 12),
            "Rapid/Dragon": (67, 266), "Spread/Fuego": (65, 240),
            "Spread/Agua": (96, 644), "Spread/Hielo": (113, 877),
            "Spread/Trueno": (40, 12), "Spread/Dragon": (67, 266),
            "Pierce/Fuego": (65, 240), "Pierce/Agua": (96, 644),
            "Pierce/Hielo": (113, 877), "Pierce/Trueno": (40, 12),
            "Pierce/Dragon": (67, 266),
        }
        self.assertEqual(set(expected), set(self.profile_pairs))
        for profile, target in expected.items():
            self.assertEqual(runner.target_for_profile(profile), target)

    def test_target_comparison_field_is_skill_roles_not_target_ids(self):
        comparison = self.profile_pairs["Rapid/Fuego"]["targetComparison"]
        self.assertIsInstance(comparison, list)
        self.assertTrue(all("role" in row for row in comparison))

    def test_reference_counts_are_preserved(self):
        favorable = runner.all_catalog_hitzones(self.csv_rows, "C_catalogo_hitzones")
        neutral = runner.all_catalog_hitzones(self.csv_rows, "C_neutral_resistente")
        stage_pairs = runner.make_stage_pairs(json.loads(runner.STAGES_V03.read_text(encoding="utf-8")))
        self.assertEqual((len(self.csv_rows), len(favorable), len(neutral), len(stage_pairs)),
                         (8610, 762, 900, 29))
        self.assertEqual(len(self.profile_pairs), 15)

    def test_stage_pairs_derive_equivalence_and_boolean_slot_spend(self):
        data = json.loads(runner.STAGES_V03.read_text(encoding="utf-8"))
        stage_pairs = runner.make_stage_pairs(data)
        for source, item in zip(data["pairs"], stage_pairs):
            match = runner.role_match(source["elementalBuild"], source["rawBuild"])
            self.assertEqual(item["equivalence"],
                             "equivalent" if match["equivalent"] else "not_equivalent")
            self.assertEqual(item["equivalentRoleCount"], match["equivalentRoles"])
            self.assertIsInstance(item["sameSlots"], bool)
            self.assertEqual(item["sameSlots"],
                             source["elementalBuild"]["usedSlots"] == source["rawBuild"]["usedSlots"])

    def test_training_sample_uses_only_calibration_monsters(self):
        favorable = runner.all_catalog_hitzones(self.csv_rows, "C_catalogo_hitzones")
        sample = runner.sample_training_rows(favorable, 6, self.catalogs)
        self.assertTrue(sample)
        self.assertTrue(all(runner.split_for_monster(int(row["monsterId"])) == "calibration"
                            for row in sample))
        counts = {}
        for row in sample:
            counts[row["profile"]] = counts.get(row["profile"], 0) + 1
        self.assertTrue(all(count <= 8 for count in counts.values()))

    def test_integral_smoke_case_matches_iteration_03(self):
        source = runner.all_catalog_hitzones(self.csv_rows, "C_catalogo_hitzones")[0]
        pair = self.profile_pairs[source["profile"]]
        row = runner.make_comparison(
            source["profile"], source["profile"].split("/")[0], source["profile"].split("/")[1],
            pair["elemental"], pair["physical"], self.catalogs, int(source["monsterId"]),
            source["monster"], int(source["hitzoneId"]), source["part"], "test",
            runner.I03_INTEGRAL, "favorable_hitzone", "G_builds",
            pair["equivalenceStatus"], bool(pair["sameUsedSlotBudget"]),
        )
        self.assertAlmostEqual(float(row["elementVsRawPct"]), float(source["elementVsRawPct"]), places=3)

    def test_charge_and_build_mode_are_propagated(self):
        pair = self.profile_pairs["Rapid/Fuego"]
        monster_id, zone_id = runner.target_for_profile(pair["profile"])
        row = runner.make_comparison(
            pair["profile"], "Rapid", "Fuego", pair["elemental"], pair["physical"],
            self.catalogs, monster_id, "Khezu", zone_id, "Cabeza", "test",
            runner.I03_INTEGRAL, "target_fixed", build_mode="A", charge=1,
            equivalence=pair["equivalenceStatus"], same_slots=pair["sameUsedSlotBudget"])
        self.assertEqual(row["charge"], 1)
        self.assertEqual(row["buildMode"], "A")
        self.assertIn('"charge":1', row["elementalSequenceJson"])

    def test_monster_split_is_deterministic_and_disjoint(self):
        ids = sorted({int(row["monsterId"]) for row in self.csv_rows})
        calibration = {monster_id for monster_id in ids if runner.split_for_monster(monster_id) == "calibration"}
        validation = {monster_id for monster_id in ids if runner.split_for_monster(monster_id) == "validation"}
        self.assertTrue(calibration)
        self.assertTrue(validation)
        self.assertFalse(calibration & validation)
        self.assertEqual(calibration | validation, set(ids))

    def test_every_stage_has_calibration_rows(self):
        stage_pairs = runner.make_stage_pairs(json.loads(runner.STAGES_V03.read_text(encoding="utf-8")))
        for stage in runner.STAGE_KEYS:
            self.assertTrue(any(pair["stage"] == stage and runner.split_for_monster(pair["monsterId"]) == "calibration"
                                for pair in stage_pairs))

    def test_fallback_and_routes_belong_to_selected_monster(self):
        stage_pairs = runner.make_stage_pairs(json.loads(runner.STAGES_V03.read_text(encoding="utf-8")))
        item = stage_pairs[0]
        fallback = runner.valid_fallback_zone(self.catalogs, item["monsterId"])
        request = base_request(item["elemental"], item["monsterId"], item["zoneId"])
        request["defaultHitzoneId"] = fallback
        request["zoneOverrides"] = zone_overrides(request, self.catalogs, runner.COMMON_E)
        zones = {int(zone["id_hitzona"]): int(zone["id_monstruo"]) for zone in self.catalogs["hitzones"]}
        self.assertEqual(zones[fallback], item["monsterId"])
        for route in request["zoneOverrides"].values():
            self.assertTrue(route)
            self.assertTrue(all(zones[zone_id] == item["monsterId"] for zone_id in route))

    def test_disabling_element_coatings_removes_them_from_current_build(self):
        pair = self.profile_pairs["Rapid/Fuego"]
        monster_id, zone_id = runner.target_for_profile(pair["profile"])
        request = base_request(pair["elemental"], monster_id, zone_id)
        result = dm.simulate(request, self.catalogs, {**runner.I03_INTEGRAL, "elementCoatingEnabled": False})
        self.assertFalse(any(name.startswith("element") for name in result["rebalance"]["coatingAvailable"]))
        self.assertFalse(result["rebalance"]["coating"].startswith("element"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
