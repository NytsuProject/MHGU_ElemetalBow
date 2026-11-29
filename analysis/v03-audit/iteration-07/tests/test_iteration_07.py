from __future__ import annotations

import copy
import csv
import json
import sys
import unittest
from collections import defaultdict
from pathlib import Path

I07 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(I07 / "scripts"))

import i07_common as common
import simulate_iteration_07 as runner


class Iteration07Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.context = common.load_context()
        cls.scenarios, cls.unavailable = common.build_scenarios(cls.context)
        cls.packages = common.make_packages(cls.context["parameters"])
        cls.by_id = {row["scenarioId"]: row for row in cls.scenarios}

    def test_input_hashes_and_model_identity(self) -> None:
        hashes = common.validate_inputs()
        self.assertEqual(hashes[common.repo_path(common.MODEL_V5)],
                         "1ea1e9d145edb63830e9101d087588b679af278531808a7b788c1f11025b4d66")
        self.assertEqual(hashes[common.repo_path(common.STAGE_DATA)],
                         "6774b23ff70b179e08cd35be61223004988f950d5d0abf5fd985b31b3a1fb756")

    def test_scenario_matrix_is_complete_and_deterministic(self) -> None:
        self.assertEqual(len(self.scenarios), 8422)
        self.assertEqual(len(self.by_id), len(self.scenarios))
        self.assertEqual(sum(row["category"] == "A" for row in self.scenarios), 7881)
        self.assertEqual(sum(row["category"] == "B" for row in self.scenarios), 278)
        self.assertEqual(sum(row["category"] == "C" for row in self.scenarios), 263)
        self.assertEqual(len({row["profile"] for row in self.scenarios}), 15)
        self.assertEqual(len({(row["stage"], row["family"]) for row in self.scenarios}), 10)
        self.assertEqual(len({row["monsterId"] for row in self.scenarios}), 80)
        self.assertTrue(any(row["charge"] == 4 and row["category"] == "B" for row in self.scenarios))
        self.assertTrue(any(row["charge"] == 4 and row["category"] == "C" for row in self.scenarios))

    def test_excluded_monsters_never_appear(self) -> None:
        self.assertFalse(common.EXCLUDED_MONSTERS & {row["monsterId"] for row in self.scenarios})
        self.assertFalse(common.EXCLUDED_MONSTERS & {row["monsterId"] for row in self.unavailable})

    def test_target_boundaries(self) -> None:
        self.assertEqual(common.target_type(15), "favorable")
        self.assertEqual(common.target_type(14), "neutral")
        self.assertEqual(common.target_type(5), "neutral")
        self.assertEqual(common.target_type(4), "resistant")
        self.assertEqual(common.weakness_band(15), "moderada")
        self.assertEqual(common.weakness_band(20), "clara")
        self.assertEqual(common.weakness_band(30), "muy_alta")

    def test_all_three_target_types_are_present(self) -> None:
        counts = {target: sum(row["targetType"] == target for row in self.scenarios)
                  for target in ("favorable", "neutral", "resistant")}
        self.assertEqual(counts, {"favorable": 3451, "neutral": 3363, "resistant": 1608})

    def test_dependency_groups_are_explicit(self) -> None:
        for row in self.scenarios:
            self.assertEqual(row["independentUnitId"], f"monster:{row['monsterId']}")
            self.assertEqual(row["dependencyGroupId"], row["dependencyMonsterGroup"])
            self.assertTrue(row["dependencyWeaponGroup"].startswith("pair:"))
            self.assertTrue(row["dependencyHitzoneGroup"].startswith("hitzone:"))

    def test_common_build_category_is_legal_and_runtime_equivalent(self) -> None:
        scenario = next(row for row in self.scenarios if row["category"] == "B")
        elemental_build, raw_build = runner.builds_for_scenario(scenario, self.context, {})
        self.assertIs(elemental_build, raw_build)
        elemental, raw = common.simulate_pair(scenario, elemental_build, raw_build,
                                              self.packages["BALANCE_B_MODERATE"], self.context["catalogs"])
        self.assertEqual(common.active_signature(elemental["build"]["activeSkills"]),
                         common.active_signature(raw["build"]["activeSkills"]))
        self.assertEqual(len(elemental["build"]["jewels"]), len(raw["build"]["jewels"]))
        self.assertEqual(int(elemental["model"]["weaponLevelId"]), scenario["elementalWeaponLevelId"])
        self.assertEqual(int(raw["model"]["weaponLevelId"]), scenario["rawWeaponLevelId"])
        self.assertNotEqual(int(elemental["model"]["weaponLevelId"]), int(raw["model"]["weaponLevelId"]))

    def test_practical_category_is_not_claimed_causal(self) -> None:
        rows = [row for row in self.scenarios if row["category"] == "C"]
        self.assertTrue(rows)
        self.assertTrue(all(row["causalWeaponEvidence"] == "no_practical_choice" for row in rows))
        self.assertTrue(all(row["buildEquivalenceStatus"] == "not_equivalent_exploratory" for row in rows))

    def test_raw_reference_is_protected_across_packages(self) -> None:
        scenario = next(row for row in self.scenarios if row["category"] == "A")
        elemental_build, raw_build = runner.builds_for_scenario(scenario, self.context, {})
        cache: dict[str, dict] = {}
        _, raw_a = runner.simulate_cached(scenario, elemental_build, raw_build,
                                          self.packages["V03_BASELINE"], self.context, cache)
        _, raw_c = runner.simulate_cached(scenario, elemental_build, raw_build,
                                          self.packages["BALANCE_C_AGGRESSIVE"], self.context, cache)
        self.assertEqual(len(cache), 1)
        self.assertEqual(raw_a["rebalance"]["testDamage"], raw_c["rebalance"]["testDamage"])
        self.assertFalse(self.packages["BALANCE_C_AGGRESSIVE"]["allowRawReferenceChanges"])

    def test_candidates_are_bounded_derivations(self) -> None:
        selected = self.context["parameters"]["modelConfig"]
        self.assertEqual(self.packages["BALANCE_B_MODERATE"], selected)
        for cell, values in self.packages["BALANCE_A_CONSERVATIVE"]["byStageFamily"].items():
            self.assertAlmostEqual(values["rawFactor"], max(0.70, selected["byStageFamily"][cell]["rawFactor"] - 0.10))
            self.assertAlmostEqual(values["elementOffset"], max(-0.30, selected["byStageFamily"][cell]["elementOffset"] - 0.10))
        for cell, values in self.packages["BALANCE_C_AGGRESSIVE"]["byStageFamily"].items():
            self.assertAlmostEqual(values["rawFactor"], min(1.20, selected["byStageFamily"][cell]["rawFactor"] + 0.10))
            self.assertAlmostEqual(values["elementOffset"], min(0.40, selected["byStageFamily"][cell]["elementOffset"] + 0.10))

    def test_sensitivity_changes_one_parameter_family_at_a_time(self) -> None:
        variants = common.sensitivity_variants(self.packages["BALANCE_B_MODERATE"])
        self.assertEqual(len(variants), 23)
        self.assertIn("chargeRawMultipliers_C4_plus_10pct", variants)
        self.assertIn("chargeElementMultipliers_C1_plus_10pct", variants)
        self.assertEqual(variants["powerShotElement_1.00"]["powerShotElement"], 1.00)
        self.assertFalse(variants["noElementCoatings"]["elementCoatingEnabled"])

    def test_damage_by_charge_reconciles_with_totals(self) -> None:
        scenario = next(row for row in self.scenarios if row["category"] == "A")
        elemental_build, raw_build = runner.builds_for_scenario(scenario, self.context, {})
        elemental, raw = common.simulate_pair(scenario, elemental_build, raw_build,
                                              self.packages["BALANCE_B_MODERATE"], self.context["catalogs"])
        for result in (elemental["rebalance"], raw["rebalance"]):
            by_charge = common.damage_by_charge(result)
            self.assertAlmostEqual(sum(item["total"] for item in by_charge.values()), result["testDamage"], places=2)
            self.assertAlmostEqual(sum(item["physical"] for item in by_charge.values()), result["testRaw"], places=2)
            self.assertAlmostEqual(sum(item["element"] for item in by_charge.values()), result["testElement"], places=2)

    def test_charge_summary_excludes_undefined_raw_zero_comparisons(self) -> None:
        base = {
            "package": "TEST", "i05Partition": "calibration", "category": "A", "stage": "G_regular_proxy",
            "family": "Rapid", "element": "Fire", "targetType": "favorable", "monsterId": 1,
        }
        zeroes = {str(charge): {"physical": 0.0, "element": 0.0, "total": 0.0} for charge in range(1, 5)}
        undefined = copy.deepcopy(zeroes)
        undefined["1"] = {"physical": 10.0, "element": 0.0, "total": 10.0}
        losing = copy.deepcopy(zeroes)
        losing["1"] = {"physical": 0.0, "element": 0.0, "total": 0.0}
        losing_raw = copy.deepcopy(zeroes)
        losing_raw["1"] = {"physical": 5.0, "element": 0.0, "total": 5.0}
        rows = [
            dict(base, elementalDamageByCharge=undefined, rawDamageByCharge=zeroes),
            dict(base, elementalDamageByCharge=losing, rawDamageByCharge=losing_raw),
        ]
        summary = runner.write_charge_summary(rows)
        self.assertEqual(len(summary), 1)
        self.assertEqual(summary[0]["charge"], 1)
        self.assertEqual(summary[0]["rows"], 1)
        self.assertEqual(summary[0]["mean"], -100.0)

    def test_unavailable_cells_are_explicit(self) -> None:
        self.assertEqual(len(self.unavailable), 5379)
        cells = {row["pairId"] for row in self.unavailable if row["availabilityStatus"] == "unavailable_no_elemental_bow_in_proxy"}
        self.assertEqual(cells, {"CELL_G_regular_proxy_Pierce", "CELL_Desviante_rareza_11_Spread"})

    def test_generated_numeric_artifacts(self) -> None:
        required = (
            "ESCENARIOS_SIMULACION_I07.csv", "RESULTADOS_SIMULACION_I07.csv",
            "RESUMEN_POR_ETAPA_FAMILIA_I07.csv", "RESUMEN_POR_ELEMENTO_I07.csv",
            "RESUMEN_POR_PERFIL_I07.csv", "COMPARACIONES_RAW_ELEMENTAL_I07.csv",
            "SENSIBILIDAD_PARAMETROS_I07.csv", "COMPARACION_PAQUETES_I07.csv",
            "PARAMETROS_CANDIDATO_A_I07.json", "PARAMETROS_CANDIDATO_B_I07.json",
            "PARAMETROS_CANDIDATO_C_I07.json", "RUN_MANIFEST_I07.json",
        )
        for name in required:
            self.assertTrue((I07 / name).exists(), name)
        manifest = json.loads((I07 / "RUN_MANIFEST_I07.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["scenarioCount"], 8422)
        self.assertEqual(manifest["resultCount"], 33688)
        self.assertEqual(manifest["unavailableScenarioCount"], 5379)
        self.assertEqual(manifest["excludedMonsterIds"], [72, 105])
        for name, expected in manifest["outputHashes"].items():
            self.assertEqual(common.sha256_file(I07 / name), expected, name)
        with (I07 / "RESULTADOS_SIMULACION_I07.csv").open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            count = 0
            raw_reference: dict[str, str] = {}
            scenario_packages: dict[str, set[str]] = defaultdict(set)
            for row in reader:
                count += 1
                scenario_packages[row["scenarioId"]].add(row["package"])
                previous = raw_reference.setdefault(row["scenarioId"], row["rawTotal60"])
                self.assertEqual(previous, row["rawTotal60"], row["scenarioId"])
                if row["category"] == "B":
                    self.assertEqual(row["runtimeFullVectorEquivalent"], "True")
                    self.assertNotEqual(row["elementalModelWeaponLevelId"], row["rawModelWeaponLevelId"])
                self.assertEqual(int(row["elementalModelWeaponLevelId"]), int(row["elementalWeaponLevelId"]))
                self.assertEqual(int(row["rawModelWeaponLevelId"]), int(row["rawWeaponLevelId"]))
                if row["category"] == "C":
                    self.assertEqual(row["causalWeaponEvidence"], "no_practical_choice")
            self.assertEqual(count, 33688)
            self.assertEqual(len(scenario_packages), 8422)
            self.assertTrue(all(packages == set(common.PACKAGE_ORDER) for packages in scenario_packages.values()))

    def test_summaries_keep_comparison_categories_separate(self) -> None:
        for name in ("RESUMEN_POR_ETAPA_FAMILIA_I07.csv", "RESUMEN_POR_ELEMENTO_I07.csv",
                     "RESUMEN_POR_PERFIL_I07.csv", "RESUMEN_POR_MONSTRUO_I07.csv",
                     "RESUMEN_POR_HITZONE_I07.csv"):
            with (I07 / name).open(encoding="utf-8-sig", newline="") as handle:
                reader = csv.DictReader(handle)
                self.assertIn("category", reader.fieldnames or [])
                self.assertEqual({row["category"] for row in reader}, {"A", "B", "C"})

    def test_reports_and_hash_manifest_are_complete(self) -> None:
        import verify_i07_manifest as manifest_check

        for name in ("AUDITORIA_I06.md", "MODELO_SIMULACION_I07.md", "SUPUESTOS_Y_LIMITACIONES_I07.md",
                     "RECOMENDACION_FINAL.md", "CONTINUIDAD_EJECUCION.md", "MANIFEST_HASHES_I07.json"):
            self.assertTrue((I07 / name).exists(), name)
        recommendation = (I07 / "RECOMENDACION_FINAL.md").read_text(encoding="utf-8")
        statuses = [status for status in ("INSUFFICIENT_DATA", "NO_ACCEPTABLE_PACKAGE", "REVIEW", "EXPERIMENTAL_CANDIDATE")
                    if f"**{status}**" in recommendation]
        self.assertEqual(len(statuses), 1)
        document = json.loads((I07 / "MANIFEST_HASHES_I07.json").read_text(encoding="utf-8"))
        self.assertEqual(document["files"], manifest_check.collect())
        self.assertEqual(document["fileCount"], len(document["files"]))


if __name__ == "__main__":
    unittest.main()
