---
title: EXP-INV-057 B8 末步开隙引导配对试点
summary: 单种子同噪声配对中，末步引导交付 1/64 确认覆盖，控制组 0/64。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-10
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-INV-057
evidence_level: solver_replay
evidence_date: 2026-12-10
evidence_scope: 单个训练种子、64 组固定噪声的有无引导配对及一例 WSL 独立复核
dataset_scope: EXP-INV-052 七母系检查点与开发噪声
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261209/EXP-INV-057_202612092331
---

<!--
  Record the B8 paired final-step width-guidance pilot.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-057 B8 末步开隙引导配对试点

**训练种子 20262381 的固定开发噪声中，末步开隙引导得到 1/64 张确认覆盖 0.80，未引导控制组为 0/64。** 此为单种子开发试点，不能据此认定三个独立批次稳定交付或频率控制成功。[冻结规格](../../../experiments/research/EXP-INV-057-B8末步开隙引导配对试点.md) · [逐候选带边](../../../runs/20261209/EXP-INV-057_202612092331/dense_candidates.csv)

| 方法 | 确认命中 | 确认未中 | 目标未判定 | 确认开隙 | 确认闭合 | 开隙未判定 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 无引导 | 0 | 58 | 6 | 8 | 49 | 7 |
| 末步开隙引导 | 1 | 57 | 6 | 10 | 49 | 5 |

唯一确认解为编号 7：密集 MPB 带隙 0.796796–0.810129，目标裕量 0.003204，总不确定度 0.000250。同编号控制组带隙为 0.807537–0.812590，确认未覆盖目标。两张晶胞相差 8 个像素。[同噪声晶胞与带边](../../../runs/20261209/EXP-INV-057_202612092331/figures/noise07_paired.png) · [配对结果](../../../runs/20261209/EXP-INV-057_202612092331/paired_by_noise.csv)

两组使用同一七母系检查点、初始噪声和后验随机流；控制组连续输出逐值重放既有样本。引导仅作用于 `t=0`，采用截断 15 的局部带宽梯度和最多 8 个界面像素；每条噪声只输出一张，没有候选筛选。63 张改变 8 像素、1 张未改变。64 对的目标裕量变化中位数为 +0.002144，57 对两端均通过数值门；该中位数是批内描述，不是跨种子收益估计。[采样身份](../../../runs/20261209/EXP-INV-057_202612092331/sampling_validation.json) · [配对摘要](../../../runs/20261209/EXP-INV-057_202612092331/paired_analysis.json)

编号 7 的 WSL Ubuntu `meep_env` 独立密集复核与远端两侧带边逐值一致，确认覆盖。远端和 WSL 合计预留 105.33 分配 CPU 小时，实际分配 39.11 CPU 小时；5090 配对采样约 0.065 GPU 卡时。按掩膜哈希和求解协议复用 68 个不同掩膜的频谱，新增 59 张密集频谱。[独立复核](../../../runs/20261209/EXP-INV-057_202612092331/wsl_crosscheck.json) · [成本](../../../runs/20261209/EXP-INV-057_202612092331/costs.json) · [缓存核验](../../../runs/20261209/EXP-INV-057_202612092331/cache_index_audit.json)

单种子门通过后，按冻结的独立噪声对三个训练种子各生成 64 张，要求每批至少一个确认解；再验证 0.76↔0.80 和既有 B2/B3 双向调频。高截断代理存在真实方向反例，最终判定仍以密集 MPB 为准。[三种子复验规格](../../../experiments/research/EXP-INV-058-B8末步引导三种子复验.md) · [代理方向检查](EXP-INV-055-B8高截断剩余配对检查.md)