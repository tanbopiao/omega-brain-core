# -*- coding: utf-8 -*-
"""examples/demo.py：Ω-Brain-Core 巡检器演示。"""

import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from omega_inspector import OmegaInspector  # noqa: E402


def main():
    insp = OmegaInspector()
    cfg = {"node": {"name": "example-node", "role": "executor"},
           "schedule": {"timezone": "Asia/Shanghai"}}
    tmp = tempfile.mkdtemp()
    try:
        for part in ("backup", "dual_verify", "receipt"):
            with open(os.path.join(tmp, part + ".json"), "w", encoding="utf-8") as fh:
                json.dump({"part": part}, fh)
        report = insp.run(cfg=cfg, trail_dir=tmp, watch_dir=tmp, max_files=10)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        insp.seal(b"example-key")
        print("sealed & verified:", insp.verify(b"example-key"))
    finally:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
