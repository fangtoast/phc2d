---
title: EXP-INV-037 B8 同噪声权重对照
summary: 旧权重在单种子同噪声对照中确认覆盖 1/64，在三种子独立复验中交付 2/3 批。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-08
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-INV-037
evidence_level: solver_replay
evidence_date: 2026-12-08
evidence_scope: 单种子 64 个同噪声编号，三个训练种子各 64 张新噪声晶胞，四次 WSL 独立复算，以及留出窗两侧的训练抽样审计
dataset_scope: EXP-DAT-195/v51
validation_backend: mixed
evidence_status: completed
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261208/EXP-INV-037_202612080905
  - runs/20261208/EXP-INV-037_202612081007
---

<!--
  Record the B8 paired checkpoint replay.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-037 B8 同噪声权重对照

**旧权重在 EXP-INV-034 的同一批噪声上交付 1 张覆盖 0.80 的晶胞，当前权重交付 0 张。** 对照固定训练种子 20262381 和 64 个原始候选。两个检查点的初始噪声逐值相同，四个子批的后验随机流终态相同。当前权重的连续与二值终点均逐值复现存档，密集频谱直接复用。[实验规格](../../../experiments/research/EXP-INV-037-B8同噪声权重对照.md) · [配对采样核验](../../../runs/20261208/EXP-INV-037_202612080905/sampling_validation.json)

| 权重 | 确认命中 | 确认未中 | 目标未判定 | 确认开隙 | 确认闭合 | 开隙状态未判定 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 续训前 | 1 | 59 | 4 | 9 | 50 | 5 |
| 续训后 | 0 | 60 | 4 | 10 | 48 | 6 |

旧权重的噪声编号 4 产生带隙 0.799561–0.807810，目标裕量 0.000439，总不确定度 0.000307。M9 与 WSL Ubuntu `meep_env` 独立复算得到相同带边。同编号的当前权重输出确认闭合，两张掩膜相差 267 个像素。旧权重另有 7 张确认开隙且未覆盖目标，6 张的目标低于带隙，1 张的目标高于带隙。当前权重对应数量为 6 张和 4 张。[逐编号证据](../../../runs/20261208/EXP-INV-037_202612080905/paired_candidates.csv) · [编号 4 晶胞与带边](../../../runs/20261208/EXP-INV-037_202612080905/paired_noise_04.png) · [WSL 复算](../../../runs/20261208/EXP-INV-037_202612080905/wsl_crosscheck.json)

64 张旧版掩膜完成 M9 密集求解，WSL 独立复算其中 1 张。两处合计预留 103.33 CPU 小时，实际分配 38.92 CPU 小时。采样与逐值复现共占 0.0182 GPU 卡时。[算力账目](../../../runs/20261208/EXP-INV-037_202612080905/costs.json)

<a id="三组独立新噪声"></a>

## 三组独立新噪声

**旧权重在三批新噪声中交付 2 批，稳定交付门未达到。** 每个训练种子用独立冻结的采样种子生成 64 张。20262381 这批确认开隙且最接近目标的编号 23 的上沿为 0.798292，低于 0.80。[复验配置](../../../configs/research/exp_inv_037_b8_paired_checkpoints.yaml) · [逐候选证据](../../../runs/20261208/EXP-INV-037_202612081007/dense_candidates.csv)

| 训练种子 | 采样种子 | 确认命中 | 确认未中 | 未判定 | 去重确认解 |
| --- | --- | ---: | ---: | ---: | ---: |
| 20262381 | 20264211 | 0 | 58 | 6 | 0 |
| 20262382 | 20264311 | 2 | 58 | 4 | 2 |
| 20262383 | 20264411 | 2 | 60 | 2 | 2 |

三批的代表晶胞各在 WSL 独立复算一次，三个样本的带边均与 M9 逐值一致。复验合计预留 310 分配 CPU 小时，实际分配 120.85 CPU 小时，采样占 0.0258 GPU 卡时。0.76 与 0.80 的交叉评分以三批稳定交付为进入条件。[复核记录](../../../runs/20261208/EXP-INV-037_202612081007/wsl_crosscheck.json) · [代表晶胞、带边和批次计数](../../../runs/20261208/EXP-INV-037_202612081007/three_seed_cells_edges_and_counts.png) · [算力账目](../../../runs/20261208/EXP-INV-037_202612081007/costs.json)

## 留出窗两侧的训练抽样

0.80 的中心留出窗为 0.795–0.805。下侧 0.785–0.795 和上侧 0.805–0.815 分别有 107 和 108 个独立可抽样母系，两侧可训练频率连续覆盖各自区间。原训每种子的实际抽样量分别为 44,625–44,773 次和 40,132–40,379 次，续训分别为 4,372–4,494 次和 3,942–4,075 次。按 0.002 细分，两侧每个小区间均有抽样，中心窗保持零抽样。当前审计未定位到支持条件重采样对照的具体曝光空档。[母系与带隙宽度](../../../runs/20261208/EXP-INV-037_202612081007/condition_support_audit/eligible_support.csv) · [实际抽样](../../../runs/20261208/EXP-INV-037_202612081007/condition_support_audit/actual_exposure.csv) · [细分箱抽样](../../../runs/20261208/EXP-INV-037_202612081007/condition_support_audit/fine_bins/actual_exposure.csv) · [曝光曲线](../../../runs/20261208/EXP-INV-037_202612081007/condition_support_audit/flank_exposure.png)

B8 两侧可抽样母系的认证带隙宽度中位数为 0.00926 和 0.00981。B3–B4 / 0.49 在相同偏移区间对应 0.02802 和 0.02723。[逐区间统计](../../../runs/20261208/EXP-INV-037_202612081007/condition_support_audit/eligible_support.csv)
