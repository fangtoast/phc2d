---
title: EXP-INV-022 多带对首轮验证
summary: 九个冻结目标中，首轮仅 B1–B2、B2–B3 和 B3–B4 各有生成晶胞通过 MPB 复核。
page_type: evidence
status: draft
audience: 逆向设计研究者、实验执行者
owner: fangtoast
last_reviewed: 2026-11-18
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-INV-022
planning_sync: completed
planning_ref: docs/inverse/planning/README.md
evidence_level: solver_replay
evidence_date: 2026-11-18
evidence_scope: 单种子、多带对条件扩散、每目标 64 个候选和最多 16 个 MPB 粗筛
dataset_scope: 周期去重及跨划分近邻隔离后的 17639 个晶胞
validation_backend: wsl_mpb
evidence_status: pilot
source_artifacts:
  - runs/20261117/EXP-INV-022_multiband_202611172130
---

<!--
  First-round multiband diffusion and MPB replay result.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-022 多带对首轮验证

已核对[逆向规划中的对应事项](../../inverse/planning/README.md)。

**九个相邻带对中，B1–B2、B2–B3 和 B3–B4 各至少有一个生成晶胞通过 MPB 复核；另外六个目标未通过。** B4–B5 的目标 0.57 在首轮的 16 个粗筛候选中没有命中。结果属于单种子 Pilot，不能代表任意频率或所有带对的设计能力。[完整机器记录](../../../runs/20261117/EXP-INV-022_multiband_202611172130/evaluation/results.json)。

| 带对 | 冻结目标频率 a/λ | 16 个候选的粗网格命中数 | 高精度通过数 |
|---|---:|---:|---:|
| B1–B2 | 0.299189 | 2 | 1 |
| B2–B3 | 0.424002 | 2 | 2 |
| B3–B4 | 0.493257 | 1 | 1 |
| B4–B5 | 0.570000 | 0 | 0 |
| B5–B6 | 0.653060 | 0 | 0 |
| B6–B7 | 0.686984 | 0 | 0 |
| B7–B8 | 0.562049 | 0 | 0 |
| B8–B9 | 0.815487 | 0 | 0 |
| B9–B10 | 0.808350 | 0 | 0 |

每个目标生成 64 个候选，几何检查和去重后冻结最多 16 个用于 9×9 MPB 粗筛，再复核目标余量排序前两个。复核协议由两个开发结构校准，包含最高 33×33 网格、局部带边搜索，以及 resolution 128、160、192 的比较；数值变化门为 0.0005。有限网格和局部细化提供的是数值证据，不构成连续 BZ 的数学证明。[协议](../../../runs/20261117/EXP-INV-022_multiband_202611172130/protocol.json)。

第一阶段几何先验训练 35 轮后通过几何门；第二阶段训练 200 轮，按带对均衡验证评分选择第 180 轮检查点。B7–B8 目标正例的高介电填充率中位数约为 0.863，而相同目标的首轮生成结构中位数约为 0.547，提示条件生成存在明显分布偏移。B3–B4 的 41 个训练正例和 41 个验证正例分别来自一个训练种子邻域和一个独立验证种子邻域，结构不同但组内相关性较强，不能视为大量独立几何族证据。[数据划分审计](../../../runs/20261117/EXP-INV-022_multiband_202611172130/conditional_data_final/isolation_audit.json)；[冻结目标和支持数](../../../runs/20261117/EXP-INV-022_multiband_202611172130/conditional_data_final/targets.json)。

下一轮在同一数据划分和目标下，以目标附近正例和跨频率样本混合训练；按相同生成和 MPB 预算重新评价，首轮结果保持独立。是否改善以第二轮真实 MPB 结果为准。
