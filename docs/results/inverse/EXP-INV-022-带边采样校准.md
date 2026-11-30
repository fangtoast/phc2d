---
title: EXP-INV-022 带边采样校准
summary: 一个 B3–B4 开发晶胞在 9×9 网格上覆盖 0.471，加密采样和局部细化后上带边降至 0.469357。
page_type: evidence
status: draft
audience: 逆向设计研究者、实验执行者
owner: fangtoast
last_reviewed: 2026-11-17
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-022
planning_sync: completed
planning_ref: docs/inverse/planning/README.md
evidence_level: solver_replay
evidence_date: 2026-11-17
evidence_scope: 两个开发结构的带边采样与分辨率校准
dataset_scope: B3–B4 和 B4–B5 各一个开发结构
validation_backend: wsl_mpb
evidence_status: pilot
source_artifacts:
  - runs/20261117/EXP-INV-022_multiband_202611172130
---

<!--
  Development-only numerical calibration evidence for EXP-INV-022.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-022 带边采样校准

已核对[逆向规划中的对应事项](../../inverse/planning/README.md)。

**B3–B4 的 81 点训练标签不能直接判定目标频率 0.471 的物理成功。** 在一个开发结构上，同一 MPB resolution 128 下，9×9 采样得到带边 0.457475–0.474371，而加入 17×17、25×25 网格及局部细化后得到 0.458159–0.469357；0.471 不再位于采样带隙内。17×17 到 25×25 的最大带边变化约 0.001422，超过预设 0.0005 门。[B3–B4 原始校准](../../../runs/20261117/EXP-INV-022_multiband_202611172130/calibration_b3/refinement.json)。

作为对照，B4–B5 的一个训练结构在同一协议下，最终带边约为 0.560371–0.581632；所检查的采样变化为零，resolution 128、160、192 的带边最大相邻变化约 0.000241，数值门通过且覆盖 0.57。[B4–B5 原始校准](../../../runs/20261117/EXP-INV-022_multiband_202611172130/calibration_b4/refinement.json)。

这两个结构用于**开发协议校准**，不是生成模型的验收候选，也不能代表同带对的全部结构。采样结果是有限网格与局部极值证据；resolution 的高阶比较只在已定位带边 k 点进行。

下一步沿用已有计算追加 33×33 网格和局部细化，并对 B3–B4 的训练、验证邻域进行密网格检查。只有采样和分辨率变化均不超过 0.0005 的冻结协议，才用于最终候选的 MPB 复核。相关目标选择仍由开发集决定，不读取测试集。[实验合同](../../../experiments/research/EXP-INV-022-两阶段多带对扩散.md)。
