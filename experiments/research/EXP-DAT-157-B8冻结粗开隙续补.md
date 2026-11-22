---
title: EXP-DAT-157 B8冻结粗开隙续补
summary: 复核B8冻结评估侧尚未密集计算的粗开隙候选。
page_type: plan
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-135, EXP-DAT-153, EXP-DAT-156]
---

# EXP-DAT-157 B8冻结粗开隙续补

EXP-DAT-156 的 B8 验证和测试候选分别有77、73个粗开隙，但首批按预定顺序各最多复核64个。本实验对剩余验证13个、测试9个粗开隙晶胞做密集全布里渊区及分辨率复核，其中每侧各有1个粗覆盖0.80。[原粗筛](../../docs/results/data-provenance/EXP-DAT-156-B1B8冻结评估粗筛.md) · [配置](../../configs/research/exp_dat_157_frozen_b8_remainder.yaml)

从原冻结候选与81点频谱中提取未入原复核清单的全部 B8 粗开隙对象，核验原清单、来源哈希和掩膜，保留验证或测试身份并按侧分片。记录数值门、稳定带隙及收紧带边后的0.80可靠覆盖；合并时再次检查与最新开发及其他评估母系的隔离。

本补样方案在原粗标签可见后确定，是库存复核，不改变 EXP-DAT-156 预定选择或其对照，也不代表随机结构或生成器筛选前命中率。证据保存于 `runs/20261122/EXP-DAT-157_202611221330/`。

密集复核及逐结构隔离检查已完成。[复核结果](../../docs/results/data-provenance/EXP-DAT-157-B8冻结粗开隙续补.md)
