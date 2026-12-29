---
title: EXP-FWD-048 训练谱基底读出
summary: 基底加残差改善窄隙找回，但误报增加，三个候选均未通过首轮。
page_type: evidence
status: draft
audience: 正向预测与逆向设计研究者
owner: 正向模型负责人
last_reviewed: 2026-12-13
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-FWD-048
evidence_date: 2026-12-13
evidence_status: pilot
evidence_level: surrogate_held_out
dataset_scope: 全胞 K5 Binary，8000 训练晶胞，1000 开发晶胞，81 波矢，10 条 TE 能带
validation_backend: surrogate_only
evidence_scope: 种子 0 四组开发集配对比较
source_artifacts:
  - runs/20261213/EXP-FWD-048_202612132210/seed_0/A/strict_zero_cpu_diagnostic.json
  - runs/20261213/EXP-FWD-048_202612132210/seed_0/A/wsl_cpu_replay.json
  - runs/20261213/EXP-FWD-048_202612132210/seed_0/B/wsl_cpu_replay.json
  - runs/20261213/EXP-FWD-048_202612132210/seed_0/C/wsl_cpu_replay.json
  - runs/20261213/EXP-FWD-048_202612132210/seed_0/D/wsl_cpu_replay.json
  - runs/20261213/EXP-FWD-048_202612132210/results.json
  - runs/20261213/EXP-FWD-048_202612132210/metrics.json
  - runs/20261213/EXP-FWD-048_202612132210/pilot.sacct
  - runs/20261213/EXP-FWD-048_202612132210/seed_0/paired_diagnostics.json
  - runs/20261213/EXP-FWD-048_202612132210/seed_0/candidate_transitions.json
  - runs/20261213/EXP-FWD-048_202612132210/seed_0/A/metrics.json
  - runs/20261213/EXP-FWD-048_202612132210/seed_0/B/metrics.json
  - runs/20261213/EXP-FWD-048_202612132210/seed_0/C/metrics.json
  - runs/20261213/EXP-FWD-048_202612132210/seed_0/D/metrics.json
  - runs/20261213/EXP-FWD-048_basis/provenance.json
---

# EXP-FWD-048 训练谱基底读出

**训练谱 PCA 基底读出未通过首轮筛选。** 1,000 个 K5 开发晶胞上，C 相对同期基线 A 少漏 12 个真隙，误报增加 9 次。B 的误报增加 34 次，D 的漏判持平。三个候选均未满足总漏判和误报同时严格下降的条件，且均有重点带对超限。[原协议](../../../experiments/research/EXP-FWD-048-训练谱基底读出.md)不追加种子复验。

## 四组同期比较

所有组以相同骨干和训练集从头训练 300 轮，按验证 B2–B10 MRE 选权重。共 253 个真隙，其中 99 个宽度在 (0, 0.005]。B、C、D 使用同一训练集 PCA 基底与配对系数头初值。[基底来源](../../../runs/20261213/EXP-FWD-048_basis/provenance.json)

| 组别 | 读出 | 选中轮 | MRE | 漏判 / 误报 | 找回窄隙 |
|---|---|---:|---:|---:|---:|
| A | 原线性头 | 278 | 0.5632% | 126 / 167 | 40 |
| B | 固定 PCA 基底 | 242 | 0.5820% | 124 / 201 | 40 |
| C | 固定基底加残差 | 242 | 0.5517% | 114 / 176 | 47 |
| D | 可训练基底 | 264 | 0.5486% | 126 / 156 | 34 |

相对 A，C 漏判差为 −12，按晶胞配对重采样 10,000 次的 95% 百分位区间为 −27.025 至 +3，误报差为 +9，区间为 −12 至 +30。两个区间都包含零。D 的窄隙漏判增加 6，区间为 −4 至 +16。B 的误报增加 34，区间为 +9 至 +59。[配对区间](../../../runs/20261213/EXP-FWD-048_202612132210/seed_0/paired_diagnostics.json)

C 相对固定基底 B 少漏 10、少误报 25 次，区间分别为 −25 至 +6、−49 至 −1。D 相对 B 的误报差为 −45，区间为 −72 至 −19，漏判差为 +2，区间为 −14 至 +18。上述比较只支持本种子开发分析。

## 带对与窄隙

C 相对 A 的 B4–B5 漏判从 21 增至 26，B8–B9 误报从 18 增至 27，B9–B10 误报从 94 增至 102，均超过允许增加 3 次的限制。C 找回 A 漏掉的 17 个窄隙，又新漏 10 个。新漏的 10 个中 5 个在真实位置已闭合，另 5 个重新搜索预测谱后闭合。[逐例诊断](../../../runs/20261213/EXP-FWD-048_202612132210/seed_0/candidate_transitions.json)

## 证据边界

N40 首轮用卡 5.14 GPU 小时。四组归档预测及权重已在 WSL Ubuntu meep_env 禁用 GPU 复核，重载最大频率差为 2.38×10⁻⁷，低于 2×10⁻⁶。36,000 次判定只有 [A 的晶胞 6956、B7–B8](../../../runs/20261213/EXP-FWD-048_202612132210/seed_0/A/strict_zero_cpu_diagnostic.json)跨过零界，宽度由 0 变为 5.96×10⁻⁸，多一次误报，主表沿用 N40。040 的 PCA 真谱投影使用验证真谱反求系数，是表示空间的诊断，本轮则学习由结构预测系数，两者的误判数不能混作相同预测结果。原测试频谱、041 盲评母体与 044 数据未参与。独立母体、加密波矢及物理验证仍待后续证据。
