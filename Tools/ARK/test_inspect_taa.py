"""Synthetic fixtures corresponding to Luma UE log messages."""

import unittest

from inspect_taa import summarize


class TestDetection(unittest.TestCase):
    def test_candidate_is_not_a_confirmed_pass(self):
        report = summarize([
            "12:04:36 [INFO] UE4: Detected UE4 TAA shader Candidate. Hash: 0x0011aabb",
            "UE4: Detected UE4 TAA shader Candidate. Hash: 0x0011AABB",
        ])
        self.assertEqual(report["status"], "candidate_only")
        self.assertEqual(report["candidate_hashes"], ["0x0011AABB"])
        self.assertEqual(report["detected_hashes"], [])

    def test_detection_keeps_candidate_and_detected_hashes_separate(self):
        report = summarize([
            "UE: Engine 4.5.1 (40501), source: test",
            "UE4: Detected UE4 TAA. Hash: 0x1234ABCD",
            "UE4: Detected UE4 TAA shader Candidate. Hash: 0x00000012",
        ])
        self.assertEqual(report, {
            "status": "taa_detected",
            "reported_engine_versions": ["4.5.1"],
            "candidate_hashes": ["0x00000012"],
            "detected_hashes": ["0x1234ABCD"],
        })

    def test_partial_and_unrelated_messages_are_inconclusive(self):
        for line in ("", "UE4 TAA Shader detection for shader 0xABCDEF12 failed",
                     "UE4: Detected UE4 TAA. Hash: 0x123",
                     "UE4: Detected UE4 TAA. Hash: 0x123456789",
                     "Loaded C:/Users/example/private.ini"):
            with self.subTest(line=line):
                report = summarize([line])
                self.assertEqual(report["status"], "no_detection_marker")
                self.assertNotIn("private.ini", str(report))


if __name__ == "__main__":
    unittest.main()
