---
title: EXP-INV-023 远程多带对续作
summary: 远程 N40 两阶段 Diffusion、候选采样和 M9 MPB replay 的当前证据与未通过带对。
page_type: result
status: draft
audience: 研究负责人、实验复核者
owner: fangtoast
primary_layer: L3
experiment_id: EXP-INV-023
---

# EXP-INV-023：远程多带对续作

## 结论

远程 N40 训练和 M9 replay 已完整接通。当前同一条件模型在九个相邻带对中有 **7/9** 个带对至少得到一个完整 BZ MPB 通过样本；B5–B6 和 B7–B8 在多轮候选、不同随机种子、目标频率条件和只指定带对条件下仍未通过，因此本实验尚未完成九带对验收。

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
| B5–B6 | 未通过 |
| B6–B7 | 通过 |
| B7–B8 | 未通过 |
| B8–B9 | 通过 |
| B9–B10 | 通过 |

所有通过判断来自 M9 MPB 的密 BZ、局部极值和 resolution 复核；代理分数不计为通过。逐轮结果保存在 [`EXP-INV-023_remote_evidence`](../../../runs/20261119/EXP-INV-023_remote_evidence/)；机器汇总见 [`mpb_summary.json`](../../../runs/20261119/EXP-INV-023_remote_evidence/mpb_summary.json)。

## 解释与下一步

B5–B6 和 B7–B8 的失败在五轮不同候选和一次 pair-only 条件采样后仍然重复，当前更像是条件模型对这两个目标的可生成分布不足，而不是 MPB 数值不稳定。继续增加同一 checkpoint 的候选不会自动升级结论；下一阶段应针对这两个带对补充物理正例或做带对加权的条件续训，再进行独立 M9 replay。
