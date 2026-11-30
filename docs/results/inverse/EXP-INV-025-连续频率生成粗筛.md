---
title: EXP-INV-025 连续频率生成粗筛
summary: 768 个原始输出完成 81 点 MPB，每个条件和种子的 64 个输出有 0–4 个密集复核确认命中，粗阴性未全部加密。
page_type: evidence
status: draft
audience: 逆向设计与数据研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-025
planning_sync: completed
planning_ref: docs/inverse/planning/README.md
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 三种子四条件未筛选样本的81点全布里渊区MPB粗筛
dataset_scope: EXP-DAT-195 v51均衡集开发和验证划分
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-INV-025_202611232330
---

<!--
  Three-seed conditional diffusion unfiltered coarse replay.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-025 连续频率生成粗筛

已核对[逆向规划中的对应事项](../../inverse/planning/README.md)。

三个训练种子的768个原始输出均已完成81点、十条能带的真实 MPB 粗筛，所有粗命中及跨条件粗命中已密集复核。四个条件每64个原始输出的已确认命中为0–4个，随训练种子变化；相同噪声下的频率切换尚未表现出一致的目标覆盖提升。粗阴性未全部密集复核，确认比例是下界。[实验方案](../../../experiments/research/EXP-INV-025-v51连续频率条件生成试点.md) · [运行身份](../../../runs/20261123/EXP-INV-025_202611232330/run.meta.json)

| 输入条件 | 种子 20262381 粗命中 / 64 | 种子 20262382 粗命中 / 64 | 种子 20262383 粗命中 / 64 |
|---|---:|---:|---:|
| B4–B5 / 0.57 | 0 | 5 | 1 |
| B4–B5 / 0.60 | 0 | 2 | 3 |
| B7–B8 / 0.57 | 3 | 10 | 5 |
| B7–B8 / 0.59 | 0 | 6 | 5 |

每一列是一套覆盖九带对的同一模型架构及其独立训练种子；每个条件直接从噪声生成64个结果，未经代理排序或筛选。三个种子的完整256结构分别通过求解身份、结构哈希、81点波矢及十带频谱核对，无求解失败。[种子81](../../../runs/20261123/EXP-INV-025_202611232330/replay/seed_20262381/coarse_matrix.json) · [种子82](../../../runs/20261123/EXP-INV-025_202611232330/replay/seed_20262382/coarse_matrix.json) · [种子83](../../../runs/20261123/EXP-INV-025_202611232330/replay/seed_20262383/coarse_matrix.json)

全部粗命中已完成密集复核，按原始生成条件得到以下已确认命中数。[种子81密集结果](../../../runs/20261123/EXP-INV-025_202611232330/replay/seed_20262381/verified_matrix.json) · [种子82密集结果](../../../runs/20261123/EXP-INV-025_202611232330/replay/seed_20262382/verified_matrix.json) · [种子83密集结果](../../../runs/20261123/EXP-INV-025_202611232330/replay/seed_20262383/verified_matrix.json)

| 输入条件 | 种子 20262381 确认 / 64 | 种子 20262382 确认 / 64 | 种子 20262383 确认 / 64 |
|---|---:|---:|---:|
| B4–B5 / 0.57 | 0 | 4 | 0 |
| B4–B5 / 0.60 | 0 | 2 | 2 |
| B7–B8 / 0.57 | 2 | 2 | 3 |
| B7–B8 / 0.59 | 0 | 3 | 3 |

同带对、相同噪声下改变频率，输出掩膜平均改变约0.7%–2.9%的像素；该现象说明输出受条件影响，但不能单独证明物理目标控制。基于81点粗筛的配对比较中，种子82在三个目标上略偏向对应输入，种子83有三个目标略偏向另一频率输入；种子81的配对没有区分。不同目标之间样本共享，以上比较是探索性诊断。[结构变化](../../../runs/20261123/EXP-INV-025_202611232330/sample_geometry_diagnostic.json) · [逐对比较](../../../runs/20261123/EXP-INV-025_202611232330/coarse_paired_frequency_comparison.json)

v51开发集在以上四个条件分别有174、89、138和102个可靠覆盖结构；该数量包含主、次认证带对，并按数值不确定度收紧。B4 / 0.57及 B7 / 0.59所在的窄频段从训练条件和验证损失抽样中留出，覆盖这些频率的结构仍可配其他频率出现，因此这是**条件频率留出**，不是未见形貌测试。[数据支持](../../../runs/20261123/EXP-INV-025_202611232330/evaluation_condition_data_support.json)

扩充626个开发晶胞后的匹配预算对照正在进行，用于判断增加数据是否改善上述结果。该试点的两带对检查不代表九带对连续频率或最大相对带宽设计已完成。[扩充数据对照](../../../experiments/research/EXP-INV-026-扩充开发数据配对试点.md)
