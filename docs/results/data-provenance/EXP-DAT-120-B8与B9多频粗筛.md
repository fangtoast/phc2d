---
title: EXP-DAT-120 B8与B9多频粗筛
summary: 高阶带对四组独立候选粗筛和硬掩膜变化诊断。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-DAT-120
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 1024个候选81点MPB，255个粗开隙候选密集复核中
dataset_scope: B8与B9的四组固定频率PWE引导开发候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-120_202611220720
---

# EXP-DAT-120 B8与B9多频粗筛

四组各256个独立母体的引导后代通过既定筛重并完成81点 MPB，255个在各自目标带对粗开隙，正在密集复核；B9 两组尚无粗覆盖各自目标频率的候选。[逐候选粗算](../../../runs/20261122/EXP-DAT-120_202611220720/coarse_summary.json)

| 带对及引导频率 | 候选 | 粗开隙 | 粗覆盖自身目标 | 与自身母体完全相同 |
|---|---:|---:|---:|---:|
| B8 / 0.76 | 256 | 73 | 1 | 10 |
| B8 / 0.82 | 256 | 88 | 6 | 17 |
| B9 / 0.78 | 256 | 51 | 0 | 149 |
| B9 / 0.88 | 256 | 43 | 0 | 181 |

B9 的二值结果经常与其母体完全一致，说明本批参数的硬掩膜变化有限；这些观察尚不能单独确定原因。按预定规则保留自身母体相同或相近的候选，下一步比较 PWE 截断及引导设置，并以相同候选和 MPB 标签检验调整效果。粗覆盖不等于可靠覆盖，也不是生成器命中率。[硬掩膜诊断](../../../runs/20261122/EXP-DAT-120_202611220720/hard_change_diagnostics.json) · [实验方案](../../../experiments/research/EXP-DAT-120-B8与B9多频独立场补样.md)
