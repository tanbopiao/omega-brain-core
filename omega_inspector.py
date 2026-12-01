# -*- coding: utf-8 -*-
"""Ω-Brain-Core 巡检与守护工具（工程执行层，MIT）。

README 承诺的「巡检与守护工具」的可执行实现：
节点配置校验（config）、发布留痕校验（trail）、水位守卫（watermark），
全程只读，safe_mode 下拒绝任何写操作；seal/verify 提供巡检报告的篡改现形。

不包含元极恒一内核基线：收敛仲裁、鉴权与真值逻辑由私有受控基线承担，
本工具只做工程执行层的结构与留痕检查。
"""

import hashlib
import hmac
import json
import os


class InspectorError(Exception):
    """巡检器基础异常。"""


class ConfigError(InspectorError):
    """节点配置不符合执行层结构约定。"""


class TrailError(InspectorError):
    """发布流水线留痕不完整（改前备份/双端验收/留痕回执）。"""


class WatermarkError(InspectorError):
    """水位越限。"""


class TamperError(InspectorError):
    """封印校验失败：巡检报告在 seal 之后被改动。"""


ROLES = ("executor", "gateway", "inspector")
TRAIL_PARTS = ("backup", "dual_verify", "receipt")


def parse_simple_yaml(text):
    """解析两层缩进的 YAML 子集：顶层键 -> 子键 -> 值。

    支持 # 注释、键值行、引号剥离；不支持的语法直接报 ConfigError，
    不静默吞掉——巡检器宁可误报也不漏报。
    """
    result = {}
    current = None
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        stripped = line.strip()
        indent = len(line) - len(line.lstrip(" "))
        if indent == 0:
            if stripped.endswith(":"):
                current = stripped[:-1].strip()
                result.setdefault(current, {})
            elif ":" in stripped:
                key, _, value = stripped.partition(":")
                result[key.strip()] = _coerce(value.strip())
                current = None
            else:
                raise ConfigError("无法解析的顶层行: %r" % raw)
        else:
            if current is None:
                raise ConfigError("子键出现在顶层键之前: %r" % raw)
            if ":" not in stripped:
                raise ConfigError("无法解析的子键行: %r" % raw)
            key, _, value = stripped.partition(":")
            result[current][key.strip()] = _coerce(value.strip())
    return result


def _coerce(value):
    if value.startswith(('"', "'")) and value.endswith(value[0]) and len(value) >= 2:
        return value[1:-1]
    if value in ("true", "True"):
        return True
    if value in ("false", "False"):
        return False
    return value


class OmegaInspector:
    """工程执行层巡检器：配置、留痕、水位三查 + 报告封印。"""

    def __init__(self, safe_mode=True):
        self.safe_mode = safe_mode
        self._report = None
        self._seal = None

    # ---- 一查：节点配置 ----
    def check_config(self, cfg):
        problems = []
        node = cfg.get("node")
        if not isinstance(node, dict):
            raise ConfigError("缺少 node 段")
        if not node.get("name"):
            problems.append("node.name 未填写")
        if node.get("role") not in ROLES:
            problems.append("node.role 必须是 %s 之一" % "|".join(ROLES))
        schedule = cfg.get("schedule")
        if not isinstance(schedule, dict) or not schedule.get("timezone"):
            problems.append("schedule.timezone 未填写")
        return problems

    def load_config(self, path):
        with open(path, "r", encoding="utf-8") as handle:
            cfg = parse_simple_yaml(handle.read())
        return cfg

    # ---- 二查：发布留痕 ----
    def check_release_trail(self, trail_dir):
        """发布流水线三件套：backup（改前备份）/ dual_verify（双端验收）/ receipt（留痕回执）。"""
        if not os.path.isdir(trail_dir):
            raise TrailError("留痕目录不存在: %s" % trail_dir)
        missing = [part for part in TRAIL_PARTS
                   if not os.path.exists(os.path.join(trail_dir, part + ".json"))]
        if missing:
            raise TrailError("发布留痕缺失: %s" % ", ".join(missing))
        for part in TRAIL_PARTS:
            path = os.path.join(trail_dir, part + ".json")
            try:
                with open(path, "r", encoding="utf-8") as handle:
                    json.load(handle)
            except ValueError as exc:
                raise TrailError("留痕文件损坏 %s.json: %s" % (part, exc))
        return {"trail_dir": trail_dir, "parts": list(TRAIL_PARTS), "ok": True}

    # ---- 三查：水位守卫 ----
    def check_watermark(self, watch_dir, max_files):
        if not os.path.isdir(watch_dir):
            raise WatermarkError("巡检目录不存在: %s" % watch_dir)
        count = len([name for name in os.listdir(watch_dir)
                     if not name.startswith(".")])
        if count > max_files:
            raise WatermarkError("水位越限: %d > %d" % (count, max_files))
        return {"watch_dir": watch_dir, "files": count, "max_files": max_files, "ok": True}

    # ---- 汇总巡检 ----
    def run(self, cfg=None, trail_dir=None, watch_dir=None, max_files=1000):
        report = {"config": [], "trail": None, "watermark": None, "ok": True}
        if cfg is not None:
            report["config"] = self.check_config(cfg)
            if report["config"]:
                report["ok"] = False
        if trail_dir is not None:
            report["trail"] = self.check_release_trail(trail_dir)
        if watch_dir is not None:
            report["watermark"] = self.check_watermark(watch_dir, max_files)
        self._report = report
        self._seal = None
        return report

    # ---- 封印与篡改现形 ----
    @staticmethod
    def _key_bytes(key):
        return key if isinstance(key, bytes) else key.encode("utf-8")

    def seal(self, key):
        if self._report is None:
            raise InspectorError("尚无巡检报告可封印，先 run()")
        payload = json.dumps(self._report, sort_keys=True, ensure_ascii=False)
        self._seal = hmac.new(self._key_bytes(key), payload.encode("utf-8"),
                              hashlib.sha256).hexdigest()
        return self._seal

    def verify(self, key):
        if self._report is None or self._seal is None:
            raise InspectorError("报告未封印，无可校验对象")
        payload = json.dumps(self._report, sort_keys=True, ensure_ascii=False)
        expect = hmac.new(self._key_bytes(key), payload.encode("utf-8"),
                          hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expect, self._seal):
            raise TamperError("巡检报告在封印后被改动")
        return True
