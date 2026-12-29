---
title: EXP-FWD-052 开隙带局部加权
summary: 带局部加权首轮无候选通过，重点带对误报或窄隙漏判仍有回退。
page_type: evidence
status: draft
audience: 正向预测与逆向设计研究者
owner: 正向模型负责人
last_reviewed: 2026-12-14
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-FWD-052
evidence_date: 2026-12-14
evidence_status: pilot
evidence_level: surrogate_held_out
dataset_scope: 全胞 K5 Binary，8000 训练晶胞，1000 开发晶胞，81 波矢，10 条 TE 能带
validation_backend: surrogate_only
evidence_scope: 种子 0 四组开发集配对比较
source_artifacts:
  - runs/20261214/EXP-FWD-052_202612140758/seed_0/A/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-052_202612140758/seed_0/B/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-052_202612140758/seed_0/C/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-052_202612140758/seed_0/D/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-052_202612140758/seed_0/A/strict_zero_cpu_diagnostic.json
  - runs/20261214/EXP-FWD-052_202612140758/results.json
  - runs/20261214/EXP-FWD-052_202612140758/metrics.json
  - runs/20261214/EXP-FWD-052_202612140758/pilot.sacct
  - runs/20261214/EXP-FWD-052_202612140758/seed_0/paired_diagnostics.json
  - runs/20261214/EXP-FWD-052_202612140758/seed_0/candidate_transitions.json
  - runs/20261214/EXP-FWD-052_202612140758/seed_0/A/metrics.json
  - runs/20261214/EXP-FWD-052_202612140758/seed_0/B/metrics.json
  - runs/20261214/EXP-FWD-052_202612140758/seed_0/C/metrics.json
  - runs/20261214/EXP-FWD-052_202612140758/seed_0/D/metrics.json
---

# EXP-FWD-052 开隙带局部加权

**两种加权均未通过首轮，不追加复验。** 1,000 个开发晶胞上，C 相对同期线性基准 A 少漏 6 个真隙、少误报 1 次，却有三个重点带对误报超限；D 少漏 14 个、但多误报 36 次。决定依据[原协议](../../../experiments/research/EXP-FWD-052-开隙带局部加权.md)的全部门槛。

## 四组同期比较

各组训练 300 轮，按开发集 B2–B10 MRE 最低轮选权重。九带对共 9,000 项、253 个真隙，其中 99 个宽度在 (0, 0.005]。B、C、D 同为固定 PCA 基底加残差头。C 将真开隙相邻带、D 将真窄隙相邻带的全波矢平方误差加权为 2，其他带为 1，晶胞内归一；共享带只加权一次。权重只由训练目标确定。

| 组别 | 选中轮 | MRE | 漏判 / 误报 | 找回窄隙 |
|---|---:|---:|---:|---:|
| A，线性基准 | 278 | 0.5632% | 126 / 167 | 40 |
| B，同头无加权 | 242 | 0.5517% | 114 / 176 | 47 |
| C，真开隙带加权 | 295 | 0.5559% | 120 / 166 | 37 |
| D，真窄隙带加权 | 237 | 0.5492% | 112 / 203 | 44 |

C 相对 A 的漏判和误报分别变化 −6、−1；整晶胞配对重采样 10,000 次的 95% 百分位区间分别为 −21 至 +9、−24.025 至 +23。D 相对 A 分别变化 −14、+36，区间为 −30 至 +2、+12 至 +60。C 相对同头 B 的窄隙漏判多 10 个，区间为 +1 至 +20；D 相对 B 多误报 27 次，区间为 +4 至 +50。这是开发集探索性配对区间，不是独立母体验证。[配对结果](../../../runs/20261214/EXP-FWD-052_202612140758/seed_0/paired_diagnostics.json)

## 重点带对与漏判

C 相对 A 在 B4–B5、B7–B8、B8–B9 分别多误报 5、5、8 次，均超过每对最多增加 3 次的门槛。D 在四个保护带对均至少有一项错误超限。C 相对同头 B 在 B9–B10 新增漏判 20 个、找回 5 个，新增中 17 个在预测谱重新搜索后闭合；这提示搜索误差值得继续诊断，不证明其成因。[逐例归因](../../../runs/20261214/EXP-FWD-052_202612140758/seed_0/candidate_transitions.json)

## 覆盖、速度与证据边界

B4–B5 在目标频率 0.57 的开发集只有 6 个真实覆盖，A/B/C/D 分别找回 2/1/1/3 个、误报 3/1/3/3 个，样本不足以判断覆盖能力。N40 单晶胞推理延迟中位数分别为 8.20/8.27/8.09/8.23 毫秒，是本批记录。

首轮账单 5.215 GPU 小时，低于 10 小时上限，复验未启动。四组同骨干初值、B/C/D 同头初值和 300 轮随机流配对。WSL Ubuntu meep_env 禁用 GPU 重载四组权重，最大频率差 1.79×10⁻⁷，低于 2×10⁻⁶。36,000 次判定仅 A 一次零界翻转：晶胞 6956 的 B7–B8 真宽度为 −0.000807，N40 预测宽度为 0，CPU 重载为 5.96×10⁻⁸；严格零界下 CPU 多一次误报。主表沿用归档 N40 预测，候选不能晋级的判断不变。[零界记录](../../../runs/20261214/EXP-FWD-052_202612140758/seed_0/A/strict_zero_cpu_diagnostic.json)

原测试频谱、041 盲评母体和 044 数据未参与。单种子开发结果不足以认证独立母体、加密波矢或物理验证。继续依据重点带对和搜索闭合的归因设计对照，保留原晋级条件。
