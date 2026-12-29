---
title: EXP-FWD-049 谱基底与带边监督
summary: 谱基底残差与带边监督组合减少误报，窄隙找回减少，未通过首轮。
page_type: evidence
status: draft
audience: 正向预测与逆向设计研究者
owner: 正向模型负责人
last_reviewed: 2026-12-14
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-FWD-049
evidence_date: 2026-12-14
evidence_status: pilot
evidence_level: surrogate_held_out
dataset_scope: 全胞 K5 Binary，8000 训练晶胞，1000 开发晶胞，81 波矢，10 条 TE 能带
validation_backend: surrogate_only
evidence_scope: 种子 0 四组开发集配对比较
source_artifacts:
  - runs/20261214/EXP-FWD-049_202612140030/seed_0/A/strict_zero_cpu_diagnostic.json
  - runs/20261214/EXP-FWD-049_202612140030/seed_0/A/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-049_202612140030/seed_0/B/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-049_202612140030/seed_0/C/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-049_202612140030/seed_0/D/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-049_202612140030/results.json
  - runs/20261214/EXP-FWD-049_202612140030/metrics.json
  - runs/20261214/EXP-FWD-049_202612140030/pilot.sacct
  - runs/20261214/EXP-FWD-049_202612140030/seed_0/paired_diagnostics.json
  - runs/20261214/EXP-FWD-049_202612140030/seed_0/candidate_transitions.json
  - runs/20261214/EXP-FWD-049_202612140030/seed_0/A/metrics.json
  - runs/20261214/EXP-FWD-049_202612140030/seed_0/B/metrics.json
  - runs/20261214/EXP-FWD-049_202612140030/seed_0/C/metrics.json
  - runs/20261214/EXP-FWD-049_202612140030/seed_0/D/metrics.json
---

# EXP-FWD-049 谱基底与带边监督

**组合候选 D 未通过首轮筛选。** 同一批 1,000 个 K5 开发晶胞上，D 相对线性基线 A 多漏 2 个真隙、少误报 39 次。B4–B5 与 B8–B9 均多漏 4 个，超过各项最多增加 3 次的限制。[原协议](../../../experiments/research/EXP-FWD-049-谱基底与带边监督.md)不追加复验。

## 四组同期比较

四组均训练 300 轮，按开发集 B2–B10 MRE 最低轮选权重。共 253 个真隙，其中 99 个宽度在 (0, 0.005]。A、B 共享线性头初值，C、D 共享谱基底残差头初值。四组骨干初值和逐轮随机流配对。

| 组别 | 读出与损失 | 选中轮 | MRE | 漏判 / 误报 | 找回窄隙 |
|---|---|---:|---:|---:|---:|
| A | 线性头，全谱 MSE | 278 | 0.5632% | 126 / 167 | 40 |
| B | 线性头，加带边监督 | 277 | 0.5550% | 124 / 130 | 34 |
| C | PCA 基底与残差，全谱 MSE | 242 | 0.5517% | 114 / 176 | 47 |
| D | PCA 基底与残差，加带边监督 | 272 | 0.5498% | 128 / 128 | 35 |

D 对 A 的漏判差为 +2，按晶胞配对重采样 10,000 次所得 95% 百分位区间为 −13 至 +17。误报差为 −39，区间为 −62 至 −16。D 对 C 少误报 48，区间为 −70 至 −26，却多漏 12 个窄隙，区间为 +3 至 +22。[配对证据](../../../runs/20261214/EXP-FWD-049_202612140030/seed_0/paired_diagnostics.json)

## 组合是否产生额外收益

按 $(D-C)-(B-A)$ 计算，漏判、误报与窄隙漏判的交互差分别为 +16、−11、+6，其区间分别为 −5 至 +37.025、−40 至 +17、−8 至 +21。均包含零，本种子无法确认交互方向稳定。

D 相对 C 的 B8–B9 漏判从 23 增至 31，B9–B10 从 30 增至 43。B9–B10 找回 6 个又新漏 19 个，其中 14 个在真实极值位置仍开隙，重新搜索预测谱后闭合。D 在全部带对相对 C 新漏 18 个窄隙，其中 15 个在搜索后闭合。[逐例证据](../../../runs/20261214/EXP-FWD-049_202612140030/seed_0/candidate_transitions.json)

## 证据边界

首轮账单 5.39 GPU 小时。WSL Ubuntu meep_env 禁用 GPU 已复算归档预测和配对指标。四组权重重载最大频率差 1.79×10⁻⁷，低于 2×10⁻⁶。36,000 次判定仅 [A 的晶胞 6956、B7–B8](../../../runs/20261214/EXP-FWD-049_202612140030/seed_0/A/strict_zero_cpu_diagnostic.json)跨零，宽度从 0 变为 5.96×10⁻⁸，多一次误报，主表沿用 N40。A、B、C 的预测与随机流哈希分别与 [046 A/B](EXP-FWD-046-上下带边监督.md)、[048 C](EXP-FWD-048-训练谱基底读出.md) 一致，属于重复对照，不能作为额外独立样本。原测试频谱、041 盲评母体和 044 数据未参与，独立母体、加密波矢与物理验证仍待后续证据。
