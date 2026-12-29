---
title: EXP-INV-066 B8 多步引导代理偏差诊断
summary: 同网格代理中点偏高，冻结编号划分上的偏差修正明显降低验证误差。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-10
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-066
evidence_level: solver_replay
evidence_date: 2026-12-10
evidence_scope: 单训练种子、两个输入频率各 64 张输出的冻结编号划分
dataset_scope: EXP-INV-065 的双频生成输出
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261210/EXP-INV-066_202612101027
---

<!--
  Record held-out noise diagnostics of B8 proxy bias.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-066 B8 多步引导代理偏差诊断

**代理带边中点相对同网格 MPB 整体偏高约 0.012–0.013；按冻结编号估计的偏差修正，在其余编号上将两个输入频率的平均绝对中点误差均降低约 82%，通过预设小试门。** 此结果仅支持进一步生成实验，不是物理目标覆盖的验收。[冻结规格](../../../experiments/research/EXP-INV-066-B8多步引导代理偏差诊断.md) · [逐候选带边](../../../runs/20261210/EXP-INV-066_202612101027/predictions.csv)

| 输入频率 | 校准编号有效数 | 验证编号有效数 | 校准偏差中位数 | 验证 MAE：修正前 → 修正后 |
| --- | ---: | ---: | ---: | --- |
| 0.76 | 32 | 30 | +0.012008 | 0.012791 → 0.002268 |
| 0.80 | 32 | 26 | +0.013197 | 0.013213 → 0.002441 |

编号 0–31 用于估计偏差，32–63 用于检验；两频率使用相同编号划分。参考为已有物理求解的同一 9×9 波矢网格，密集带边另行保存在逐候选证据中。确认闭隙的晶胞也参与中点误差诊断，不能把其带边中点称作真实带隙中心。0.76 的 17 个确认开隙中，7 个在目标下方、8 个在目标上方；0.80 的 15 个确认开隙中分别为 8、4 个。[统计结果](../../../runs/20261210/EXP-INV-066_202612101027/results.json)

实验复用 [EXP-INV-065](EXP-INV-065-B8多步开隙与中心引导试点.md) 的全部频谱，没有新增 MPB；RTX 5090 计算保守计约 0.035 GPU 卡时、0.071 分配 CPU 小时。[成本](../../../runs/20261210/EXP-INV-066_202612101027/costs.json)

下一步将冻结的频率对应偏差用于代理目标位置，在独立新噪声上与未修正方法配对，并以密集 MPB 和原保守区间检验。该单种子开发编号划分不替代独立种子复验。
