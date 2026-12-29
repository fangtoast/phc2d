---
title: EXP-INV-051 B8 新增母系子代
summary: 三个新增开发母系的五张子代获得窗口外可训练频段，代表晶胞经独立复核。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-09
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-051
evidence_level: solver_replay
evidence_date: 2026-12-09
evidence_scope: 四个新增开发母系的八张固定子代与 M9 密集频谱
dataset_scope: EXP-DAT-195/v51，B8–B9，保留原划分及封存窗
validation_backend: mixed
evidence_status: completed
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261209/EXP-INV-051_202612091742
---

<!--
  Record the additional B8 lineage certification pilot.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-051 B8 新增母系子代

**三个此前没有 B8 条件抽样的开发母系共获得五张窗口外可训练子代，达到母系数量前置条件。** 第四个母系的两张未达到条件；代表晶胞经 WSL 独立复核，与 M9 带边一致，窗口外区间条件成立。[实验规格](../../../experiments/research/EXP-INV-051-B8扩充未曝光母系.md) · [逐张带边](../../../runs/20261209/EXP-INV-051_202612091742/candidate_results.csv) · [独立复核](../../../runs/20261209/EXP-INV-051_202612091742/wsl_crosscheck.json)

| 母系 | 向外子代 | 向内子代 | 窗口外可训练区间 |
| --- | --- | --- | --- |
| field:1208452385 | 数值未收敛 | 确认开隙 | 向内 0.805000–0.813699 |
| F10:7578 | 确认开隙但无窗外区间 | 数值未收敛 | 无 |
| F50:22978 | 确认开隙 | 确认开隙 | 向外 0.791375–0.795000；向内 0.805000–0.809037 |
| K5:3260 | 确认开隙 | 确认开隙 | 向外 0.793223–0.795000；向内 0.805000–0.806526 |

频段先按总误差收紧、再去除 10% 内缘并避开封存窗；表中为展示精度，正式条件生成须避开封存窗边界。代表 `field:1208452385` 向内子代对 0.80 的目标判定为未判定，其窗口外区间与目标覆盖是不同结论。[晶胞与带边图](../../../runs/20261209/EXP-INV-051_202612091742/candidate_edges.png)

八张子代均保持两相周期连通分量数；对 1,800 张验证及测试掩膜的 1% 像素周期对齐审计无匹配，对 7,215 张开发掩膜只与各自母系近匹配。四个母系在 EXP-INV-047 的 B8 训练位置均为零抽样；母系根据 0.80 开发目标选取，并非结构盲选。[划分审计](../../../runs/20261209/EXP-INV-051_202612091742/split_audit/result.json) · [开发集审计](../../../runs/20261209/EXP-INV-051_202612091742/development_near_duplicate_audit.json) · [母系审计](../../../runs/20261209/EXP-INV-051_202612091742/parent_audit.json)

本轮 M9 分配 4.39 CPU 小时，包含两项划分审计和 WSL 独立复核后合计 5.42 分配 CPU 小时；没有训练或 GPU 采样。下一步按冻结的四母系与七母系配对试点检验纯噪声交付。[资源账目](../../../runs/20261209/EXP-INV-051_202612091742/costs.json) · [后续试点](../../../experiments/research/EXP-INV-052-B8母系多样性配对试点.md)
