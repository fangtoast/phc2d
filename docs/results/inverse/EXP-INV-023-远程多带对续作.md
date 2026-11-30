---
title: EXP-INV-023 远程多带对续作
summary: 远程续作的 M9 密网格 MPB 复核覆盖 8/9 个带对，B7–B8 未通过。
page_type: evidence
status: draft
audience: 研究负责人、实验复核者
owner: fangtoast
last_reviewed: 2026-11-23
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-INV-023
planning_sync: completed
planning_ref: docs/inverse/planning/README.md
evidence_level: solver_replay
evidence_date: 2026-11-20
evidence_scope: N40 多批次采样与 M9 密网格 MPB 复核，九带对目标中八个通过
dataset_scope: 本实验冻结的九组相邻带对目标及本轮远程模型产生的候选
validation_backend: mixed
evidence_status: blocked
source_artifacts:
  - runs/20261119/EXP-INV-023_remote_evidence/mpb_summary.json
---

# EXP-INV-023：远程多带对续作

已核对[逆向规划中的对应事项](../../inverse/planning/README.md)。

## 结论

远程 N40 训练和 M9 replay 已完整接通。当前同一条件模型在九个相邻带对中有 **8/9** 个带对至少得到一个完整 BZ MPB 通过样本；B7–B8 在多轮候选、不同随机种子、目标频率条件、只指定带对条件和高裕量训练结构审计下仍未通过，因此本实验尚未完成九带对验收。

## 训练与采样

| 阶段 | 证据 | 状态 |
|---|---|---|
| prior 几何训练 | N40 `prior_r2`，60 epoch；几何有效率多次超过 0.96，唯一率 1.0，但自动稳定性门未通过 | 保留为失败诊断 |
| 条件训练 | `conditional_r1`，200 epoch，balanced validation score 0.01657 | 完成 |
| 条件续训 | `conditional_r2`，200 epoch，从 r1 checkpoint 继承 | 完成，未改善 B5/B7 |
| 候选采样 | seed 20261119/20/21/22/23，多轮 64–512 候选 | 完成 |

## MPB replay

| 带对 | 当前结果 |
|---|---:|
| B1–B2 | 通过 |
| B2–B3 | 通过 |
| B3–B4 | 通过 |
| B4–B5，目标 0.57 | 通过 |
| B5–B6 | 通过 |
| B6–B7 | 通过 |
| B7–B8 | 未通过 |
| B8–B9 | 通过 |
| B9–B10 | 通过 |

所有通过判断来自 M9 MPB 的密 BZ、局部极值和 resolution 复核；代理分数不计为通过。逐轮结果保存在 [`EXP-INV-023_remote_evidence`](../../../runs/20261119/EXP-INV-023_remote_evidence/)；机器汇总见 [`mpb_summary.json`](../../../runs/20261119/EXP-INV-023_remote_evidence/mpb_summary.json)。

## 解释与下一步

B7–B8 的失败在多轮不同候选、pair-only 条件采样、带对加权续训和 81 点正例的 dense-BZ 审计后仍然重复；高裕量训练结构的前 6 个 dense-BZ 复核均未通过。当前证据表明旧的 81 点正例标签不足以支撑 B7 完整 BZ 目标。下一阶段必须先补充 dense-BZ 标签或更换几何族，再重新训练和 replay。
