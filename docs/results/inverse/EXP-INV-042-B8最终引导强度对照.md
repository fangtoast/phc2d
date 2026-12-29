---
title: EXP-INV-042 B8 最终引导强度对照
summary: 0.80 强度在开发批为 0/64 确认覆盖，代表晶胞 WSL 与 M9 带边一致。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-09
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-042
evidence_level: solver_replay
evidence_date: 2026-12-09
evidence_scope: 20262381 单检查点与 64 条开发噪声及一张 WSL 独立复核
dataset_scope: EXP-DAT-195/v51，B8–B9，目标频率 0.80
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261209/EXP-INV-042_202612090316
  - runs/20261209/EXP-INV-041_202612090211
  - runs/20261209/EXP-INV-040_202612090133
  - runs/20261208/EXP-INV-037_202612081007
---

<!--
  Record the final paired B8 guidance-strength development pilot.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-042 B8 最终引导强度对照

**单步引导上限提高到 0.80 后，M9 密集 MPB 在 64 张原始输出中确认命中 0 张、确认未中 58 张、未判定 6 张。** 此批噪声已用于开发选择，不是独立成功率估计；最接近目标的 #23 经 WSL 独立复核，上下带边与 M9 逐值一致，仍确认未中。按预定停止条件，不再继续增加这一引导强度。[实验规格](../../../experiments/research/EXP-INV-042-B8最终引导强度开发对照.md) · [逐编号四档对照](../../../runs/20261209/EXP-INV-042_202612090316/paired_strength.csv) · [独立复核](../../../runs/20261209/EXP-INV-042_202612090316/wsl_crosscheck.json)

| 单步上限 | 确认命中 | 确认未中 | 目标未判定 | 确认开隙 | 确认闭隙 | 开隙未判定 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 无引导 | 0 | 58 | 6 | 7 | 50 | 7 |
| 0.04 | 0 | 59 | 5 | 7 | 51 | 6 |
| 0.20 | 0 | 59 | 5 | 7 | 51 | 6 |
| 0.80 | 0 | 58 | 6 | 7 | 51 | 6 |

四档共享续训前检查点、初始噪声与后验随机流。0.80 档的 64 张掩膜均不同于无引导，每张改变 1–23 像素；零引导逐值重放一致。#23 的 B9 下沿依次为 0.798292、0.798946、0.799290、0.799114，四档均确认未覆盖 0.80。最后两档的下沿差异小于两次求解不确定度之和，不能据此认定物理带边显著下降。[配对摘要](../../../runs/20261209/EXP-INV-042_202612090316/paired_strength_summary.json) · [重放核对](../../../runs/20261209/EXP-INV-042_202612090316/sampling_validation.json)

按掩膜与求解协议去重，新增 62 张 M9 频谱，复用 2 张；M9 预留 101.33、实际分配 51.60 CPU 小时，WSL 预留 4、实际分配 2.15 CPU 小时，合计 53.75。WSL 首次触及单次超时，续算复用全部四档已完成网格，并计入两次耗时；采样及代理诊断共 0.0513 GPU 卡时。[算力账目](../../../runs/20261209/EXP-INV-042_202612090316/costs.json)

补充探索复用了 EXP-INV-037、039 的 256 个生成晶胞及其 9×9 MPB 网格频谱，比较三个既有正向检查点。相对同一网格带边，K5 的 B8/B9 平均绝对误差为 0.00749/0.00977，F50 为 0.00775/0.00716，K20 为 0.07586/0.02470；这些是生成分布上的回顾性代理误差，不是密集带边验收。误差与本任务所需的千分量级裕量相比偏大，不能直接依赖这些代理判定覆盖。[逐晶胞代理比较](../../../runs/20261209/EXP-INV-042_202612090316/proxy_diagnostic/results.json)

代理的局部变化方向与绝对误差应分别看。在同一开发批中，0.80 引导相对无引导的物理带边变化超过两次求解不确定度之和时，K5 代理与 MPB 的变化方向在 B8 为 45/45、B9 为 49/49；计数仅包含各带边可分辨的配对，并非独立泛化检验。[逐编号方向与判定](../../../runs/20261209/EXP-INV-042_202612090316/paired_strength.csv)

对旧检查点的原始训练计划补充母系审计：80 个认证覆盖 0.80 的开发母系中，53 个存在留出窗外可抽样的 B8 区间且均有实际 B8 抽样；其余 27 个没有这样的区间。裕量至少 0.001 的 63 个母系中，45 个可抽样。这些母系仍可能以其他带对参与训练，此处只判断 B8 条件。盘点 `data/generated` 中直接以 B8 命名的 36 个认证归档，没有找到这 27 个母系可在留出窗外抽样的认证晶胞；其他归档来源未穷尽。[母系与实际抽样](../../../runs/20261209/EXP-INV-042_202612090316/proxy_diagnostic/geometry_audit.json) · [归档盘点](../../../runs/20261209/EXP-INV-042_202612090316/proxy_diagnostic/existing_certificates_inventory.json)

**下一步：** 检验未曝光母系能否通过认证变形获得留出窗外的 B8 训练条件。保留原母系划分和封存窗口，并将依据 0.80 开发目标选择母系的过程明确记录。频率窗两侧整体有实际训练曝光，重采样已有可用母系本身不能补上这 27 个母系的 B8 曝光缺口。[频率曝光审计](EXP-INV-037-B8同噪声权重对照.md) · [变形小试](../../../experiments/research/EXP-INV-043-B8未曝光母系窗口外变形.md)
