---
title: EXP-FWD-051 开隙样本加权
summary: 开隙和窄隙晶胞加权均未通过首轮，误报和重点带对仍有回退。
page_type: evidence
status: draft
audience: 正向预测与逆向设计研究者
owner: 正向模型负责人
last_reviewed: 2026-12-14
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-FWD-051
evidence_date: 2026-12-14
evidence_status: pilot
evidence_level: surrogate_held_out
dataset_scope: 全胞 K5 Binary，8000 训练晶胞，1000 开发晶胞，81 波矢，10 条 TE 能带
validation_backend: surrogate_only
evidence_scope: 种子 0 四组开发集配对比较
source_artifacts:
  - runs/20261214/EXP-FWD-051_202612140620/seed_0/A/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-051_202612140620/seed_0/B/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-051_202612140620/seed_0/C/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-051_202612140620/seed_0/D/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-051_202612140620/seed_0/A/strict_zero_cpu_diagnostic.json
  - runs/20261214/EXP-FWD-051_202612140620/training_pair_weight_scope.json
  - runs/20261214/EXP-FWD-051_202612140620/results.json
  - runs/20261214/EXP-FWD-051_202612140620/metrics.json
  - runs/20261214/EXP-FWD-051_202612140620/pilot.sacct
  - runs/20261214/EXP-FWD-051_202612140620/seed_0/paired_diagnostics.json
  - runs/20261214/EXP-FWD-051_202612140620/seed_0/candidate_transitions.json
  - runs/20261214/EXP-FWD-051_202612140620/seed_0/A/metrics.json
  - runs/20261214/EXP-FWD-051_202612140620/seed_0/B/metrics.json
  - runs/20261214/EXP-FWD-051_202612140620/seed_0/C/metrics.json
  - runs/20261214/EXP-FWD-051_202612140620/seed_0/D/metrics.json
---

# EXP-FWD-051 开隙样本加权

**两种加权均未通过首轮，不追加复验。** 同期 1,000 个开发晶胞上，C 比线性基准 A 少漏 22 个真隙，却多误报 29 次；D 少漏 2 个、少误报 13 次，但 B8–B9、B9–B10 的误报增加超过 3 次。决定依据[原协议](../../../experiments/research/EXP-FWD-051-开隙样本加权.md)的全部门槛，而非只看总误差。

## 四组同期比较

各组训练 300 轮，按开发集 B2–B10 MRE 最低轮选权重。九个带对共 9,000 项、253 个真隙，其中 99 个宽度在 (0, 0.005]。A 为线性全谱头，B、C、D 同为固定 PCA 基底加残差头。C 对训练真开隙晶胞赋权 2，D 对训练真窄隙晶胞赋权 2，其余权重为 1，批次内归一；验证与推理不使用真隙标签。

| 组别 | 选中轮 | MRE | 漏判 / 误报 | 找回窄隙 |
|---|---:|---:|---:|---:|
| A，线性基准 | 278 | 0.5632% | 126 / 167 | 40 |
| B，同头无加权 | 242 | 0.5517% | 114 / 176 | 47 |
| C，真开隙加权 | 263 | 0.5639% | 104 / 196 | 48 |
| D，真窄隙加权 | 273 | 0.5490% | 124 / 154 | 33 |

C 相对 A 的漏判、误报分别变化 −22、+29；按晶胞配对重采样 10,000 次的 95% 百分位区间分别为 −38 至 −6、+4 至 +54。D 相对 A 分别变化 −2、−13，区间为 −16 至 +12、−36 至 +10。同头比较中，C 相对 B 多误报 20 次；D 相对 B 多漏 10 个、窄隙多漏 14 个，后者区间为 +3 至 +25。这些是开发集探索性配对区间，不是独立母体验证。[配对结果](../../../runs/20261214/EXP-FWD-051_202612140620/seed_0/paired_diagnostics.json)

## 重点带对与漏判

D 相对 A 在 B8–B9 的误报从 18 增至 26，在 B9–B10 从 94 增至 98，均超过各项最多增加 3 次的保护门槛。C 对应误报从 18 增至 27、从 94 增至 113，也不通过。C 相对 A 的搜索后闭合漏判从 70 降至 48，真实极值位置即已闭合的漏判均为 56；这一拆分提示改善主要出现在重新搜索阶段，不证明泛化改善。[逐例归因](../../../runs/20261214/EXP-FWD-051_202612140620/seed_0/candidate_transitions.json)

训练集的 1,667 个真开隙加权晶胞中，9 个带对合计仅 13.24% 为正隙，其余为闭合或零隙；874 个窄隙加权晶胞对应比例为 14.33%。晶胞加权因而同时提高了许多与选中隙不对应的全谱误差权重。这是损失作用范围的描述，不证明它造成了误报或漏判；后续可对比按带对定位的加权并保留整谱对照。[训练集统计](../../../runs/20261214/EXP-FWD-051_202612140620/training_pair_weight_scope.json)

## 覆盖与速度

B4–B5 在目标频率 0.57 的开发集只有 6 个真实覆盖，A/B/C/D 分别找回 2/1/3/2 个、误报 3/1/2/2 个，样本过少，不能据此判断覆盖能力。N40 单晶胞推理延迟中位数分别为 8.21/8.32/8.23/8.23 毫秒；批量吞吐分别约 2053/1331/2047/2247 晶胞每秒，受同机负载影响，只作为本批记录。

## 证据边界与下一步

N40 首轮账单 5.214 GPU 小时，低于 10 小时上限，复验未启动。四组同骨干初值、B/C/D 同头初值和逐轮随机流配对。WSL Ubuntu meep_env 禁用 GPU 重载四组权重，最大频率差为 1.79×10⁻⁷，低于 2×10⁻⁶。36,000 次判定仅 A 有一次零界翻转：晶胞 6956 的 B7–B8 真宽度为 −0.000807，N40 预测宽度为 0，CPU 重载为 5.96×10⁻⁸；严格零界下 CPU 多一次误报。主表沿用归档 N40 预测，候选不能晋级的判断不变。[零界记录](../../../runs/20261214/EXP-FWD-051_202612140620/seed_0/A/strict_zero_cpu_diagnostic.json)

原测试频谱、041 盲评母体和 044 数据未参与。单种子开发结果不足以认证独立母体、加密波矢或物理验证。继续核查带边及逐带对误差，依据失败归因设计下一组对照，保留原晋级条件。
