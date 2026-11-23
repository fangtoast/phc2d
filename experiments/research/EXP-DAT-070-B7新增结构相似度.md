---
title: EXP-DAT-070 B7 新增结构相似度
summary: 核查新增目标结构与现有 B7 晶胞的近重复关系。
page_type: plan
status: draft
audience: 数据与生成式逆向研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-064, EXP-DAT-068]
---

# EXP-DAT-070 B7 新增结构相似度

EXP-DAT-064 新增40个可靠覆盖 B7 / 0.57 的开发晶胞。对加入该批后的 B7 主带对开发数据，以周期平移、旋转和镜像对齐，检查像素差不超过40的近似关系；统计目标晶胞的来源组、近似连通组和每组最多计5个的有效数量。[配置](../../configs/research/exp_dat_070_b7_similarity.yaml)

此计算复用已有掩膜，不重新运行 MPB。近似连通组仅识别严格阈值下的局部几何相似，不能等同于完整形貌分类；测试与验证数据不参与本次开发侧统计。
