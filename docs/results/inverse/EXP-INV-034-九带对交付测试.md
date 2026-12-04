---
title: EXP-INV-034 九带对固定预算交付
summary: 九个相邻 TE 带对的仅开隙任务均在三种子交付。18 个指定频率任务中有 13 个在三种子交付。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-04
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-034
evidence_level: solver_replay
evidence_date: 2026-12-04
evidence_scope: 九个相邻 TE 带对的 27 个请求、三训练种子、固定每批 64 个未筛选候选
dataset_scope: EXP-DAT-195/v51 与六份冻结的周期 U-Net 检查点
validation_backend: mixed
evidence_status: completed
planning_ref: docs/inverse/planning/README.md
planning_sync: completed
source_artifacts:
  - runs/20261204/EXP-INV-034_202612041213
---

<!--
  Record the fixed-budget, three-seed inverse-design delivery result.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-034 九带对固定预算交付

**九个相邻带对都能在三个种子开出 TE 带隙。** 指定频率模型共交付 44/54 批，18 个频率任务中有 13 个三批都交付。B6–B7 / 0.63、B8–B9 / 0.76、B9–B10 / 0.82 和 0.85 只有部分种子交付。B8–B9 / 0.80 的 192 个候选中有 182 个确认不命中、10 个未判定。两个 B8–B9 的指定频率任务中有 304/384 个确认闭合。[九带对总表及历史参照](../../reports/前十条TE能带逆向设计测试报告.md) · [逐批结果](../../../runs/20261204/EXP-INV-034_202612041213/by_seed.csv)

同一噪声编号做交叉评分后，B2–B3、B3–B4 在两个切换方向上都显示可重复的频率控制收益。B1–B2 的 0.32 方向在三个种子也达到该标准。相同任务的检索加变形仍是有标签开发库条件下的工程对照。后续改模型时优先检查 B8–B9 的开隙生成，并用 B2–B3 和 B3–B4 检查频率控制回退。[配对评分](../../../runs/20261204/EXP-INV-034_202612041213/results.json) · [开发库引导对照](EXP-INV-027-U-Net主请求扩域.md) · [逆向路线图](../../inverse/planning/README.md#generative-design)

5,184 个候选均有密集 MPB，1,185 个确认命中、3,826 个确认不命中、173 个未判定。WSL Ubuntu `meep_env` 的两次独立密集复算核对了一个确认命中和一个确认不命中案例，带边与 M9 逐值一致。本轮新增 4,032 组求解，用量为 3,232.31 分配 CPU 小时和 0.78 GPU 卡时。[逐候选证据](../../../runs/20261204/EXP-INV-034_202612041213/candidate_physical.csv) · [验证记录](../../../runs/20261204/EXP-INV-034_202612041213/acceptance.json) · [成本](../../../runs/20261204/EXP-INV-034_202612041213/costs.json)
