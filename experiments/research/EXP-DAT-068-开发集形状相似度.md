---
title: EXP-DAT-068 开发集形状相似度
summary: 按带对统计来源组与周期对齐后的近重复结构。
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
related_results: [EXP-DAT-045, EXP-DAT-063]
---

# EXP-DAT-068 开发集形状相似度

对固定的开发数据版本，逐带对统计唯一晶胞和记录来源组；在允许周期平移、正方晶格旋转与镜像对齐后，统计像素差不超过1%的一对结构，进而报告近似关系的连通分组。[配置](../../configs/research/exp_dat_068_development_similarity.yaml)

计算使用已有二值掩膜，不重新求解 MPB。来源组数不是独立形貌族数；1% 阈值只识别非常相近的像素图，连通关系也不是严格的物理分类。保留阈值、数据哈希、逐对匹配和分组，供后续扩展形状多样性分析。
