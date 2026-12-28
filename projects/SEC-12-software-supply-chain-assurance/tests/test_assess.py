import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from assess import AssessmentError, assess, load_json, validate_sbom, extract_vulnerabilities

class Sec12Tests(unittest.TestCase):
    def setUp(self):
        self.sbom = {"bomFormat": "CycloneDX", "specVersion": "1.6", "components": [
            {"type": "library", "name": "demo-lib", "version": "1.2.3",
             "purl": "pkg:pypi/demo-lib@1.2.3"}]}
        self.trivy = {"Results": [{"Target": "demo-image", "Vulnerabilities": [
            {"VulnerabilityID": "CVE-2026-0001", "Severity": "HIGH",
             "PkgName": "demo-lib", "InstalledVersion": "1.2.3", "FixedVersion": "1.2.4"},
            {"VulnerabilityID": "CVE-2026-0002", "Severity": "LOW", "PkgName": "other"}]}]}

    def test_valid_sbom_inventory(self):
        self.assertEqual(len(validate_sbom(self.sbom)), 1)

    def test_rejects_wrong_format(self):
        with self.assertRaises(AssessmentError):
            validate_sbom({"bomFormat": "SPDX", "specVersion": "1.6"})

    def test_rejects_unsupported_spec(self):
        with self.assertRaises(AssessmentError):
            validate_sbom({"bomFormat": "CycloneDX", "specVersion": "9.9"})

    def test_rejects_duplicate_component(self):
        item = dict(self.sbom["components"][0])
        with self.assertRaises(AssessmentError):
            validate_sbom({**self.sbom, "components": self.sbom["components"] + [item]})

    def test_rejects_empty_component_inventory(self):
        with self.assertRaises(AssessmentError):
            validate_sbom({**self.sbom, "components": []})

    def test_rejects_incomplete_component(self):
        with self.assertRaises(AssessmentError):
            validate_sbom({**self.sbom, "components": [{"name": "missing-version"}]})

    def test_extracts_findings_and_severity(self):
        findings = extract_vulnerabilities(self.trivy)
        self.assertEqual(len(findings), 2)
        self.assertEqual(findings[0]["severity"], "HIGH")

    def test_high_threshold_fails_on_high_and_critical(self):
        result = assess(self.sbom, self.trivy, "a" * 64, "b" * 64, "HIGH")
        self.assertEqual(result["policy"]["decision"], "fail")
        self.assertEqual(result["policy"]["blocking_findings"], 1)

    def test_critical_threshold_passes_high(self):
        result = assess(self.sbom, self.trivy, "a" * 64, "b" * 64, "CRITICAL")
        self.assertEqual(result["policy"]["decision"], "pass")

    def test_unknown_severity_fails_closed(self):
        report = {"Results": [{"Vulnerabilities": [{"VulnerabilityID": "CVE-UNKNOWN", "Severity": "NOT_A_LEVEL"}]}]}
        result = assess(self.sbom, report, "a" * 64, "b" * 64, "CRITICAL")
        self.assertEqual(result["policy"]["decision"], "fail")
        self.assertEqual(result["vulnerability_summary"]["by_severity"]["UNKNOWN"], 1)

    def test_input_hashes_are_preserved(self):
        result = assess(self.sbom, self.trivy, "a" * 64, "b" * 64)
        self.assertEqual(result["evidence"]["sbom_sha256"], "a" * 64)
        self.assertEqual(result["evidence"]["trivy_report_sha256"], "b" * 64)

    def test_load_json_rejects_oversized_input_before_read(self):
        from assess import MAX_INPUT_BYTES
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "large.json"
            with path.open("wb") as stream:
                stream.truncate(MAX_INPUT_BYTES + 1)
            with self.assertRaises(AssessmentError):
                load_json(path)

    def test_load_json_rejects_non_object(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "array.json"
            path.write_text("[]", encoding="utf-8")
            with self.assertRaises(AssessmentError):
                load_json(path)

if __name__ == "__main__":
    unittest.main()
