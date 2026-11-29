from __future__ import annotations

import csv
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parents[2]


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


generator = load_module("i06_generator_tests", ROOT / "scripts" / "generate_i06_templates.py")
auditor = load_module("i06_auditor_tests", ROOT / "scripts" / "audit_iteration_05_i06.py")
importer = load_module("i06_importer_tests", ROOT / "scripts" / "import_observaciones_i06.py")


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


class Iteration06Tests(unittest.TestCase):
    def test_all_requested_deliverables_exist(self) -> None:
        names = [
            "AUDITORIA_I05.md", "CASOS_PRUEBA_RECOMP_I06.csv",
            "REGISTRO_OBSERVACIONES_RECOMP.csv", "RESULTADOS_PRUEBAS_RECOMP_I06.csv",
            "MATRIZ_EQUIVALENCIA_BUILDS_I06.csv", "COMPARACIONES_ARMA_AISLADA_I06.csv",
            "COMPARACIONES_BUILDS_EQUIVALENTES_I06.csv", "COMPARACIONES_BUILDS_PRACTICAS_I06.csv",
            "RECETAS_VERIFICADAS_I06.csv", "PROGRESION_FABRICACION_I06.csv",
            "EXPOSICION_MONSTRUOS_I06.csv", "INGESTA_OBSERVACIONES_I06.md",
            "RESULTADOS_CALIBRACION_MODELO_I06.csv", "VALIDACION_RESULTADOS_I06.md",
            "LIMITACIONES_Y_BLOQUEOS_I06.md", "RECOMENDACION_FINAL.md",
            "CONTINUIDAD_EJECUCION.md",
        ]
        for name in names:
            self.assertTrue((ROOT / name).is_file(), name)

    def test_i05_audit_recalculates_and_hashes(self) -> None:
        data = auditor.audit()
        self.assertEqual((data["inputHashesOk"], data["inputHashesTotal"]), (11, 11))
        self.assertEqual((data["outputHashesOk"], data["outputHashesTotal"]), (8, 8))
        self.assertEqual(data["publishedCsvIdentical"], 5)
        self.assertEqual(data["profilesWithoutLosses"], 13)
        self.assertEqual(data["profilesWithLosses"], "Spread/Fuego y Spread/Hielo")
        self.assertEqual(data["favorableRows"], 55)
        self.assertEqual(data["routeUnfavorableRows"], 3)
        self.assertEqual(data["neutralRows"], 6)
        self.assertEqual(data["neutralWins"], 1)
        self.assertEqual(data["neutralLosses"], 5)
        self.assertTrue(all(row["status"] == "OK" for row in data["countChecks"]))
        report = auditor.build_report(data)
        self.assertEqual(report, (ROOT / "AUDITORIA_I05.md").read_text(encoding="utf-8"))

    def test_generator_is_reproducible(self) -> None:
        outputs = generator.generate()
        self.assertEqual(len(outputs), 18)
        for name, content in outputs.items():
            self.assertEqual(content, (ROOT / name).read_text(encoding="utf-8"), name)

    def test_runtime_cases_are_not_executed(self) -> None:
        cases = read_csv(ROOT / "CASOS_PRUEBA_RECOMP_I06.csv")
        results = read_csv(ROOT / "RESULTADOS_PRUEBAS_RECOMP_I06.csv")
        self.assertEqual(len(cases), 55)
        self.assertEqual(len(results), len(cases))
        self.assertEqual({row["status"] for row in cases}, {"not_tested"})
        self.assertEqual({row["status"] for row in results}, {"not_tested"})
        self.assertEqual({row["repetitionsExecuted"] for row in results}, {"0"})
        self.assertTrue(all(not row["observedTotal"] for row in cases))
        self.assertTrue(all(not row["evidencePath"] for row in cases))
        self.assertEqual(len({row["testId"] for row in cases}), len(cases))
        c4 = [row for row in cases if row["testId"] in {"I06-C4A", "I06-C4B"}]
        self.assertEqual(len(c4), 2)
        self.assertTrue(c4[1]["c4RetypeHypothesis"])

    def test_full_skill_vector_equivalence_is_strict(self) -> None:
        left = {"activeSkills": [
            {"treeId": 1, "threshold": 3, "points": 5, "name": "A"},
            {"treeId": 2, "threshold": 2, "points": 4, "name": "B"},
        ]}
        same_levels = {"activeSkills": [
            {"treeId": 2, "threshold": 2, "points": 8, "name": "B"},
            {"treeId": 1, "threshold": 3, "points": 9, "name": "A"},
        ]}
        extra_skill = {"activeSkills": left["activeSkills"] + [
            {"treeId": 3, "threshold": 1, "points": 3, "name": "C"},
        ]}
        self.assertEqual(generator.active_signature(left), generator.active_signature(same_levels))
        self.assertNotEqual(generator.active_signature(left), generator.active_signature(extra_skill))
        matrix = read_csv(ROOT / "MATRIZ_EQUIVALENCIA_BUILDS_I06.csv")
        self.assertEqual(len(matrix), 29)
        self.assertEqual(sum(row["fullVectorEquivalent"] == "True" for row in matrix), 0)
        self.assertEqual({row["equivalenceStatusI06"] for row in matrix}, {"not_equivalent"})
        self.assertEqual({row["noEquivalentBuildAvailableClaimed"] for row in matrix}, {"False"})

    def test_three_comparison_scenarios_are_separate(self) -> None:
        isolated = read_csv(ROOT / "COMPARACIONES_ARMA_AISLADA_I06.csv")
        equivalent = read_csv(ROOT / "COMPARACIONES_BUILDS_EQUIVALENTES_I06.csv")
        practical = read_csv(ROOT / "COMPARACIONES_BUILDS_PRACTICAS_I06.csv")
        self.assertEqual([len(row) for row in (isolated, equivalent, practical)], [29, 29, 29])
        self.assertEqual({row["comparisonType"] for row in isolated}, {"weapon_isolated"})
        self.assertEqual({row["comparisonType"] for row in equivalent}, {"equivalent_builds"})
        self.assertEqual({row["comparisonType"] for row in practical}, {"best_practical_builds"})
        self.assertEqual({row["status"] for row in isolated + equivalent + practical}, {"not_tested"})
        self.assertEqual({row["coating"] for row in isolated}, {"none"})
        self.assertTrue(all(row["optimalityProven"] == "False" for row in practical))

    def test_recipes_and_progression_remain_unverified(self) -> None:
        recipes = read_csv(ROOT / "RECETAS_VERIFICADAS_I06.csv")
        progression = read_csv(ROOT / "PROGRESION_FABRICACION_I06.csv")
        self.assertEqual(len(recipes), 20)
        self.assertEqual(len(progression), 20)
        self.assertEqual({row["verifiedMhgu"] for row in recipes}, {"False"})
        self.assertEqual({row["mhguRecipeStatus"] for row in recipes}, {"unknown"})
        self.assertEqual({row["reachableDuringProgression"] for row in progression}, {"unknown"})
        for row in recipes:
            for field in ("kiranicoMaterialsCandidateJson", "mhxxMaterialsCandidateJson"):
                for material in json.loads(row[field]):
                    self.assertNotIn(material["materialNameEn"], {"", "unknown"})

    def test_exposure_and_predeclaration_are_prospective(self) -> None:
        exposure = read_csv(ROOT / "EXPOSICION_MONSTRUOS_I06.csv")
        self.assertEqual(len(exposure), 130)
        candidates = [row for row in exposure if row["newUnexposedFavorableCandidate"] == "True"]
        self.assertEqual(len(candidates), 7)
        priority = [int(row["monsterId"]) for row in exposure if row["predeclaredPriorityCandidate"] == "True"]
        self.assertEqual(priority, [72, 105])
        document = json.loads((ROOT / "PREDECLARACION_VALIDACION_I06.json").read_text(encoding="utf-8"))
        self.assertEqual(document["status"], "predeclared_not_executed")
        self.assertEqual(document["currentValidationStatus"], "no_independent_favorable_result_executed")
        self.assertEqual([row["monsterId"] for row in document["candidates"]], [72, 105])
        self.assertEqual([row["hitzoneId"] for row in document["candidates"]], [338, 785])
        claimed_hash = document.pop("planSha256")
        self.assertEqual(claimed_hash, generator.canonical_hash(document))
        self.assertFalse(document["executionRule"]["parameterTuningAllowed"])

    def test_import_valid_invalid_and_not_tested_rows(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            temp = Path(temporary)
            evidence = temp / "capture.png"
            evidence.write_bytes(b"test evidence")
            input_path = temp / "observations.csv"
            output_dir = temp / "out"
            base = {
                "observationId": "OBS-001", "testId": "I06-R01",
                "observationGranularity": "impact", "repetition": "1", "releaseIndex": "1",
                "impactIndex": "1", "impactCount": "1", "releasesRepresented": "1",
                "observedAtUtc": "2026-11-28T12:00:00+00:00", "recompVersion": "MHGU-test",
                "recompBuildHash": "build-test", "platform": "PC", "region": "EU",
                "gameUnmodified": "true", "bowLevelId": "214", "bowName": "Bala de gran Kelbi",
                "branchId": "9", "upgradeLevel": "4", "displayedRaw": "310",
                "displayedElement": "0", "affinity": "0", "buildId": "BUILD-1",
                "armorIdsJson": "{}", "charmId": "", "jewelsJson": "[]", "activeSkillsJson": "[]",
                "skillsVerified": "true", "monsterId": "65", "monster": "Khezu",
                "hitzoneId": "240", "part": "Cabeza", "monsterState": "A", "charge": "3",
                "shotType": "Rapid", "shotLevel": "4", "powerShot": "false", "coating": "none",
                "coatingCapacityBefore": "", "distance": "critical", "attackKind": "single_shot",
                "predictionId": "PRED-1", "predictionSource": "sealed-model",
                "predictionConfigSha256": "a" * 64, "predictedPhysical": "100",
                "predictedElemental": "0", "predictedTotal": "100", "observedPhysical": "101",
                "observedElemental": "0", "observedTotal": "101", "evidencePath": "capture.png",
                "observationStatus": "valid", "notes": "",
            }
            mismatch = {**base, "observationId": "OBS-002", "observedPhysical": "90",
                        "observedTotal": "90", "coating": "power1", "coatingCapacityBefore": "20"}
            invalid = {**base, "observationId": "OBS-003", "skillsVerified": "false"}
            skipped = {"observationId": "OBS-004", "observationStatus": "not_tested"}
            with input_path.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=generator.OBSERVATION_FIELDS, lineterminator="\n")
                writer.writeheader()
                writer.writerows([base, mismatch, invalid, skipped])
            summary = importer.process(input_path, output_dir, 1.0, 1.0)
            self.assertEqual((summary["validRows"], summary["invalidRows"], summary["skippedNotTestedRows"]), (2, 1, 1))
            self.assertFalse(summary["modelModified"])
            self.assertFalse(summary["parametersModified"])
            validated = read_csv(output_dir / "OBSERVACIONES_VALIDADAS.csv")
            self.assertEqual(validated[0]["totalMatchStatus"], "match_within_tolerance")
            self.assertEqual(validated[1]["totalMatchStatus"], "mismatch")
            self.assertEqual(validated[2]["importStatus"], "invalid")
            self.assertEqual(validated[3]["importStatus"], "skipped_not_tested")
            self.assertTrue((output_dir / "ERROR_POR_COMPONENTE.csv").is_file())
            self.assertTrue((output_dir / "ERROR_POR_CARGA.csv").is_file())
            self.assertTrue((output_dir / "ERROR_POR_ARMA.csv").is_file())
            self.assertTrue((output_dir / "ERROR_POR_RECUBRIMIENTO.csv").is_file())
            with self.assertRaises(FileExistsError):
                importer.process(input_path, output_dir, 1.0, 1.0)

    def test_import_rejects_missing_columns_and_zero_prediction_is_explicit(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            temp = Path(temporary)
            bad = temp / "bad.csv"
            bad.write_text("observationId,testId\n1,2\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Columnas obligatorias ausentes"):
                importer.process(bad, temp / "out", 1.0, 1.0)
        status, difference, percent = importer.match_status(0.0, 2.0, 1.0, 1.0)
        self.assertEqual(status, "prediction_zero")
        self.assertEqual(difference, 2.0)
        self.assertIsNone(percent)


if __name__ == "__main__":
    unittest.main()
