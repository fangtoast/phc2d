---
title: EXP-FWD-056 周期平移增强
summary: 半量增强同时减少总漏判与总误报，但两个重点带对误报超限。全量增强降低全谱误差，仍未通过首轮。
page_type: evidence
status: draft
audience: 正向预测与逆向设计研究者
owner: 正向模型负责人
last_reviewed: 2026-12-15
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-FWD-056
evidence_date: 2026-12-15
evidence_status: pilot
evidence_level: surrogate_held_out
dataset_scope: 全胞 K5 Binary，8000 训练晶胞，1000 开发晶胞，81 波矢，10 条 TE 能带
validation_backend: surrogate_only
evidence_scope: 种子 0 四组开发集配对比较
source_artifacts:
  - runs/20261214/EXP-FWD-056_202612142330/seed_0/A/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-056_202612142330/seed_0/B/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-056_202612142330/seed_0/C/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-056_202612142330/seed_0/D/wsl_cpu_replay.json
  - runs/20261214/EXP-FWD-056_202612142330/results.json
  - runs/20261214/EXP-FWD-056_202612142330/metrics.json
  - runs/20261214/EXP-FWD-056_202612142330/pilot.sacct
  - runs/20261214/EXP-FWD-056_202612142330/seed_0/paired_diagnostics.json
  - runs/20261214/EXP-FWD-056_202612142330/seed_0/protected_fp_transitions.json
  - runs/20261214/EXP-FWD-056_202612142330/seed_0/translation_probe/A.json
  - runs/20261214/EXP-FWD-056_202612142330/seed_0/translation_probe/B.json
  - runs/20261214/EXP-FWD-056_202612142330/seed_0/translation_probe/C.json
  - runs/20261214/EXP-FWD-056_202612142330/seed_0/translation_probe/D.json
  - runs/20261214/EXP-FWD-056_202612142330/seed_0/translation_probe/manifest.json
---

# EXP-FWD-056 周期平移增强

**半量增强 C 少漏 20 个真隙、少报 19 个假隙，但 B7–B8 和 B8–B9 分别多误报 4 个和 10 个，超过每对最多增加 3 个的限制。全量增强 D 的全谱误差最低，仍比基线多误报 6 个。** 按[原协议](../../../experiments/research/EXP-FWD-056-周期平移增强.md)两组均未晋级，[未启动复验](../../../runs/20261214/EXP-FWD-056_202612142330/results.json)。

## 原始开发集

种子 0，四组各训练 300 轮。1,000 个开发晶胞共 9,000 个相邻带对，严格按宽度大于零判定，253 个真隙中有 99 个宽度不超过 0.005。MRE 统计 B2–B10。漏判分成真值带边处已漏判与全谱搜索后新增两类。

| 组 | 最佳轮 | MRE | 漏判 | 误报 | 找回窄隙 | 单胞延迟中位数 |
|---|---:|---:|---:|---:|---:|---:|
| A 线性 | 278 | 0.5632% | 56+70=126 | 168 | 40 | 5.40 ms |
| B 空间注意力 | 298 | 0.5101% | 47+47=94 | 199 | 46 | 8.77 ms |
| C 半量平移 | 299 | 0.5004% | 52+54=106 | 149 | 43 | 8.80 ms |
| D 全量平移 | 298 | 0.4912% | 49+50=99 | 174 | 44 | 9.11 ms |

[按晶胞配对重采样 10,000 次](../../../runs/20261214/EXP-FWD-056_202612142330/seed_0/paired_diagnostics.json)，C 相对 A 的漏判差和误报差的 95% 区间分别为 [−36, −4]、[−42, +5]。误报下降仍有不确定性。D 的对应区间为 [−43, −12]、[−19, +30]。相对同头 B，C 和 D 分别少误报 50 和 25 个，多漏 12 和 5 个。D 相对 C 少漏 7 个、多误报 25 个。

| 漏判 / 误报 | B4–B5 | B7–B8 | B8–B9 | B9–B10 |
|---|---:|---:|---:|---:|
| A | 21 / 27 | 35 / 29 | 27 / 18 | 42 / 94 |
| B | 18 / 22 | 19 / 44 | 22 / 30 | 35 / 102 |
| C | 17 / 16 | 25 / 33 | 23 / 28 | 41 / 71 |
| D | 13 / 27 | 27 / 33 | 22 / 18 | 37 / 95 |

[逐例核查](../../../runs/20261214/EXP-FWD-056_202612142330/seed_0/protected_fp_transitions.json)显示，D 在 B7–B8 纠正 A 的 13 个误报，又新增 17 个。其中 15 个预测宽度不超过 0.005，但只有 7 个真值宽度落在 [−0.005, 0]。小幅预测开隙仍可能伴随明显的带边偏差。

## 权重复核与周期原点稳定性

四组权重在 WSL Ubuntu 的 meep_env 中逐组重算全部开发晶胞，CPU 与 N40 的最大绝对频差为 1.79×10⁻⁷，四组均无零界翻转。重算的晋级名单为空。N40 首轮含预检共用 5.33 GPU 小时。

[前 128 个开发晶胞](../../../runs/20261214/EXP-FWD-056_202612142330/seed_0/translation_probe/manifest.json)共 1,152 个带对。在 WSL Ubuntu 的 meep_env 中以 CPU 比较平移前后的同一权重。

| 组 | (1,0) 翻转 | (0,1) 翻转 | (4,4) 翻转 | (4,4) 纠正 / 新增错误 |
|---|---:|---:|---:|---:|
| A | 0 | 0 | 0 | 0 / 0 |
| B | 1 | 6 | 27 | 17 / 10 |
| C | 3 | 2 | 17 | 10 / 7 |
| D | 2 | 0 | 14 | 7 / 7 |

D 对 (4,4) 的敏感性降低，但仍有 14 次翻转，且 (1,0) 比 B 多一次。原始网格继续决定晋级。[057](../../../experiments/research/EXP-FWD-057-平移增强与带边监督.md)保留 D 的全量增强，检验两档带边监督能否减少误报并保住召回。保持原模型与严格零界，尚未进行独立测试或 MPB 验证。
