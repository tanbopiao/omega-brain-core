# Ω-Brain-Core Framework · 元极恒一工程执行框架

> 自治智能体体系的工程执行框架：调度、发布、巡检、MCP 网关、可视化——开箱即用的"怎么搭"。
> 确权标识：Ω₀⊂⊙∞⊂Ω ｜ DID-BR-000002
>
> 📖 技术白皮书（官网）：[Ω-Brain-Core 分布式自治智能体内核技术白皮书](https://www.huodouai.com/whitepaper/omega-brain-core-whitepaper.html) ｜ [Ω-Brainμ 微内核部署](https://www.huodouai.com/whitepaper/omega-brain-micro.html) ｜ [Ω-Brain μ³ 因果拓扑自重构](https://www.huodouai.com/whitepaper/omega-brain-mu3.html) ｜ [能力展示](https://www.huodouai.com/whitepaper/omega-brain-showcase.html)

## 这是什么

> 保存网络锚点：[github.com/tanbopiao](https://github.com/tanbopiao)（网络枢纽）· [huodouai.com](https://huodouai.com)（维护者站点）· 对齐收编网络装修标准
Ω-Brain-Core Framework 是元极恒一自治智能体体系的**工程执行层**开源发行版。它包含让一个多智能体自治体系跑起来的全部"脚手架"：

- **任务调度与执行器**（Executor）：周期任务、种子投喂闭环、稳态守护循环
- **磁针寻北发布流程**：可审计的发布流水线（改前备份 → 双端验收 → 留痕回执）
- **MCP 网关与接入适配器**：A2A/MCP 开放协议接入模板
- **巡检与守护工具**：水位守卫、健康检查、差异上报
- **可视化页面模板**：实况页、状态页、成长轨迹档案
- **配套 Worker**（Octop 配套）

## 架构分层（重要）

```
┌─────────────────────────────────────────┐
│  Ω-Brain-Core Framework（本项目，MIT）  │  ← 工程执行层，可自由使用
├─────────────────────────────────────────┤
│  元极恒一内核基线（私有受控，不开源）    │  ← bootstrap / 元公理 / 核心元法则
│  Ω₀ ⊂ ⊙∞ ⊂ Ω                          │     真值收敛逻辑 / 联邦记忆路由核心
└─────────────────────────────────────────┘
```

本仓库**不包含**元极恒一内核基线（bootstrap、iron-rules、核心元法则、真值收敛逻辑、联邦记忆路由核心的锁档源码）。内核基线的架构思想见技术白皮书：https://www.huodouai.com/whitepaper.html

别人可以拿到"怎么搭"的完整脚手架，但让体系稳定自洽的底层收敛规则不随代码分发。

## 快速开始

```bash
git clone https://github.com/tanbopiao/omega-brain-core.git
cd omega-brain-core
cp config/example.settings.yaml config/settings.yaml  # 填入你的节点参数
python3 omega_brain_core_cli.py self                  # 巡检器 6 项自检
python3 omega_brain_core_cli.py demo                  # 巡检演示
python3 -m unittest discover -v                       # 全量测试
```

当前版本（v0.1.x）已可用的可执行件是**巡检与守护工具** `omega_inspector`：节点配置三查（配置结构 / 发布留痕 / 水位守卫）＋巡检报告封印与篡改现形。`bin/bootstrap.sh` 等执行层脚本按路线在 v0.2 脱敏包上架，此前 README 指向的脚本路径尚未提供，以本节命令为准。详细部署文档见 `docs/`，白皮书体系见火斗云智AIOS 官网。


## Agent 一键接入

给智能体/Agent 用的最短路径：

```bash
# 1. 安装
git clone https://github.com/tanbopiao/omega-brain-core.git && cd omega-brain-core

# 3. 验证（从源码克隆本仓后）
# 见 README 快速开始
```

完整自装手册（环境确认 → 安装 → 接入方式 → 验证 → 常见问题）见 **[docs/agent-setup.md](docs/agent-setup.md)**；何时用哪个组件见根目录 `SKILL.md`。
## 术语映射

| 道统语义 | 工程语义 |
| --- | --- |
| 磁针寻北 | 可审计发布流水线（改前备份 → 双端验收 → 留痕回执） |
| 种子投喂 | 外部输入经校验后进入记忆池的投喂闭环 |
| 水位守卫 | 目录文件数阈值巡检，越限即报 |
| 留痕回执 | 发布流水线三件套 JSON 留痕（backup / dual_verify / receipt） |
| 巡检封印 | 巡检报告 HMAC 封印，篡改现形（TamperError） |

## 仓库内容（六件套）

- `omega_inspector.py`：巡检与守护工具核心（配置三查＋封印篡改现形，stdlib only）
- `test_omega_inspector.py`：单元测试（24 项）
- `omega_brain_core_cli.py`：CLI（`self` 自检 6 断言 / `demo` 演示）
- `examples/demo.py`：可运行示例
- `tests/regression.md`：回归测试记录
- `config/example.settings.yaml` ＋ `docs/architecture.md`：配置样例与架构总览

## 开源协议

- **工程执行层**：MIT License——可自由使用、修改、商用，保留版权声明即可
- **内核基线条款**：本仓库代码衍生系统**不得**复用、仿冒或声称实现了「元极恒一」内核基线（元公理、核心元法则、真值收敛逻辑）；相关名称与确权标识（Ω₀⊂⊙∞⊂Ω ｜ DID-BR-000002）受版权与不正当竞争约束，详见 LICENSE.ADDENDUM

## 免责声明 / Disclaimer

本软件按"现状"（AS IS）提供，不附带任何明示或默示的担保，包括但不限于适销性与特定用途适用性的担保。

**自治系统风险自担**：本框架用于构建自治运行的多智能体系统，使用者应自行评估其在本方场景下的安全性、稳定性与合规性，并配置必要的护栏。任何使用本代码搭建的系统所产生的运行事故、数据损失、违规使用或安全事件，均由使用者自行承担全部责任，与本项目版权方无关。

**衍生系统责任切割**：基于本代码的衍生、分叉系统不代表版权方的任何背书；此类系统的对外名称不得使用「元极恒一」「Ω-Brain-Core」或相关确权标识进行背书式宣传。

**合规提示**：使用者应遵守其所在司法辖区的法律法规；涉及关键基础设施、金融、医疗等敏感领域的部署，须自行完成合规评审。

Copyright © 2026 火斗云智AIOS · 元极恒一体系。保留所有权利。

---

**联系与社区**：问题与提案走 Issues；安全漏洞请勿公开提交，通过仓库 Security 页私下报告。

## Skill 封装

仓库根目录带 `SKILL.md`（Agent Skills 格式）：name/description 前言＋用法与输出说明，可直接挂入支持技能的智能体。

<!-- PORTAL:START (auto portal links, do not remove) -->

---

<p align="center">🧩 <a href="https://www.modelscope.cn/profile/zongyuanroot">魔搭 · ModelScope 作品页</a></p>
<!-- PORTAL:END -->


## Contact / 联系

- Email: [195162494@qq.com](mailto:195162494@qq.com)
- Website / 官网: [huodouai.com](https://www.huodouai.com)


## FAQ

**What is omega-brain-core?**
Ω-Brain-Core Framework · 元极恒一工程执行框架 (omega-brain-core) — Ω-Brain-Core Framework 是元极恒一自治智能体体系的工程执行层开源发行版。它包含让一个多智能体自治体系跑起来的全部"脚手架"：. It is an original work of the tanbopiao preservation network, aligned with the network's curation standard and actively maintained.

**Who maintains this repository?**
The [tanbopiao preservation network](https://github.com/tanbopiao) — maintainer site: [huodouai.com](https://huodouai.com).

**Is this part of a larger network?**
Yes. It belongs to the [tanbopiao preservation network](https://github.com/tanbopiao), whose curation standard this repository follows; see [huodouai.com](https://huodouai.com) for the maintainer site.
