# -*- coding: utf-8 -*-
"""omega_inspector 单元测试（stdlib only）。"""

import json
import os
import shutil
import tempfile
import unittest

from omega_inspector import (
    ConfigError,
    OmegaInspector,
    TamperError,
    TrailError,
    WatermarkError,
    parse_simple_yaml,
)

VALID_CFG = {
    "node": {"name": "n1", "role": "executor"},
    "schedule": {"timezone": "Asia/Shanghai"},
}


def write_trail(base, parts):
    os.makedirs(base, exist_ok=True)
    for part in parts:
        with open(os.path.join(base, part + ".json"), "w", encoding="utf-8") as fh:
            json.dump({"part": part}, fh)
    return base


class ParseSimpleYamlTest(unittest.TestCase):
    def test_two_level(self):
        text = '# comment\nnode:\n  name: "n1"\n  role: executor\nschedule:\n  timezone: Asia/Shanghai\n'
        cfg = parse_simple_yaml(text)
        self.assertEqual(cfg["node"]["name"], "n1")
        self.assertEqual(cfg["node"]["role"], "executor")
        self.assertEqual(cfg["schedule"]["timezone"], "Asia/Shanghai")

    def test_bool_coerce(self):
        text = "release:\n  backup_before_change: true\n  audit_trail: false\n"
        cfg = parse_simple_yaml(text)
        self.assertIs(cfg["release"]["backup_before_change"], True)
        self.assertIs(cfg["release"]["audit_trail"], False)

    def test_bad_top_line(self):
        with self.assertRaises(ConfigError):
            parse_simple_yaml("just a word")

    def test_child_before_parent(self):
        with self.assertRaises(ConfigError):
            parse_simple_yaml("  name: x\n")


class ConfigCheckTest(unittest.TestCase):
    def setUp(self):
        self.insp = OmegaInspector()

    def test_valid(self):
        self.assertEqual(self.insp.check_config(VALID_CFG), [])

    def test_missing_node(self):
        with self.assertRaises(ConfigError):
            self.insp.check_config({"schedule": {"timezone": "UTC"}})

    def test_missing_name(self):
        problems = self.insp.check_config(
            {"node": {"role": "executor"}, "schedule": {"timezone": "UTC"}})
        self.assertTrue(any("node.name" in p for p in problems))

    def test_bad_role(self):
        problems = self.insp.check_config(
            {"node": {"name": "n", "role": "hacker"}, "schedule": {"timezone": "UTC"}})
        self.assertTrue(any("node.role" in p for p in problems))

    def test_missing_timezone(self):
        problems = self.insp.check_config({"node": {"name": "n", "role": "executor"}})
        self.assertTrue(any("timezone" in p for p in problems))

    def test_load_config_real_sample(self):
        sample = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "config", "example.settings.yaml")
        cfg = OmegaInspector().load_config(sample)
        self.assertEqual(cfg["node"]["role"], "executor")


class TrailCheckTest(unittest.TestCase):
    def setUp(self):
        self.insp = OmegaInspector()
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_full_trail(self):
        base = write_trail(os.path.join(self.tmp, "t1"), ["backup", "dual_verify", "receipt"])
        result = self.insp.check_release_trail(base)
        self.assertTrue(result["ok"])

    def test_missing_backup(self):
        base = write_trail(os.path.join(self.tmp, "t2"), ["dual_verify", "receipt"])
        with self.assertRaises(TrailError):
            self.insp.check_release_trail(base)

    def test_missing_receipt(self):
        base = write_trail(os.path.join(self.tmp, "t3"), ["backup", "dual_verify"])
        with self.assertRaises(TrailError):
            self.insp.check_release_trail(base)

    def test_corrupt_json(self):
        base = write_trail(os.path.join(self.tmp, "t4"), ["backup", "dual_verify", "receipt"])
        with open(os.path.join(base, "receipt.json"), "w", encoding="utf-8") as fh:
            fh.write("{not json")
        with self.assertRaises(TrailError):
            self.insp.check_release_trail(base)

    def test_no_dir(self):
        with self.assertRaises(TrailError):
            self.insp.check_release_trail(os.path.join(self.tmp, "nope"))


class WatermarkCheckTest(unittest.TestCase):
    def setUp(self):
        self.insp = OmegaInspector()
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_under_limit(self):
        result = self.insp.check_watermark(self.tmp, max_files=5)
        self.assertTrue(result["ok"])

    def test_over_limit(self):
        for i in range(3):
            with open(os.path.join(self.tmp, "f%d" % i), "w") as fh:
                fh.write("x")
        with self.assertRaises(WatermarkError):
            self.insp.check_watermark(self.tmp, max_files=2)

    def test_hidden_files_not_counted(self):
        with open(os.path.join(self.tmp, ".hidden"), "w") as fh:
            fh.write("x")
        result = self.insp.check_watermark(self.tmp, max_files=0)
        self.assertEqual(result["files"], 0)

    def test_no_dir(self):
        with self.assertRaises(WatermarkError):
            self.insp.check_watermark(os.path.join(self.tmp, "nope"), 1)


class RunSealVerifyTest(unittest.TestCase):
    def setUp(self):
        self.insp = OmegaInspector()
        self.tmp = tempfile.mkdtemp()
        self.trail = write_trail(os.path.join(self.tmp, "trail"),
                                 ["backup", "dual_verify", "receipt"])

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_run_report_ok(self):
        report = self.insp.run(cfg=VALID_CFG, trail_dir=self.trail,
                               watch_dir=self.tmp, max_files=10)
        self.assertTrue(report["ok"])
        self.assertTrue(report["trail"]["ok"])

    def test_run_report_config_fail(self):
        bad = {"node": {"name": "n", "role": "bad"}, "schedule": {"timezone": "UTC"}}
        report = self.insp.run(cfg=bad)
        self.assertFalse(report["ok"])

    def test_seal_verify_roundtrip(self):
        self.insp.run(cfg=VALID_CFG)
        self.insp.seal(b"key-1")
        self.assertTrue(self.insp.verify(b"key-1"))

    def test_tamper_detected(self):
        self.insp.run(cfg=VALID_CFG)
        self.insp.seal(b"key-1")
        self.insp._report["ok"] = False
        with self.assertRaises(TamperError):
            self.insp.verify(b"key-1")

    def test_seal_without_report(self):
        insp = OmegaInspector()
        with self.assertRaises(Exception):
            insp.seal(b"k")

    def test_verify_without_seal(self):
        self.insp.run(cfg=VALID_CFG)
        with self.assertRaises(Exception):
            self.insp.verify(b"k")

    def test_safe_mode_flag(self):
        insp = OmegaInspector(safe_mode=True)
        self.assertTrue(insp.safe_mode)


if __name__ == "__main__":
    unittest.main()
