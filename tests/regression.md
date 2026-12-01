# 回归测试记录（omega_inspector）

## R1 配置校验回归
- 日期：2026-12-02
- 内容：node.name 缺失、node.role 非法、schedule.timezone 缺失三类问题均被 check_config 识破；example.settings.yaml 实样解析通过。
- 结果：通过（unittest 24 项全绿）。

## R2 留痕与水位回归
- 日期：2026-12-02
- 内容：发布留痕三件（backup/dual_verify/receipt）缺一即 TrailError；损坏 JSON 识破；水位越限 WatermarkError；隐藏文件不计水位。
- 结果：通过。

## R3 封印篡改现形回归
- 日期：2026-12-02
- 内容：seal 后报告被改动，verify 必须 TamperError 现形；未封印 verify/seal 报错；封印往返一致。
- 结果：通过。
