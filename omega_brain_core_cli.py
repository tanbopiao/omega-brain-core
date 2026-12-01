# -*- coding: utf-8 -*-
"""Ω-Brain-Core 巡检器 CLI：self 自检 + demo 演示。"""

import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from omega_inspector import OmegaInspector  # noqa: E402


def cmd_self():
    """6 项自检断言，全过返回 0。"""
    insp = OmegaInspector()
    cfg = {"node": {"name": "self", "role": "inspector"},
           "schedule": {"timezone": "Asia/Shanghai"}}
    # 1. 配置合法
    assert insp.check_config(cfg) == [], "A1 配置校验失败"
    # 2. 非法 role 被识破
    bad = {"node": {"name": "x", "role": "hacker"}, "schedule": {"timezone": "UTC"}}
    assert any("node.role" in p for p in insp.check_config(bad)), "A2 非法 role 未识破"
    # 3. 留痕缺失被识破
    tmp = tempfile.mkdtemp()
    try:
        try:
            insp.check_release_trail(tmp)
            raise AssertionError("A3 空目录留痕未识破")
        except Exception as exc:
            assert type(exc).__name__ == "TrailError", "A3 异常类型不符"
        # 4. 留痕齐全通过
        for part in ("backup", "dual_verify", "receipt"):
            with open(os.path.join(tmp, part + ".json"), "w", encoding="utf-8") as fh:
                json.dump({}, fh)
        assert insp.check_release_trail(tmp)["ok"], "A4 齐全留痕未通过"
        # 5. 封印-校验往返
        report = insp.run(cfg=cfg, trail_dir=tmp)
        assert report["ok"], "A5 巡检报告不应为失败"
        insp.seal(b"self-key")
        assert insp.verify(b"self-key"), "A5 封印往返失败"
        # 6. 篡改现形
        report["ok"] = False
        try:
            insp.verify(b"self-key")
            raise AssertionError("A6 篡改未现形")
        except Exception as exc:
            assert type(exc).__name__ == "TamperError", "A6 异常类型不符"
    finally:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)
    print("self 6/6 ok")
    return 0


def cmd_demo():
    insp = OmegaInspector()
    cfg = {"node": {"name": "demo-node", "role": "executor"},
           "schedule": {"timezone": "Asia/Shanghai"}}
    tmp = tempfile.mkdtemp()
    try:
        for part in ("backup", "dual_verify", "receipt"):
            with open(os.path.join(tmp, part + ".json"), "w", encoding="utf-8") as fh:
                json.dump({"part": part}, fh)
        report = insp.run(cfg=cfg, trail_dir=tmp, watch_dir=tmp, max_files=10)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        insp.seal(b"demo-key")
        print("sealed:", insp.verify(b"demo-key"))
    finally:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)
    return 0


def main():
    if len(sys.argv) < 2:
        print("usage: %s {self|demo}" % sys.argv[0])
        return 2
    if sys.argv[1] == "self":
        return cmd_self()
    if sys.argv[1] == "demo":
        return cmd_demo()
    print("unknown command: %s" % sys.argv[1])
    return 2


if __name__ == "__main__":
    sys.exit(main())
