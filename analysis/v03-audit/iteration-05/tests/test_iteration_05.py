from __future__ import annotations

import copy
import csv
import hashlib
import json
import sqlite3
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import damage_model_v5 as v5
import prepare_split_i05 as split
import reconstruct_progression as progression
from source_kiranico import parse_branch_page
from source_mhxx_recipes import split_weapon_name

WEAPON_DB = Path("C:/Users/Mariana/Documents/SIMULADORELEMENTAL/DB/mhgu_elemental_bow.sqlite")
GEAR_DB = Path("C:/Users/Mariana/Documents/SIMULADORELEMENTAL/DB/mhgu_armaduras_joyas.sqlite")


def sample_bow(**overrides):
    bow = {
        "id_nivel": 10, "id_arma": 2, "nivel": 3, "rareza": 3,
        "nombre_es": "Prueba", "nombre_final_es": "Prueba final",
        "raw": 300, "elemento": "Dragon", "elemento_valor": 32,
        "elemento_valor_final": 32, "afinidad": -30, "defensa": 0,
        "slots": 1, "carga1_tipo": "Rapid", "carga1_nivel": 2,
        "carga2_tipo": "Rapid", "carga2_nivel": 3,
        "carga3_tipo": "Rapid", "carga3_nivel": 4,
        "carga4_tipo": "Heavy", "carga4_nivel": 5,
        "num_cargas_naturales": 3, "power_1": True, "power_2": False,
        "elemento_1": False, "elemento_2": False,
    }
    bow.update(overrides)
    return bow


class KiranicoParserTests(unittest.TestCase):
    def test_stats_and_recipes_are_separated(self):
        html = """
        <html><title>Ashen Wrath - MHGU</title><body><table>
        <tr><td>Ashen Wrath LV1</td><td>150</td>
        <td><span class="element-1">Fir 10</span><span style="color:red">-5%</span></td>
        <td><small><div>Rapid Lv2</div><div>Rapid Lv3</div><div>Rapid Lv3</div><div>Heavy Lv4</div></small></td>
        <td><div><span class="text-primary">Pow1</span><span class="text-muted">Psn</span></div></td>
        <td>◯――</td><td>Rare 3</td></tr>
        <tr><td>Ashen Wrath LV2</td><td>170</td><td>Fir 15</td>
        <td><div>Rapid Lv2</div><div>Rapid Lv3</div><div>Rapid Lv3</div><div>Heavy Lv4</div></td>
        <td>Pow1</td><td>◯――</td><td>Rare 3</td></tr>
        <tr><th></th><th>Price</th><th>Create</th><th>Upgrade</th></tr>
        <tr><td>Ashen Wrath LV1</td><td>3,000z</td>
        <td><span class="badge">Key</span><a href="/item/4808d">Glavenus Scale</a> x4
        <a href="/item/ab40b">Glavenus Pyroshell</a> x4 ―
        <a href="/item/dd960">Glavenus Scrap</a> x2</td><td></td></tr>
        <tr><td>Ashen Wrath LV2</td><td>33,000z</td><td></td>
        <td><a href="/item/53d78">Monster Keenbone</a> x4
        <a href="/item/category/5869b">Glavenus LV1</a>: 10</td></tr>
        </table></body></html>
        """
        parsed = parse_branch_page(html, "https://mhgu.kiranico.com/weapon/test", "2026-11-28T00:00:00Z")
        self.assertEqual(len(parsed["levels"]), 2)
        first, second = parsed["levels"]
        self.assertEqual((first["raw"], first["element"], first["elementValue"], first["affinity"]),
                         (150, "Fuego", 10, -5))
        self.assertEqual(first["charges"][3], {"type": "Heavy", "level": 4})
        self.assertEqual(first["slotCount"], 1)
        self.assertTrue(first["createKey"])
        self.assertFalse(first["createMaterials"][1]["scrap"])
        self.assertTrue(first["createMaterials"][2]["scrap"])
        self.assertEqual(second["upgradeMaterials"][1]["unit"], "category_points")
        self.assertEqual(second["upgradeMaterials"][1]["quantity"], 10)

    def test_roman_rarity_and_arc_shot_label(self):
        html = """
        <table><tr><td>Crimson Bow LV15</td><td>330</td><td></td>
        <td>Arc Shot: Blast | Pierce Lv3 | Rapid Lv3 | Heavy Lv4 | Rapid Lv4</td>
        <td>Pow1</td><td>◯◯◯</td><td>Rare X</td></tr></table>
        """
        parsed = parse_branch_page(html, "https://mhgu.kiranico.com/weapon/test", "2026-11-28T00:00:00Z")
        self.assertEqual(len(parsed["levels"]), 1)
        level = parsed["levels"][0]
        self.assertEqual((level["level"], level["rarity"], level["slotCount"]), (15, 10, 3))
        self.assertEqual(len(level["charges"]), 4)


class SourceMappingTests(unittest.TestCase):
    def test_mhxx_name_and_level_are_parsed_strictly(self):
        self.assertEqual(split_weapon_name("Ashen Vainglory - Lv.7"),
                         ("Ashen Vainglory", 7))
        self.assertIsNone(split_weapon_name("Ashen Vainglory"))


def read_csv(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


class SplitPredeclarationTests(unittest.TestCase):
    def test_assignment_is_deterministic_at_monster_level(self):
        self.assertEqual(split.split_assignment(37), split.split_assignment(37))
        self.assertIn(split.split_assignment(37)[0], {"calibration", "validation"})

    def test_saved_i05_split_preserves_holdout_limitations(self):
        manifest = json.loads((ROOT / "results" / "SPLIT_I05.json").read_text(encoding="utf-8"))
        exposure = read_csv("results/EXPOSICION_MONSTRUOS_I05.csv")
        self.assertEqual(manifest["status"], "predeclared_before_i05_calibration")
        self.assertEqual(manifest["split"]["calibrationMonsterCount"], 73)
        self.assertEqual(manifest["split"]["validationMonsterCount"], 21)
        self.assertEqual(manifest["matchupPools"]["i05CalibrationFavorableRows"], 582)
        self.assertEqual(manifest["matchupPools"]["i05ValidationFavorableRows"], 180)
        self.assertEqual(manifest["historicalExposure"]["previouslyUnexposedEligibleMonsterCount"], 14)
        self.assertEqual(manifest["historicalExposure"]["unexposedValidationMonsterIds"], [72, 105])
        self.assertFalse(manifest["historicalExposure"]["genuinelyUnseenFavorableValidationExists"])
        self.assertEqual(len(exposure), 130)
        self.assertTrue(all(manifest["integrityChecks"].values()))


class ReconstructionIntegrityTests(unittest.TestCase):
    def test_pair_equivalence_is_derived_from_recorded_roles(self):
        self.assertEqual(progression.pair_equivalence({"equivalentRoleCount": 1})["status"],
                         "not_equivalent")
        self.assertEqual(progression.pair_equivalence({"equivalentRoleCount": 7})["status"],
                         "equivalent")
        self.assertEqual(progression.pair_equivalence({})["status"], "unknown")
        with self.assertRaises(RuntimeError):
            progression.pair_equivalence({"equivalenceStatus": "equivalent", "equivalentRoleCount": 2})

    def test_curves_have_unique_levels_and_consistent_deltas(self):
        curves = read_csv("CURVAS_PROGRESION_ARCOS.csv")
        self.assertEqual(len(curves), 735)
        self.assertEqual(len({row["weaponLevelId"] for row in curves}), 735)
        self.assertEqual(len({(row["branchId"], row["upgradeLevel"]) for row in curves}), 735)
        by_id = {row["weaponLevelId"]: row for row in curves}
        for row in curves:
            if row["predecessorWeaponLevelId"] == "unknown":
                continue
            predecessor = by_id[row["predecessorWeaponLevelId"]]
            self.assertEqual(int(row["rawDeltaFromPredecessor"]),
                             int(row["raw"]) - int(predecessor["raw"]))

    def test_matrix_and_manifest_agree_on_non_equivalent_pairs(self):
        matrix = read_csv("MATRIZ_60_PERFILES.csv")
        manifest = json.loads((ROOT / "MANIFIESTO_RECONSTRUCCION.json").read_text(encoding="utf-8"))
        self.assertEqual(len(matrix), 60)
        self.assertEqual(len({(row["stageKey"], row["profile"]) for row in matrix}), 60)
        saved = [row for row in matrix if row["i04PairAvailable"] == "True"]
        self.assertEqual(len(saved), 29)
        self.assertTrue(all(row["i04PairEquivalenceStatus"] == "not_equivalent" for row in saved))
        self.assertTrue(all(row["buildEvidenceStatus"] == "saved_not_equivalent_pair" for row in saved))
        self.assertTrue(all(row["comparisonValid"] == "False" for row in matrix))
        self.assertTrue(manifest["stagePairs"]["allPairsNotEquivalent"])
        self.assertEqual(manifest["stagePairs"]["notEquivalentPairCount"], 29)
        self.assertEqual(manifest["stagePairs"]["equivalentPairCount"], 0)

    def test_recipes_remain_candidates_and_record_counts_are_stable(self):
        recipes = read_csv("RECETAS_Y_DESBLOQUEOS.csv")
        counts = {}
        for row in recipes:
            counts[row["recordType"]] = counts.get(row["recordType"], 0) + 1
        self.assertEqual(counts, {
            "weapon_level_status": 735, "recipe_material": 2791,
            "recipe_material_candidate": 2280, "price_candidate": 766,
            "price": 700, "arena_association_candidate": 14,
        })
        self.assertFalse(any(row["mhguVerificationStatus"] == "verified" for row in recipes))


class CalibrationTraceabilityTests(unittest.TestCase):
    def test_candidate_status_matches_measured_acceptance(self):
        document = json.loads((ROOT / "PARAMETROS_ETAPA_FAMILIA.json").read_text(encoding="utf-8"))
        self.assertEqual(document["approvalStatus"], "not_approved_no_implementation")
        self.assertEqual(document["cellStatusCounts"], {
            "best_candidate_fails_acceptance": 1,
            "calibrated_experimental_not_approved": 5,
            "partial_candidate_not_approved": 4,
            "unavailable_no_elemental_bow_in_proxy": 2,
        })
        self.assertEqual(len(document["cells"]), 12)
        self.assertEqual(len(document["modelConfig"]["byStageFamily"]), 10)
        for cell in document["cells"]:
            if cell["status"] == "unavailable_no_elemental_bow_in_proxy":
                self.assertIsNone(cell["parameters"])
                continue
            metrics = cell["metrics"]
            self.assertIsInstance(cell["atSearchBoundary"], bool)
            if cell["status"] == "calibrated_experimental_not_approved":
                self.assertTrue(metrics["meetsCoreCriteria"])
            elif cell["status"] == "partial_candidate_not_approved":
                self.assertEqual(metrics["losses"], 0)
                self.assertTrue(metrics["p10Nonnegative"])
                self.assertFalse(metrics["bandMediansInRange"])
            else:
                self.assertEqual(cell["status"], "best_candidate_fails_acceptance")
                self.assertTrue(metrics["losses"] > 0 or not metrics["p10Nonnegative"])

    def test_selected_rows_and_grid_counts_are_traceable(self):
        grid = read_csv("results/BUSQUEDA_ETAPA_FAMILIA_I05.csv")
        results = read_csv("results/RESULTADOS_CALIBRACION_I05.csv")
        packages = {}
        for row in results:
            packages[row["package"]] = packages.get(row["package"], 0) + 1
        self.assertEqual(len(grid), 350)
        self.assertEqual(sum(row["selected"] == "true" for row in grid), 10)
        self.assertEqual(len(results), 92)
        self.assertEqual(packages, {"I05_selected": 46, "v03_baseline": 46})


class EvaluationIntegrityTests(unittest.TestCase):
    def test_main_rows_branches_and_holdout_limits_are_traceable(self):
        rows = read_csv("RESULTADOS_ITERACION_05.csv")
        favorable = [row for row in rows if row["scenario"] in {"stage_fixed", "stage_route"}]
        neutral = [row for row in rows if row["scenario"] == "neutral_fixed"]
        self.assertEqual((len(rows), len(favorable), len(neutral)), (128, 116, 12))
        packages = {package: sum(row["package"] == package for row in rows)
                    for package in {row["package"] for row in rows}}
        self.assertEqual(packages, {"v03_baseline": 64, "I05_selected": 64})
        self.assertTrue(all(row["equivalenceStatus"] == "not_equivalent" for row in rows))
        self.assertTrue(all(int(row["equivalentRoleCount"]) < 7 for row in rows))

        branches = read_csv("results/ANALISIS_RAMAS_I05.csv")
        exceptions = read_csv("results/EXCEPCIONES_CANDIDATAS_I05.csv")
        statuses = {status: sum(row["branchStatus"] == status for row in branches)
                    for status in {row["branchStatus"] for row in branches}}
        self.assertEqual(len(branches), 29)
        self.assertEqual(statuses, {
            "gana_dentro_de_banda": 9,
            "gana_pero_fuera_de_banda": 18,
            "pierde_en_al_menos_un_escenario": 2,
        })
        self.assertEqual(len(exceptions), 20)
        self.assertTrue(all(row["approvalStatus"] == "no_weapon_override_approved"
                            for row in exceptions))

        summary = json.loads((ROOT / "results" / "RESUMEN_EVALUACION_I05.json").read_text(encoding="utf-8"))
        self.assertEqual(summary["counts"], {
            "pairs": 29, "mainRows": 128, "neutralPairs": 6,
            "branchRows": 29, "exceptionCandidates": 20,
            "sensitivityRows": 927, "sensitivityUnavailableRows": 27,
        })
        unavailable = read_csv("results/SENSIBILIDAD_NO_DISPONIBLE_I05.csv")
        self.assertEqual(len(unavailable), 27)
        self.assertEqual(len(summary["sensitivityUnavailable"]), 27)
        self.assertEqual(summary["splitUsage"]["calibrationMonsterIdsUsed"], [40, 65, 96, 113])
        self.assertEqual(summary["splitUsage"]["validationMonsterIdsUsed"], [67])
        self.assertFalse(summary["splitUsage"]["genuinelyUnseenFavorableValidationExists"])
        accepted_cells = {(row["stage"], row["family"]) for row in summary["stageFamilySummaries"]
                          if row["meetsCoreCriteria"]}
        self.assertEqual(accepted_cells, {
            ("Bajo_rango_proxy", "Spread"), ("Bajo_rango_proxy", "Pierce"),
            ("Alto_rango_proxy", "Pierce"), ("G_regular_proxy", "Rapid"),
        })
        profiles = summary["profileSummaries"]
        self.assertEqual(len(profiles), 15)
        self.assertEqual(sum(row["losses"] == 0 for row in profiles), 13)
        self.assertEqual({row["profile"] for row in profiles if row["losses"]},
                         {"Spread/Fuego", "Spread/Hielo"})

    def test_sensitivities_keep_protected_raw_reference_and_expected_signs(self):
        main = read_csv("RESULTADOS_ITERACION_05.csv")
        sensitivity = read_csv("results/SENSIBILIDAD_I05.csv")
        references = {
            (row["stage"], row["profile"], row["monsterId"], row["hitzoneId"], row["scenario"]): row
            for row in main if row["package"] == "I05_selected" and row["charge"] == "3"
        }
        protected = {
            "rawFactor_minus_0.10", "rawFactor_plus_0.10",
            "elementOffset_minus_0.10", "elementOffset_plus_0.10",
            "powerShotElement_1.00", "shotUpElement_1.00",
            "C3_level_plus_1", "C3_level_minus_1",
            "motionValues_minus_10pct", "motionValues_plus_10pct",
            "coatingCapacity_10", "coatingCapacity_30",
            "coatingStrength_1.00", "noElementCoatings",
        }
        self.assertEqual(len(sensitivity), 927)
        self.assertEqual(len({row["sensitivityVariant"] for row in sensitivity}), 18)
        for row in sensitivity:
            if row["charge"] != "3" or row["sensitivityVariant"] not in protected:
                continue
            key = (row["stage"], row["profile"], row["monsterId"], row["hitzoneId"], row["scenario"])
            self.assertEqual(float(row["rawTotal60"]), float(references[key]["rawTotal60"]),
                             (row["sensitivityVariant"], key))

        summary = json.loads((ROOT / "results" / "RESUMEN_EVALUACION_I05.json").read_text(encoding="utf-8"))
        overall = {row["sensitivityVariant"]: row for row in summary["sensitivityOverall"]}
        self.assertLess(overall["motionValues_minus_10pct"]["deltaMeanPp"], 0)
        self.assertGreater(overall["motionValues_plus_10pct"]["deltaMeanPp"], 0)
        for field in ("meanPct", "deltaMeanPp", "wins", "losses", "minimumPct", "maximumPct"):
            self.assertEqual(overall["coatingStrength_1.00"][field],
                             overall["noElementCoatings"][field])
        self.assertEqual(overall["C4_direct"]["favorableRows"], 5)

    def test_final_checkpoint_hashes_cover_all_published_outputs(self):
        checkpoint = ROOT / "checkpoints" / "evaluation_stage_family_v7"
        previous = ROOT / "checkpoints" / "evaluation_stage_family_v6"
        manifest = json.loads((checkpoint / "RUN_MANIFEST.json").read_text(encoding="utf-8"))
        previous_manifest = json.loads((previous / "RUN_MANIFEST.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["status"], "completed")
        self.assertEqual(manifest["publicationMode"], "checkpoint_only")
        self.assertEqual(len(manifest["inputHashes"]), 11)
        self.assertEqual(len(manifest["outputHashes"]), 8)
        for relative, expected in manifest["inputHashes"].items():
            path = ROOT.parents[3] / relative
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), expected, relative)

        published = {
            "RESULTADOS_ITERACION_05.csv": ROOT / "RESULTADOS_ITERACION_05.csv",
            "SENSIBILIDAD_I05.csv": ROOT / "results" / "SENSIBILIDAD_I05.csv",
            "SENSIBILIDAD_NO_DISPONIBLE_I05.csv": ROOT / "results" / "SENSIBILIDAD_NO_DISPONIBLE_I05.csv",
            "ANALISIS_RAMAS_I05.csv": ROOT / "results" / "ANALISIS_RAMAS_I05.csv",
            "EXCEPCIONES_CANDIDATAS_I05.csv": ROOT / "results" / "EXCEPCIONES_CANDIDATAS_I05.csv",
            "RESUMEN_EVALUACION_I05.json": ROOT / "results" / "RESUMEN_EVALUACION_I05.json",
            "ANALISIS_POR_RAMA.md": ROOT / "ANALISIS_POR_RAMA.md",
            "ANALISIS_SENSIBILIDAD_V5.md": ROOT / "ANALISIS_SENSIBILIDAD_V5.md",
        }
        output_by_name = {Path(relative).name: expected
                          for relative, expected in manifest["outputHashes"].items()}
        previous_by_name = {Path(relative).name: expected
                            for relative, expected in previous_manifest["outputHashes"].items()}
        self.assertEqual(set(output_by_name), set(published))
        self.assertTrue(any(path.endswith("SENSIBILIDAD_NO_DISPONIBLE_I05.csv")
                            for path in manifest["outputHashes"]))
        for name, expected in output_by_name.items():
            path = checkpoint / name
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), expected, name)
            self.assertEqual(hashlib.sha256(published[name].read_bytes()).hexdigest(), expected, name)
            if name.endswith(".csv"):
                self.assertEqual(expected, previous_by_name[name], name)

        sensitivity_doc = published["ANALISIS_SENSIBILIDAD_V5.md"].read_text(encoding="utf-8")
        self.assertIn("4 cumplen el núcleo de aceptación", sensitivity_doc)
        self.assertNotIn("5 celdas que cumplen el núcleo de aceptación", sensitivity_doc)
        recommendation = (ROOT / "RECOMENDACION_FINAL.md").read_text(encoding="utf-8")
        self.assertIn("Trece de quince perfiles", recommendation)
        self.assertNotIn("Catorce de quince perfiles", recommendation)


class ModelV5Tests(unittest.TestCase):
    def test_scope_precedence_and_stable_identity(self):
        bow = sample_bow()
        config = {
            "rawFactor": 0.70,
            "byFamily": {"Rapid": {"rawFactor": 0.80}},
            "byStage": {"Bajo_rango_proxy": {"rawFactor": 0.90}},
            "byStageFamily": {"Bajo_rango_proxy/Rapid": {"rawFactor": 0.92}},
            "byElement": {"Dragon": {"rawFactor": 0.95}},
            "byProfile": {"Rapid/Dragon": {"rawFactor": 1.00}},
            "byBranch": {"2": {"rawFactor": 1.10}},
            "byUpgradeLevel": {"3": {"rawFactor": 1.20}},
            "byWeaponId": {"10": {"rawFactor": 1.30}},
            "weaponOverrides": {"10": {"rawFactor": 1.40, "charge3Type": "Spread"}},
        }
        original = copy.deepcopy(config)
        resolved = v5._resolved_config(config, bow)
        self.assertEqual(resolved["rawFactor"], 1.40)
        self.assertEqual(v5._identity(bow)["stageFamily"], "Bajo_rango_proxy/Rapid")
        self.assertEqual(v5._resolved_config({
            "rawFactor": 0.70,
            "byStage": {"Bajo_rango_proxy": {"rawFactor": 0.90}},
            "byStageFamily": {"Bajo_rango_proxy/Rapid": {"rawFactor": 0.95}},
            "byElement": {"Dragon": {"rawFactor": 1.00}},
        }, bow)["rawFactor"], 1.00)
        transformed = v5._variant_weapon(bow, "rebalance", config)
        self.assertEqual(transformed["carga3_tipo"], "Spread")
        self.assertEqual(v5._resolved_config(config, transformed)["rawFactor"], 1.40)
        self.assertEqual(v5._identity(transformed)["family"], "Rapid")
        self.assertEqual(config, original)

    def test_additive_stats_affinity_slots_and_original_parity(self):
        bow = sample_bow()
        config = {
            "rawFactor": 1.0, "rawDelta": 10, "rawAdditive": 5,
            "elementOffset": 0.0, "elementValueDelta": 2,
            "elementFactorMultiplier": 1.10, "elementAdditive": 3,
            "affinityDelta": 10, "slotsDelta": 1,
        }
        original = v5._variant_weapon(bow, "original", config)
        rebalance = v5._variant_weapon(bow, "rebalance", config)
        self.assertEqual(original["raw"], 300)
        self.assertEqual(original["elemento_valor"], 32)
        self.assertEqual(original["afinidad"], -30)
        self.assertEqual(rebalance["raw"], 315)
        self.assertEqual(rebalance["elemento_valor"], 58)
        self.assertEqual(rebalance["afinidad"], -20)
        self.assertEqual(rebalance["slots"], 2)

    def test_branch_override_does_not_modify_raw_reference(self):
        raw = sample_bow(elemento="Ninguno", elemento_valor=0, elemento_valor_final=0,
                         id_nivel=99)
        config = {"byBranch": {"2": {"rawFactor": 2.0, "rawAdditive": 100}}}
        result = v5._variant_weapon(raw, "rebalance", config)
        self.assertEqual(result["raw"], 300)
        self.assertEqual(result["rebalanceClass"], "raw")

    def test_raw_reference_ignores_charge_multipliers_unless_opted_in(self):
        raw = sample_bow(elemento="Ninguno", elemento_valor=0, elemento_valor_final=0)
        config = {"chargeRawMultipliers": {"3": 2.0}, "powerShotRawMultiplier": 2.0}
        weapon = v5._variant_weapon(raw, "rebalance", config)
        effects = v5.base._derive_effects([], {}, [])
        zone = {"id_hitzona": 1, "id_monstruo": 1, "estado_tabla": "A",
                "nombre_parte_es": "Prueba", "disparo": 50, "wex_disparo": 0}
        attack = {"charge": 3, "shotType": "Rapid", "shotLevel": 4, "mvs": [10],
                  "powerShot": True, "valorExtra": False, "label": "Prueba"}
        protected = v5._calc_attack_hits(attack, weapon, effects, [1], {1: zone}, {},
                                         "none", "rebalance", config)
        opted_in = v5._calc_attack_hits(
            attack, weapon, effects, [1], {1: zone}, {}, "none", "rebalance",
            {**config, "allowRawReferenceChanges": True},
        )
        self.assertEqual(protected["chargeRawMultiplier"], 1.5)
        self.assertEqual(opted_in["chargeRawMultiplier"], 6.0)
        self.assertGreater(opted_in["raw"], protected["raw"])

    def test_raw_reference_ignores_v5_charge_and_motion_overrides(self):
        raw = sample_bow(elemento="Ninguno", elemento_valor=0, elemento_valor_final=0)
        config = {
            "chargeTypes": {"3": "Spread", "4": "Pierce"},
            "chargeLevels": {"3": 5},
            "motionValuesByCharge": {"3": [1, 2], "4": [3]},
            "retypeC4": True,
        }
        for charge in (3, 4):
            with self.subTest(charge=charge):
                inherited = v5.base._shot_record(raw, charge, "rebalance", config)
                protected = v5._shot_record(raw, charge, "rebalance", config)
                self.assertEqual(protected, inherited)

    def test_invalid_motion_values_are_rejected(self):
        with self.assertRaises(ValueError):
            v5._shot_record(sample_bow(), 3, "rebalance",
                            {"motionValuesByCharge": {"3": [10, 0]}})

    def test_charge_and_motion_value_overrides(self):
        bow = sample_bow()
        config = {
            "chargeTypes": {"4": "Pierce"},
            "chargeLevels": {"3": 5},
            "motionValuesByTypeLevel": {"Rapid:5": [10, 8, 6]},
            "motionValuesByCharge": {"4": [3, 3, 3, 3]},
        }
        third = v5._shot_record(bow, 3, "rebalance", config)
        fourth = v5._shot_record(bow, 4, "rebalance", config)
        self.assertEqual((third["shotType"], third["shotLevel"], third["mvs"]),
                         ("Rapid", 5, [10, 8, 6]))
        self.assertEqual((fourth["shotType"], fourth["shotLevel"], fourth["mvs"]),
                         ("Pierce", 5, [3, 3, 3, 3]))

    @unittest.skipUnless(WEAPON_DB.exists() and GEAR_DB.exists(), "Requiere bases locales de auditoría")
    def test_original_damage_matches_v4_for_all_weapon_classes(self):
        catalogs = v5.load_catalogs(WEAPON_DB, GEAR_DB)
        connection = sqlite3.connect(WEAPON_DB.resolve().as_uri() + "?mode=ro", uri=True)
        try:
            selected = []
            for label, predicate in (
                ("elemental", "elemento in ('Fuego','Agua','Hielo','Trueno','Dragon','Dragón')"),
                ("raw", "elemento in ('Ninguno','None')"),
                ("heavy", "carga3_tipo='Heavy'"),
                ("blast", "elemento in ('Explosión','Explosion')"),
            ):
                row = connection.execute(f"select id_nivel from arcos_niveles where {predicate} limit 1").fetchone()
                if row:
                    selected.append((label, row[0]))
        finally:
            connection.close()
        zone = next(row for row in catalogs["hitzones"] if row["id_monstruo"] == 40 and row["estado_tabla"] == "A")
        config = {"rawFactor": 1.0, "byBranch": {"1": {"rawAdditive": 100}},
                  "chargeTypes": {"4": "Pierce"}, "affinityDelta": 10}
        for label, bow_id in selected:
            with self.subTest(weaponClass=label):
                request = {"bowLevelId": bow_id, "monsterId": 40, "defaultHitzoneId": zone["id_hitzona"],
                           "state": "A", "charge": 3, "combo": "power", "coating": "none",
                           "shotsPerTest": 10}
                old = v5.base.simulate(request, catalogs, config)
                new = v5.simulate(request, catalogs, config)
                self.assertEqual(new["original"]["testDamage"], old["original"]["testDamage"])
                self.assertEqual(new["original"]["comboDamage"], old["original"]["comboDamage"])


if __name__ == "__main__":
    unittest.main()
