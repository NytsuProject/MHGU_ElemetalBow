from __future__ import annotations

import copy
import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

I08 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(I08 / "scripts"))

import i08_common as common
import simulate_iteration_08 as runner


def zone(zone_id: int, shot: int, fire: int = 0, *, state: str = "A", resolved: int = 1,
         internal: int = 0, monster_id: int = 999999) -> dict:
    return {
        "id_hitzona": zone_id, "id_monstruo": monster_id, "estado_tabla": state,
        "nombre_resuelto": resolved, "es_slot_interno": internal, "disparo": shot,
        "fuego": fire, "agua": 0, "hielo": 0, "trueno": 0, "dragon": 0,
        "nombre_parte_es": f"zona {zone_id}",
    }


class Iteration08EligibilityTests(unittest.TestCase):
    def test_disparo_44_is_eligible(self) -> None:
        rows = common.eligible_zones({"hitzones": [zone(1, 44, 30)]}, 999999)
        self.assertEqual([row["id_hitzona"] for row in rows], [1])

    def test_disparo_20_element_30_is_favorable(self) -> None:
        rows = common.eligible_zones({"hitzones": [zone(2, 20, 30)]}, 999999)
        self.assertEqual(common.target_type(int(rows[0]["fuego"])), "favorable")
        self.assertEqual(common.weakness_band(30), "muy_alta")

    def test_disparo_zero_element_20_is_eligible(self) -> None:
        rows = common.eligible_zones({"hitzones": [zone(3, 0, 20)]}, 999999)
        self.assertEqual(len(rows), 1)
        self.assertEqual(int(rows[0]["disparo"]), 0)
        self.assertEqual(common.target_type(20), "favorable")

    def test_disparo_60_element_zero_is_resistant(self) -> None:
        rows = common.eligible_zones({"hitzones": [zone(4, 60, 0)]}, 999999)
        self.assertEqual(common.target_type(int(rows[0]["fuego"])), "resistant")

    def test_unresolved_zones_remain_excluded(self) -> None:
        rows = common.eligible_zones({"hitzones": [zone(5, 60, resolved=0)]}, 999999)
        self.assertEqual(rows, [])

    def test_internal_slots_remain_excluded(self) -> None:
        rows = common.eligible_zones({"hitzones": [zone(6, 60, internal=1)]}, 999999)
        self.assertEqual(rows, [])

    def test_non_a_states_remain_excluded(self) -> None:
        rows = common.eligible_zones({"hitzones": [zone(7, 60, state="B")]}, 999999)
        self.assertEqual(rows, [])

    def test_identical_duplicate_is_counted_once(self) -> None:
        repeated = zone(8, 20, 30)
        rows = common.eligible_zones({"hitzones": [repeated, copy.deepcopy(repeated)]}, 999999)
        self.assertEqual(len(rows), 1)

    def test_conflicting_duplicate_stops_execution(self) -> None:
        with self.assertRaises(RuntimeError):
            common.eligible_zones({"hitzones": [zone(9, 20, 30), zone(9, 80, 30)]}, 999999)


class Iteration08ScenarioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.context = common.load_context()
        cls.all_scenarios, cls.all_unavailable = common.build_scenarios(cls.context, "all_eligible_hitzones")
        cls.rep_scenarios, cls.rep_unavailable = common.build_scenarios(cls.context, "representative_no_shot_filter")
        cls.packages = common.make_packages(cls.context["parameters"])

    def test_hitzone_audit_matches_directive(self) -> None:
        audit = common.hitzone_audit(self.context)
        self.assertTrue(audit["matchesDirective"])
        self.assertEqual(audit["actual"]["eligibleAll"], 538)
        self.assertEqual(audit["actual"]["excludedShotLt45"], 402)
        self.assertEqual(audit["actual"]["excludedFavorableUniqueZones"], 282)
        self.assertEqual(audit["actual"]["monstersWithExcludedFavorable"], 74)
        self.assertEqual(audit["duplicateHitzoneRowsInCatalog"], 0)

    def test_samples_keep_population_profiles_and_cells_frozen(self) -> None:
        for scenarios in (self.all_scenarios, self.rep_scenarios):
            self.assertEqual(len({row["monsterId"] for row in scenarios}), 80)
            self.assertEqual(len({row["profile"] for row in scenarios}), 15)
            self.assertEqual(len({(row["stage"], row["family"]) for row in scenarios}), 10)
            self.assertFalse(common.EXCLUDED_MONSTERS & {row["monsterId"] for row in scenarios})
            self.assertEqual(len({row["scenarioId"] for row in scenarios}), len(scenarios))

    def test_expected_sample_sizes_and_categories(self) -> None:
        self.assertEqual(len(self.all_scenarios), 48054)
        self.assertEqual(len(self.rep_scenarios), 12057)
        self.assertEqual({category: sum(row["category"] == category for row in self.all_scenarios)
                          for category in ("A", "B", "C")}, {"A": 46806, "B": 638, "C": 610})
        self.assertEqual({category: sum(row["category"] == category for row in self.rep_scenarios)
                          for category in ("A", "B", "C")}, {"A": 10809, "B": 638, "C": 610})

    def test_low_disparo_real_hitzones_are_included(self) -> None:
        matches = [row for row in self.all_scenarios if row["hitzoneId"] == 374
                   and row["element"] == "Agua" and row["charge"] == 1]
        self.assertTrue(matches)
        self.assertTrue(all(row["physicalHitzone"] == 20 and row["elementHitzone"] == 30
                            and row["targetType"] == "favorable" for row in matches))

    def test_samples_are_separate_and_deterministic(self) -> None:
        self.assertFalse({row["scenarioId"] for row in self.all_scenarios}
                         & {row["scenarioId"] for row in self.rep_scenarios})
        rebuilt, _ = common.build_scenarios(self.context, "all_eligible_hitzones")
        self.assertEqual(rebuilt, self.all_scenarios)
        with tempfile.TemporaryDirectory(prefix="i08-scenarios-") as temporary:
            first = Path(temporary) / "first.csv"
            second = Path(temporary) / "second.csv"
            common.write_csv(first, self.all_scenarios)
            common.write_csv(second, rebuilt)
            self.assertEqual(common.sha256_file(first), common.sha256_file(second))

    def test_each_scenario_preserves_catalog_fields(self) -> None:
        zones = {int(row["id_hitzona"]): row for row in self.context["catalogs"]["hitzones"]}
        columns = {"Fuego": "fuego", "Agua": "agua", "Hielo": "hielo", "Trueno": "trueno", "Dragon": "dragon"}
        for row in self.all_scenarios[::137]:
            source = zones[row["hitzoneId"]]
            self.assertEqual(row["physicalHitzone"], int(source["disparo"] or 0))
            self.assertEqual(row["elementHitzone"], int(source[columns[row["element"]]] or 0))

    def test_candidates_keep_i07_configs_and_hashes(self) -> None:
        for name, filename in common.PACKAGE_FILES.items():
            source = common.I07 / filename
            document = json.loads(source.read_text(encoding="utf-8"))
            self.assertEqual(document["modelConfig"], self.packages[name])
            self.assertEqual(common.sha256_file(source), common.EXPECTED_HASHES[source])
            self.assertFalse(self.packages[name]["allowRawReferenceChanges"])

    def test_unavailable_population_and_cells_are_explicit(self) -> None:
        outside = {row["monsterId"] for row in self.all_unavailable
                   if row["availabilityStatus"] == "outside_published_i07_executable_population"}
        self.assertEqual(outside, {43, 51, 61, 69, 81, 85, 92, 93, 98, 117, 125, 130})
        cells = {row["pairId"] for row in self.all_unavailable
                 if row["availabilityStatus"] == "unavailable_no_elemental_bow_in_proxy"}
        self.assertEqual(cells, {"CELL_G_regular_proxy_Pierce", "CELL_Desviante_rareza_11_Spread"})


class Iteration08ModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.context = common.load_context()
        cls.packages = common.make_packages(cls.context["parameters"])
        cls.scenarios, _ = common.build_scenarios(cls.context, "all_eligible_hitzones")
        cls.by_key = {(row["profile"], row["monsterId"], row["hitzoneId"], row["charge"]): row
                      for row in cls.scenarios if row["category"] == "A"}

    def result(self, zone_id: int, package: str = "BALANCE_B_MODERATE") -> dict:
        scenario = self.by_key[("Rapid/Fuego", 46, zone_id, 1)]
        elemental_build, raw_build = runner.builds_for_scenario(scenario, self.context, {})
        elemental, raw = runner.simulate_cached(scenario, elemental_build, raw_build,
                                                self.packages[package], self.context, {})
        return common.result_row(scenario, package, self.packages[package], elemental, raw,
                                 common.EXPECTED_HASHES[common.MODEL_V5], common.validate_inputs(),
                                 common.EXPECTED_HASHES[common.I07 / common.PACKAGE_FILES[package]]
                                 if package in common.PACKAGE_FILES else common.canonical_hash(self.packages[package]))

    def test_physical_component_uses_real_disparo(self) -> None:
        low, high = self.result(53), self.result(55)
        self.assertEqual(low["elementHitzone"], high["elementHitzone"])
        self.assertEqual(low["physicalHitzone"], 50)
        self.assertEqual(high["physicalHitzone"], 80)
        self.assertAlmostEqual(low["elementalPhysical60"] * 80 / 50, high["elementalPhysical60"], delta=0.02)
        self.assertAlmostEqual(low["rawPhysical60"] * 80 / 50, high["rawPhysical60"], delta=0.02)
        self.assertAlmostEqual(low["elementalElement60"], high["elementalElement60"], places=2)

    def test_element_component_uses_weapon_element_column(self) -> None:
        weak, neutral = self.result(54), self.result(55)
        self.assertEqual(weak["physicalHitzone"], neutral["physicalHitzone"])
        self.assertEqual(weak["elementHitzone"], 5)
        self.assertEqual(neutral["elementHitzone"], 0)
        self.assertGreater(weak["elementalElement60"], neutral["elementalElement60"])
        self.assertAlmostEqual(weak["elementalPhysical60"], neutral["elementalPhysical60"], places=2)
        self.assertAlmostEqual(weak["rawPhysical60"], neutral["rawPhysical60"], places=2)

    def test_physical_and_element_values_are_not_swapped(self) -> None:
        weak, resistant = self.result(54), self.result(55)
        self.assertEqual(weak["physicalHitzone"], 80)
        self.assertNotEqual(weak["elementHitzone"], weak["physicalHitzone"])
        self.assertEqual(resistant["elementHitzone"], 0)
        self.assertEqual(resistant["targetType"], "resistant")
        self.assertNotEqual(resistant["elementalPhysical60"], resistant["elementalElement60"])

    def test_raw_is_protected_across_packages(self) -> None:
        scenario = self.by_key[("Rapid/Fuego", 46, 53, 1)]
        elemental_build, raw_build = runner.builds_for_scenario(scenario, self.context, {})
        cache: dict[tuple, dict] = {}
        cached_signatures = []
        independent_signatures = []
        raw_request = common.request_for(raw_build, scenario["monsterId"], scenario["hitzoneId"],
                                        scenario["charge"], scenario["rawWeaponLevelId"])

        def signature(simulation: dict) -> tuple:
            result = simulation["rebalance"]
            return (
                result["testRaw"], result["testElement"], result["testDamage"],
                common.canonical_hash(common.damage_by_charge(result)),
            )

        for package in common.PACKAGE_ORDER:
            _, raw = runner.simulate_cached(scenario, elemental_build, raw_build,
                                            self.packages[package], self.context, cache)
            cached_signatures.append(signature(raw))
            recalculated = common.dm.simulate(raw_request, self.context["catalogs"], self.packages[package])
            independent_signatures.append(signature(recalculated))
        self.assertEqual(len(cache), 1)
        self.assertEqual(len(set(cached_signatures)), 1)
        self.assertEqual(len(set(independent_signatures)), 1)
        self.assertEqual(cached_signatures, independent_signatures)

    def test_result_validation_rejects_duplicates_and_altered_invariants(self) -> None:
        scenario = self.by_key[("Rapid/Fuego", 46, 53, 1)]
        results = [self.result(53, package) for package in common.PACKAGE_ORDER]
        common.validate_results([scenario], results)
        duplicate = copy.deepcopy(results)
        duplicate[-1] = copy.deepcopy(duplicate[0])
        with self.assertRaises(RuntimeError):
            common.validate_results([scenario], duplicate)
        altered_raw = copy.deepcopy(results)
        altered_raw[-1]["rawPhysical60"] += 1.0
        with self.assertRaises(RuntimeError):
            common.validate_results([scenario], altered_raw)
        altered_zone = copy.deepcopy(results)
        altered_zone[-1]["physicalHitzone"] += 1
        with self.assertRaises(RuntimeError):
            common.validate_results([scenario], altered_zone)
        for field in ("configSha256", "modelSha256", "configSourceFileSha256", "inputDataSha256"):
            altered_provenance = copy.deepcopy(results)
            altered_provenance[-1][field] = "altered"
            with self.assertRaises(RuntimeError):
                common.validate_results([scenario], altered_provenance)

    def test_comparison_rejects_empty_representative_and_all_mismatch(self) -> None:
        old = self.result(53)
        with self.assertRaises(RuntimeError):
            common.comparison_i07_i08_rows([old], [copy.deepcopy(old)], [])
        altered_all = copy.deepcopy(old)
        altered_all["elementalTotal60"] += 1.0
        with self.assertRaises(RuntimeError):
            common.comparison_i07_i08_rows([old], [altered_all], [copy.deepcopy(old)])

    def test_charge_totals_reconcile(self) -> None:
        result = self.result(54)
        for side in ("elemental", "raw"):
            by_charge = result[f"{side}DamageByCharge"]
            self.assertAlmostEqual(sum(item["total"] for item in by_charge.values()), result[f"{side}Total60"], places=2)
            self.assertAlmostEqual(sum(item["physical"] for item in by_charge.values()), result[f"{side}Physical60"], places=2)
            self.assertAlmostEqual(sum(item["element"] for item in by_charge.values()), result[f"{side}Element60"], places=2)


class Iteration08WeightingTests(unittest.TestCase):
    def test_monster_with_many_rows_has_no_extra_weight(self) -> None:
        base = {
            "package": "TEST", "i05Partition": "calibration", "category": "A", "stage": "Bajo_rango_proxy",
            "family": "Rapid", "element": "Fuego", "profile": "Rapid/Fuego", "targetType": "favorable",
            "monsterName": "test", "weaknessBand": "moderada", "elementalWin": True,
            "withinTargetBand": True, "excessiveAdvantage": False,
        }
        rows = [dict(base, monsterId=1, elementVsRawPct=30.0)]
        rows += [dict(base, monsterId=2, elementVsRawPct=value) for value in (0.0, 10.0, 20.0)]
        units = common.monster_unit_rows(rows)
        weighted = common.weighted_grouped_rows(units, ("profile", "targetType"))
        self.assertEqual(weighted[0]["monsterCount"], 2)
        self.assertEqual(weighted[0]["meanOfMonsterMediansPP"], 20.0)
        self.assertEqual(weighted[0]["scenarioRows"], 4)
        self.assertEqual(common.summary(common.numeric_values(rows))["mean"], 15.0)

    def test_selection_unit_collapses_stages_and_keeps_stage_medians(self) -> None:
        base = {
            "package": "TEST", "i05Partition": "calibration", "category": "A", "family": "Rapid",
            "element": "Fuego", "profile": "Rapid/Fuego", "targetType": "favorable",
            "monsterId": 1, "monsterName": "test", "weaknessBand": "moderada", "elementalWin": True,
            "withinTargetBand": True, "excessiveAdvantage": False,
        }
        rows = [dict(base, stage="Bajo_rango_proxy", elementVsRawPct=10.0),
                dict(base, stage="Alto_rango_proxy", elementVsRawPct=30.0)]
        units = common.monster_unit_rows(rows)
        self.assertEqual(len(units), 1)
        self.assertEqual(units[0]["scenarioRows"], 2)
        self.assertEqual(units[0]["monsterMedianPP"], 20.0)
        self.assertEqual(units[0]["monsterMedianPPByStage"], {
            "Alto_rango_proxy": 30.0, "Bajo_rango_proxy": 10.0})
        weighted = common.weighted_grouped_rows(units, ("profile", "targetType"))
        self.assertEqual(weighted[0]["monsterCount"], 1)

    def test_ties_are_neither_elemental_nor_raw_wins(self) -> None:
        stats = common.summary([-1.0, 0.0, 1.0])
        self.assertEqual((stats["wins"], stats["losses"], stats["ties"]), (1, 1, 1))
        base = {
            "package": "TEST", "i05Partition": "calibration", "category": "A", "stage": "Bajo_rango_proxy",
            "family": "Rapid", "element": "Fuego", "profile": "Rapid/Fuego", "targetType": "neutral",
            "monsterId": 1, "monsterName": "test", "weaknessBand": "neutral", "elementalWin": False,
            "withinTargetBand": None, "excessiveAdvantage": None, "elementVsRawPct": 0.0,
        }
        unit = common.monster_unit_rows([base])[0]
        self.assertFalse(unit["monsterMedianDefeat"])
        self.assertTrue(unit["monsterMedianTie"])
        self.assertFalse(unit["monsterHasAnyLoss"])
        for metrics in (common.package_metrics_monster([base], "TEST"),
                        common.package_metrics_scenario([base], "TEST")):
            self.assertEqual(metrics["neutralElementalWinRatePct"], 0.0)
            self.assertEqual(metrics["neutralRawWinRatePct"], 0.0)
            self.assertEqual(metrics["neutralTieRatePct"], 100.0)
            self.assertFalse(metrics["gates"]["neutralRawWinRateGe50Pct"])

    def test_mixed_weakness_bands_remain_separate(self) -> None:
        base = {
            "package": "TEST", "i05Partition": "calibration", "category": "A", "stage": "Bajo_rango_proxy",
            "family": "Rapid", "element": "Fuego", "profile": "Rapid/Fuego", "targetType": "favorable",
            "monsterId": 1, "monsterName": "test", "elementalWin": True,
            "withinTargetBand": True, "excessiveAdvantage": False,
        }
        rows = [dict(base, weaknessBand="moderada", elementVsRawPct=8.0),
                dict(base, weaknessBand="clara", elementVsRawPct=18.0)]
        mixed = common.monster_unit_rows(rows)[0]
        self.assertEqual(mixed["weaknessBandsPresent"], ["clara", "moderada"])
        self.assertIsNone(mixed["monsterMedianExcessiveAdvantage"])
        separate = common.monster_unit_rows(rows, include_band=True)
        self.assertEqual(len(separate), 2)
        self.assertEqual({row["weaknessBand"] for row in separate}, {"clara", "moderada"})

    def test_monster_win_share_aggregates_across_profiles(self) -> None:
        base = {
            "package": "TEST", "i05Partition": "calibration", "category": "A", "stage": "Bajo_rango_proxy",
            "family": "Rapid", "element": "Fuego", "targetType": "favorable",
            "monsterName": "test", "weaknessBand": "moderada", "elementalWin": True,
            "withinTargetBand": True, "excessiveAdvantage": False,
        }
        rows = []
        for monster_id, profiles, value in (
            (1, ("P1", "P2", "P3", "P4"), 20.0),
            (2, ("P5", "P6", "P7"), 20.0),
            (3, ("P8",), -20.0),
        ):
            for profile in profiles:
                rows.append(dict(base, monsterId=monster_id, profile=profile, elementVsRawPct=value))
        metrics = common.package_metrics_monster(rows, "TEST")
        self.assertEqual(metrics["favorableMonsterProfileUnits"], 8)
        self.assertEqual(metrics["maxMonsterWinSharePct"], 57.1429)
        self.assertFalse(metrics["gates"]["maxMonsterWinShareLe25Pct"])

    def test_weighted_profile_flat_preserves_monster_counts(self) -> None:
        base = {
            "package": "TEST", "i05Partition": "calibration", "category": "A", "stage": "Bajo_rango_proxy",
            "family": "Rapid", "element": "Fuego", "profile": "Rapid/Fuego", "targetType": "favorable",
            "monsterName": "test", "weaknessBand": "moderada", "elementalWin": True,
            "withinTargetBand": True, "excessiveAdvantage": False,
        }
        rows = [dict(base, monsterId=1, elementVsRawPct=30.0, excessiveAdvantage=True)]
        rows += [dict(base, monsterId=2, elementVsRawPct=value) for value in (0.0, 10.0, 20.0)]
        units = common.monster_unit_rows(rows)
        weighted = common.weighted_grouped_rows(units, ("profile", "targetType"))[0]
        flat = common._profile_flat(weighted, True)
        self.assertEqual(flat["rows"], 2)
        self.assertEqual(flat["scenarioRows"], 4)
        self.assertEqual(flat["monsterCount"], 2)
        self.assertEqual(flat["medianPP"], 20.0)
        self.assertEqual(flat["meanPP"], 20.0)
        self.assertEqual(flat["excessiveAdvantages"], 1)

    def test_missing_metrics_do_not_pass_gates(self) -> None:
        metrics = common.package_metrics_monster([], "BALANCE_B_MODERATE")
        self.assertFalse(metrics["meetsSimulationGates"])
        self.assertIsNone(metrics["objectiveScoreLowerBetter"])
        self.assertTrue(metrics["failedGates"])


class Iteration08ArtifactTests(unittest.TestCase):
    def test_shard_and_merged_results_are_valid(self) -> None:
        context = common.load_context()
        for sample in common.SAMPLES:
            scenarios, _ = common.build_scenarios(context, sample)
            result_path = common.ROOT / runner.SAMPLE_FILES[sample]["results"]
            self.assertTrue(result_path.exists(), result_path.name)
            results = common.load_result_rows(result_path)
            common.validate_results(scenarios, results)

    def test_direct_i07_i08_matches_have_no_numeric_difference(self) -> None:
        path = common.ROOT / "COMPARACION_I07_I08.csv"
        self.assertTrue(path.exists())
        with path.open(encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.DictReader(handle))
        matched = [row for row in rows if row["comparisonType"] == "package_metric"]
        self.assertTrue(matched)
        for row in matched:
            self.assertEqual(row["populationDifference"], "none_80_frozen_published_i07_monsters")
            self.assertEqual(row["dataOrModelDifferenceOnMatchedScenarios"], "none_rep_and_all_verified")
            if row["matchedNumericDelta"] not in {"", "0.0", "0"}:
                self.fail(row)
            if row["matchedAllNumericDelta"] not in {"", "0.0", "0"}:
                self.fail(row)

    def test_run_manifest_hashes_and_counts(self) -> None:
        manifest = json.loads((common.ROOT / "RUN_MANIFEST_I08.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["scenarioCountsBySample"], {
            "all_eligible_hitzones": 48054, "representative_no_shot_filter": 12057})
        self.assertEqual(manifest["resultCountsBySample"], {
            "all_eligible_hitzones": 192216, "representative_no_shot_filter": 48228})
        for name, expected in manifest["outputHashes"].items():
            self.assertEqual(common.sha256_file(common.ROOT / name), expected, name)

    def test_reports_and_hash_manifest_are_complete(self) -> None:
        import verify_i08_manifest as manifest_check

        for name in ("AUDITORIA_I07.md", "CORRECCION_HITZONES_I08.md", "MODELO_Y_CONDICIONES_I08.md",
                     "RECOMENDACION_FINAL.md", "SUPUESTOS_Y_LIMITACIONES_I08.md",
                     "CONTINUIDAD_EJECUCION.md", "MANIFEST_HASHES_I08.json"):
            self.assertTrue((common.ROOT / name).exists(), name)
        recommendation = (common.ROOT / "RECOMENDACION_FINAL.md").read_text(encoding="utf-8")
        correction = (common.ROOT / "CORRECCION_HITZONES_I08.md").read_text(encoding="utf-8")
        self.assertIn("| Escenarios | 8422 | 12057 | 48054 |", correction)
        self.assertIn("| Perfil | Banda | Unidades monstruo |", recommendation)
        statuses = [status for status in ("BLOCKED", "PARTIAL", "NO_ACCEPTABLE_PACKAGE", "REVIEW",
                                           "EXPERIMENTAL_CANDIDATE") if f"**{status}**" in recommendation]
        self.assertEqual(len(statuses), 1)
        document = json.loads((common.ROOT / "MANIFEST_HASHES_I08.json").read_text(encoding="utf-8"))
        self.assertEqual(document["files"], manifest_check.collect())
        self.assertEqual(document["fileCount"], len(document["files"]))
        for name in runner.SUMMARY_OUTPUTS + ("COMPARACION_PAQUETES_REPRESENTATIVOS_I08.csv",):
            self.assertIn(name, manifest_check.REQUIRED)


if __name__ == "__main__":
    unittest.main()
