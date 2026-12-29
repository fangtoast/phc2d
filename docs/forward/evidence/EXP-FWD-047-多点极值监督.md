---
title: EXP-FWD-047 多点极值监督
summary: 四点预测极值监督减少误报，但漏判增加，未通过首轮筛选。
page_type: evidence
status: draft
audience: 正向预测与逆向设计研究者
owner: 正向模型负责人
last_reviewed: 2026-12-13
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-FWD-047
evidence_date: 2026-12-13
evidence_status: pilot
evidence_level: surrogate_held_out
dataset_scope: 全胞 K5 Binary，8000 训练晶胞，1000 开发晶胞，81 个波矢，10 条 TE 能带
validation_backend: surrogate_only
evidence_scope: 种子 0 四组开发集配对比较
source_artifacts:
  - runs/20261213/EXP-FWD-047_202612131840/seed_0/A/strict_zero_cpu_diagnostic.json
  - runs/20261213/EXP-FWD-047_202612131840/seed_0/A/wsl_cpu_replay.json
  - runs/20261213/EXP-FWD-047_202612131840/seed_0/B/wsl_cpu_replay.json
  - runs/20261213/EXP-FWD-047_202612131840/seed_0/C/wsl_cpu_replay.json
  - runs/20261213/EXP-FWD-047_202612131840/seed_0/D/wsl_cpu_replay.json
  - runs/20261213/EXP-FWD-047_202612131840/results.json
  - runs/20261213/EXP-FWD-047_202612131840/metrics.json
  - runs/20261213/EXP-FWD-047_202612131840/pilot.sacct
  - runs/20261213/EXP-FWD-047_202612131840/seed_0/paired_diagnostics.json
  - runs/20261213/EXP-FWD-047_202612131840/seed_0/candidate_transitions.json
  - runs/20261213/EXP-FWD-047_202612131840/seed_0/A/metrics.json
  - runs/20261213/EXP-FWD-047_202612131840/seed_0/B/metrics.json
  - runs/20261213/EXP-FWD-047_202612131840/seed_0/C/metrics.json
  - runs/20261213/EXP-FWD-047_202612131840/seed_0/D/metrics.json
---

# EXP-FWD-047 多点极值监督

**每侧四个候选极值点的监督未通过首轮筛选。** 在同一批 1,000 个开发晶胞上，候选 C 相对全谱基线 A 少误报 42 次，却多漏 11 个真隙，B4–B5 多漏 4 个，B9–B10 多漏 11 个，超过[原晋级条件](../../../experiments/research/EXP-FWD-047-多点极值监督.md)。保留原模型与严格零界，不进入多种子复验。

## 四组比较

每组均以线性全谱头训练 300 轮，选择 B2–B10 验证 MRE 最低轮。同一数据有 253 个真隙，其中 99 个宽度在 (0, 0.005]。各组固定骨干与头初值、逐轮随机流及数据划分。

| 组别 | 监督位置 | 选中轮 | MRE | 漏判 / 误报 | 找回窄隙 |
|---|---|---:|---:|---:|---:|
| A | 全谱基线 | 278 | 0.5632% | 126 / 167 | 40 |
| B | 单点联合 | 289 | 0.5506% | 134 / 138 | 35 |
| C | 每侧四点联合 | 295 | 0.5503% | 137 / 125 | 33 |
| D | 等量随机点联合 | 294 | 0.5572% | 151 / 112 | 31 |

C 对 A 的漏判差是 +11，按晶胞配对重采样 10,000 次所得 95% 百分位区间为 −4 至 +26。误报差为 −42，区间为 −65 至 −19。C 对 B 的漏判和误报差分别为 +3、−13，区间分别为 −12 至 +18、−34 至 +8。两项区间均包含零，不足以证明四点选位优于单点。[配对证据](../../../runs/20261213/EXP-FWD-047_202612131840/seed_0/paired_diagnostics.json)

## 漏判发生在哪里

C 相对 A 找回 11 个窄隙，也新漏 18 个，其中 13 个在真值极值位置仍开隙，在预测谱重新搜索后闭合。B9–B10 找回 10 个真隙又新漏 21 个，其中 19 个在搜索后闭合。[逐带对诊断](../../../runs/20261213/EXP-FWD-047_202612131840/seed_0/candidate_transitions.json)说明搜索过程仍是关键误差来源。

C 相对随机对照 D 少漏 14 个、多报 13 个，配对区间分别为 −29 至 0 和 −9 至 +34。四点监督可能改善随机选点的部分漏判，但本次比较没有同时降低误报。该结果为单种子开发集观察。

## 验证与下一步

N40 的四组账单为 5.26 GPU 小时，低于 10 小时上限。WSL Ubuntu 的 meep_env 禁用 GPU 从归档预测复算指标和配对区间，四组权重重载最大频率差为 1.19×10⁻⁷，低于 2×10⁻⁶。36,000 次判定只有 [A 的晶胞 6956、B7–B8](../../../runs/20261213/EXP-FWD-047_202612131840/seed_0/A/strict_zero_cpu_diagnostic.json) 跨过零界，宽度从 0 变为 5.96×10⁻⁸，多一次误报。主结果沿用 N40，晋级结论不变。原测试频谱、041 盲评母体与 044 数据未参与。下一轮需针对搜索误差和误报权衡提出可区分的对照，继续保留原晋级门槛。
