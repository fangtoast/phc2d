---
title: EXP-INV-049 B8 可行母系几何距离
summary: 成功与未命中晶胞对认证母系代表的最近距离重叠，不能仅凭接近程度解释交付差异。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-09
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-049
evidence_level: data_acceptance
evidence_date: 2026-12-09
evidence_scope: 320 张已求解原始输出相对 80 个认证开发母系代表的周期 D4 对齐距离
dataset_scope: EXP-DAT-195/v51 开发集及 EXP-INV-037、039、047 原始输出
validation_backend: not_applicable
evidence_status: pilot
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261209/EXP-INV-049_202612091736
---

<!--
  Record the B8 certified-mother geometry distance diagnostic.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-049 B8 可行母系几何距离

**在这组代表晶胞上，成功生成晶胞不总比未命中晶胞更接近已认证可行母系。** 三组确认解中，一张距最近母系代表 0.180，另外两张约 0.237；这与未命中样本的距离范围重叠。因此不能把 20262381 的交付失败简单归结为距离这些代表更远。[冻结规格](../../../experiments/research/EXP-INV-049-B8可行母系几何距离.md) · [逐晶胞距离](../../../runs/20261209/EXP-INV-049_202612091736/candidate_distances.csv)

| 检查点 / 噪声 | 原始晶胞 | 最近代表距离中位数 | 距离最小值 | 确认命中 |
| --- | ---: | ---: | ---: | ---: |
| 旧 20262381 / 20264211 | 64 | 0.2255 | 0.1628 | 0 |
| 旧 20262382 / 20264211 | 64 | 0.2329 | 0.1680 | 1 |
| 旧 20262381 / 20264311 | 64 | 0.2218 | 0.1631 | 0 |
| 旧 20262382 / 20264311 | 64 | 0.2351 | 0.1682 | 2 |
| 高曝光 20262381 / 20263211 | 64 | 0.2131 | 0.1353 | 0 |

距离是二值像素 Hamming 比例，在周期平移和方形 D4 变换下取最小值；每个开发母系仅选一张认证目标裕量最大的代表。高曝光组使用另一批噪声，与旧权重组的中位数不是同噪声配对对照。三组成功案例中，同噪声旧 20262381→20262382 的最近距离分别为 0.1877→0.1802、0.1912→0.2371 和 0.2520→0.2378，方向不统一。此距离不衡量生成轨迹，也不证明或否定其他可行几何位于更近处。[组结果与配对源](../../../runs/20261209/EXP-INV-049_202612091736/results.json) · [原交叉物理结果](EXP-INV-039-B8权重与噪声交叉对照.md)

320 张生成掩膜及对应密集频谱的身份和哈希核验通过，8 对 GPU 对齐距离与既有 CPU 实现一致；零新增 MPB。记录的几何分析进程内时间约 3.7 秒，包含数据检查，不含进程初始化。下一步不能仅按最近代表距离选择模型，应继续检查开隙与目标带边如何随生成机制变化。[身份核验](../../../runs/20261209/EXP-INV-049_202612091736/evidence_audit.json)
