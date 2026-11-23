---
title: EXP-DAT-150 B3稀缺正例训练
summary: 检验延长训练与目标覆盖正例加权对B3带边预测的影响。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-146, EXP-DAT-149]
---

# EXP-DAT-150 B3稀缺正例训练

EXP-DAT-149 加入 B3 标签后仍在全部102个留出晶胞上预测带边倒置。本实验复用其扩充数据和固定划分，将训练轮数从15增至60，并在60轮下对比目标覆盖正例权重1与10；B3 带对权重均为4，三个种子和每种子三成员与先前一致。[适配结果](../../docs/results/data-provenance/EXP-DAT-149-B3带边预测适配.md) · [配置](../../configs/research/exp_dat_150_b3_positive_weight.yaml)

记录留出102个母系及 EXP-DAT-146 已查询155个候选的粗带边误差、偏差、预测带边次序、目标裕量排序和稀缺目标命中；训练初始数据覆盖0.57与0.59的81点正例分别为21和5个。与 EXP-DAT-149 加权组比较延长训练，再以同训练轮数比较正例权重，保留全部种子及不利结果。

两个评估池都在本实验设计前已被诊断，且 EXP-DAT-146 已查询部分有选样偏差；本比较仅支持开发诊断。误差或回放排序改善不能代替新的独立候选、同预算随机对照及密集 MPB 复核。证据保存于 `runs/20261122/EXP-DAT-150_202611221220/`。

延长训练降低上带边误差并改善部分已知命中排序；正例加权提高开隙检出，同时误报显著增加且受种子影响。[比较结果](../../docs/results/data-provenance/EXP-DAT-150-B3稀缺正例训练.md)
