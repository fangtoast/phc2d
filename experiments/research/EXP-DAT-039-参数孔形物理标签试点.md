---
title: EXP-DAT-039 参数孔形物理标签试点
summary: 为DAT009四类参数孔形的分层候选补充全BZ十带MPB标签。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-009]
---

# EXP-DAT-039 参数孔形物理标签试点

从现存 DAT009 几何包的名义单圆、单椭圆、双圆和椭圆加圆四族，各随机选取32个开发晶胞，并排除已知开发及验证掩膜的周期平移和 D4 等价重复。先对128个掩膜求9×9全BZ、10带TE MPB，按九带对分别统计开隙和目标频率覆盖，再对稀缺带对及其目标的候选按固定数值协议密集复核。[配置](../../configs/research/exp_dat_039_parametric_coarse.yaml)

同一原始母体只能贡献一个名义晶胞，参数族来源、生成记录、选样种子、原始几何身份和物理结果均须保留。该试点全部作为开发侧，粗采样开隙不能直接当作稳定带隙，也不作为新生成器的筛选前命中率。
