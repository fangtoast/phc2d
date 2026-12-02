---
title: EXP-INV-027 U-Net 主请求扩域
summary: 17 个主请求的 U-Net 物理回放已完成，十一项新增请求仍有较多未判定候选。
page_type: evidence
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangxiao
last_reviewed: 2026-12-02
reading_time: 5 minutes
primary_layer: L3
experiment_id: EXP-INV-027
planning_sync: completed
planning_ref: docs/inverse/planning/README.md
evidence_level: solver_replay
evidence_date: 2026-12-02
evidence_scope: 17 个主请求的三种子 U-Net 与 MPB 回放
dataset_scope: v51 九千晶胞及母系划分
validation_backend: mixed
evidence_status: completed
source_artifacts:
  - runs/20261201/EXP-INV-027_202612011735
---

<!--
  Main-request U-Net expansion with explicit unresolved outcomes.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-027 U-Net 主请求扩域

**U-Net 在 17 个主请求均已完成固定预算采样和规定的密集复核，但新增请求的未判定数较多。** 每个请求分别由三个种子各生成 64 个候选。下表的确认命中是下界，未判定不能当作失败；各组的已确认命中均通过周期等价去重和与开发库 1% 像素近重复检查。[汇总和身份](../../../runs/20261201/EXP-INV-027_202612011735/unet_main_augmented/overview.json)

| 带对 | 目标频率 | 三种子确认命中／未判定 |
|---|---:|---|
| B1–B2 | 0.29 | 14/33、16/33、13/42 |
| B1–B2 | 0.32 | 8/38、11/38、5/39 |
| B2–B3 | 0.39 | 30/30、32/30、30/29 |
| B2–B3 | 0.43 | 25/31、29/27、29/23 |
| B3–B4 | 0.44 | 31/0、32/0、27/1 |
| B3–B4 | 0.49 | 21/0、23/1、26/1 |
| B4–B5 | 0.54 | 6/2、3/2、4/1 |
| B4–B5 | 0.59 | 5/1、6/2、2/1 |
| B5–B6 | 0.61 | 3/55、10/51、10/53 |
| B5–B6 | 0.64 | 5/57、7/52、10/48 |
| B6–B7 | 0.63 | 1/62、1/60、2/60 |
| B6–B7 | 0.67 | 6/58、3/59、4/58 |
| B7–B8 | 0.56 | 5/4、13/3、16/2 |
| B7–B8 | 0.59 | 15/3、10/1、15/1 |
| B8–B9 | 0.76 | 0/62、3/57、3/60 |
| B8–B9 | 0.80 | 1/60、2/58、3/59 |
| B9–B10 | 0.82 | 1/61、0/64、0/64 |

种子顺序为 20262381、20262382、20262383；合格数量与每组确认命中数相同，但不同组的合格数不可直接相加。B3、B4、B7 的首轮额外复核已按掩膜、带对、目标和协议身份合并，1,152 张掩膜匹配，补入 1,392 条已有评分，三个首轮四格命中矩阵与原结果一致；不需要重新求解。[补齐结果](../../../runs/20261201/EXP-INV-027_202612011735/unet_main_augmented/dense_scores.json) · [首轮诊断](EXP-INV-027-U-Net首轮诊断.md)

除首轮六请求外，还有 1,599 个尚未进行密集复核的掩膜／带对组合。新增带对的同噪声频率差区间包含零且很宽，不能据此判断频率条件的收益大小；八个预留频率的物理结果仍封存。[逐带对配对](../../../runs/20261201/EXP-INV-027_202612011735/unet_main_augmented/)

覆盖 17 个主请求及 8 个预留频率的三种子 U-Net 重采样作业墙钟之和为 955 秒，包含启动及写出开销；三次失败的启动尝试另计 49 GPU 秒。[作业账目](../../../runs/20261201/EXP-INV-027_202612011735/seam_and_roster_accounting.txt) · [失败尝试](../../../runs/20261201/EXP-INV-027_202612011735/unet_roster_failed_accounting.txt) 新请求的粗筛与密集复核使用相同 MPB 协议，主请求密集分片分配约 785.19 CPU 小时、实际约 606.87 CPU 小时，复用了首轮 460 个掩膜／带对密集结果。[账目](../../../runs/20261201/EXP-INV-027_202612011735/unet_main_summary/accounting.txt) 远端求解结果仅经有限 WSL 粗频谱独立抽查，不能称为全部密集复核的 WSL 正式验收。

首轮六请求的直接检索每请求均确认命中 64/64，但与开发库去近重复后合格数均为零；等预算局部变形的确认命中为每请求 60–64/64，通过近重复检查的合格数为 52–60。检索每请求提供一组 64 个候选，不能把它当成三个独立训练种子。[首轮检索物理结果](../../../runs/20261201/EXP-INV-027_202612011735/retrieval_summary/physical_summary.json) · [合格数](../../../runs/20261201/EXP-INV-027_202612011735/retrieval_summary/novelty.json)

**下一步：** 完成同一 17 主请求的检索和等预算局部变形对照，根据配对结论的未判定范围和实际计算预算决定是否补充密集求解。[接缝消融](EXP-INV-027-周期接缝消融.md)未显示可重复收益，未作为成功的新机制进入全量对比。
