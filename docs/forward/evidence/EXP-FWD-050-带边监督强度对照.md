---
title: EXP-FWD-050 带边监督强度对照
summary: 两档较弱带边监督均未通过首轮，减少误报同时增加漏判。
page_type: evidence
status: draft
audience: 正向预测与逆向设计研究者
owner: 正向模型负责人
last_reviewed: 2026-12-14
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-FWD-050
evidence_date: 2026-12-14
evidence_status: pilot
evidence_level: surrogate_held_out
dataset_scope: 全胞 K5 Binary，8000 训练晶胞，1000 开发晶胞，81 波矢，10 条 TE 能带
validation_backend: surrogate_only
evidence_scope: 种子 0 五组开发集配对比较
source_artifacts:
  - runs/20261214/EXP-FWD-050_202612140300/seed_0/A/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-050_202612140300/seed_0/B/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-050_202612140300/seed_0/C/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-050_202612140300/seed_0/D/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-050_202612140300/seed_0/E/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-050_202612140300/results.json
  - runs/20261214/EXP-FWD-050_202612140300/metrics.json
  - runs/20261214/EXP-FWD-050_202612140300/pilot.sacct
  - runs/20261214/EXP-FWD-050_202612140300/seed_0/paired_diagnostics.json
  - runs/20261214/EXP-FWD-050_202612140300/seed_0/candidate_transitions.json
  - runs/20261214/EXP-FWD-050_202612140300/seed_0/A/metrics.json
  - runs/20261214/EXP-FWD-050_202612140300/seed_0/B/metrics.json
  - runs/20261214/EXP-FWD-050_202612140300/seed_0/C/metrics.json
  - runs/20261214/EXP-FWD-050_202612140300/seed_0/D/metrics.json
  - runs/20261214/EXP-FWD-050_202612140300/seed_0/E/metrics.json
  - runs/20261214/EXP-FWD-050_202612140300/seed_0/A/previous_prediction_comparison.json
---

# EXP-FWD-050 带边监督强度对照

**较弱的带边项未使候选通过首轮筛选。** 同一批 1,000 个开发晶胞上，0.025 倍带边项的 C 相对同期线性基线 A 多漏 4 个真隙，0.05 倍的 D 多漏 8 个。两者均未达到漏判和误报同时严格下降的[原门槛](../../../experiments/research/EXP-FWD-050-带边监督强度对照.md)，不追加复验。

## 五组同期比较

各组训练 300 轮，按开发集 B2–B10 MRE 最低轮选权重。共 253 个真隙，其中 99 个宽度在 (0, 0.005]。B 至 E 为同一 PCA 基底残差头，ABCDE 骨干、BCDE 头初值和逐轮随机流配对。

| 组别 | 带边项系数 | 选中轮 | MRE | 漏判 / 误报 | 找回窄隙 |
|---|---:|---:|---:|---:|---:|
| A，线性基准 | — | 278 | 0.5632% | 126 / 168 | 40 |
| B，基底残差 | 0 | 242 | 0.5517% | 114 / 176 | 47 |
| C，基底残差 | 0.025 | 268 | 0.5507% | 130 / 147 | 40 |
| D，基底残差 | 0.05 | 290 | 0.5469% | 134 / 131 | 31 |
| E，基底残差 | 0.1 | 272 | 0.5498% | 128 / 128 | 35 |

C 相对同头 B 少误报 29、多漏 16，按晶胞配对重采样 10,000 次的 95% 百分位区间分别为 −50 至 −7、+1 至 +31。D 相对 B 少误报 45、多漏 20，区间分别为 −66 至 −24、+2 至 +37。D 的窄隙漏判比 B 多 16，区间为 +4 至 +28。[配对结果](../../../runs/20261214/EXP-FWD-050_202612140300/seed_0/paired_diagnostics.json)

## 漏判与带对

相对 B，C 在 B9–B10 找回 4 个又新漏 21 个，其中 15 个在真实极值位置仍开隙，重新搜索预测谱后闭合。D 在该带对找回 7 个又新漏 23 个，其中 16 个在搜索后闭合。C 相对同期 A 的 B4–B5 多漏 4 个、B9–B10 多漏 5 个，D 的 B4–B5 多漏 11 个、B9–B10 多漏 4 个，均超过各项最多增加 3 次的限制。[逐例证据](../../../runs/20261214/EXP-FWD-050_202612140300/seed_0/candidate_transitions.json)

## 证据边界

N40 首轮账单 6.41 GPU 小时，低于 15 小时上限。WSL Ubuntu meep_env 禁用 GPU 已复算归档预测和配对指标，五组权重重载最大频率差为 1.79×10⁻⁷，低于 2×10⁻⁶，45,000 次判定没有跨零翻转。[同条件 A 与 049 A 比较](../../../runs/20261214/EXP-FWD-050_202612140300/seed_0/A/previous_prediction_comparison.json)的最大频率差为 7.75×10⁻⁷，晶胞 6956 的 B7–B8 宽度由 0 变为 1.19×10⁻⁷，多一次误报。主表严格使用本轮 N40 预测。

原测试频谱、041 盲评母体和 044 数据未参与。单种子开发结果不足以认证独立母体、加密波矢或物理验证。
