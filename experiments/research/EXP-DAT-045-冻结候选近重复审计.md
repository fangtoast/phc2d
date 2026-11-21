---
title: EXP-DAT-045 冻结候选近重复审计
summary: 检查冻结验证和测试候选与已知几何及彼此的周期对齐近重复。
page_type: plan
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-042]
---

# EXP-DAT-045 冻结候选近重复审计

对 EXP-DAT-042 的512个已冻结候选，在整胞周期平移、正方晶格旋转和镜像中取最小逐像素汉明距离。分别比较55,391个已知参考掩膜与其他冻结候选；最大距离预设为栅格总像素的1%，在64×64栅格上取40个像素。候选与已用参考或其他划分存在阈值内匹配时，标为待隔离；同划分内匹配需作为相关谱系处理。[配置](../../configs/research/exp_dat_045_near_duplicate_screen.yaml)

该阈值是操作性筛查，不等同于全部形貌相似性的证明；未被阈值命中的结构仍可能在参数族或拓扑上相关。审计仅使用几何与冻结划分，不使用测试物理标签。入库前保留完整近匹配列表和原始掩膜身份，禁止重新划分以消除冲突。
