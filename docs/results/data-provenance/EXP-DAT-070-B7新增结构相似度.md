---
title: EXP-DAT-070 B7 新增结构相似度
summary: 核查新增 B7 目标晶胞与已有结构的近重复关系。
page_type: evidence
status: draft
audience: 数据与生成式逆向研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-070
evidence_level: data_acceptance
evidence_date: 2026-11-21
evidence_scope: 开发集 v57 的 B7 主带对与试点 v3 分配
dataset_scope: 206 个 B7 已复核硬二值晶胞
validation_backend: not_applicable
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-070_202611212150
---

# EXP-DAT-070 B7 新增结构相似度

开发集 v57 的 B7 主带对有206个晶胞，其中83个可靠覆盖0.57，来自73个记录来源组。按周期对齐后40像素近似阈值，这83个目标晶胞落入67个连通组；每组最多计5个时可计76个。[完整检查](../../../runs/20261121/EXP-DAT-070_202611212150/summary.json)

均衡试点 v3 训练侧预留的40个 B7 / 0.57 晶胞均来自新增批次，属于40条记录母系和40个上述近似连通组。[试点审计](../../../runs/20261121/EXP-DAT-070_202611212150/pilot_b7_target_audit.json) 连通组只描述1%像素差阈值，不等同于40种完整形貌类别。
