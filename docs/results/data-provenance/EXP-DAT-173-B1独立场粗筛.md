---
title: EXP-DAT-173 B1独立场粗筛
summary: 1024个独立周期场中165个B1粗开隙，密集复核后64个保持稳定开隙。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-173
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 1024个新独立周期场的81点十带MPB粗筛及165个粗开隙候选的密集复核
dataset_scope: B1开发侧独立周期随机场
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-173_202611230600
---

# EXP-DAT-173 B1独立场粗筛

1,024个独立周期场均通过本轮近重复检查并完成81点 MPB，其中165个 B1–B2 粗开隙候选经密集波矢与分辨率复核，**64个保持稳定开隙**。这64个中分别有9、12、11、8个在扣除带边不确定度后覆盖归一化频率0.27、0.29、0.31、0.33；同一结构可覆盖多个频率，不能相加。[密集复核](../../../runs/20261123/EXP-DAT-173_202611230600/dense_comparison.json) · [近重复检查](../../../runs/20261123/EXP-DAT-173_202611230600/near_summary.json)

M9 使用32个分片、最多8个并发，每分片32 CPU；从首分片开始到末分片结束约4分31秒，约每分钟227个候选，不含排队、查重、传输与后续密集复核。单结构求解时间平均约12.0秒，不能与并行批次的墙钟时间直接相加比较。[作业时间](../../../runs/20261123/EXP-DAT-173_202611230600/coarse_sacct_full.txt)

上述候选在粗筛阶段分别有20、29、21、17个覆盖0.27、0.29、0.31、0.33；密集复核后的可靠覆盖数见首段，最终并库数量以划分审计为准。[逐频率粗筛](../../../runs/20261123/EXP-DAT-173_202611230600/coarse_coverage.json) 该批为无条件随机场，不代表条件生成器或主动学习命中率。[实验方案](../../../experiments/research/EXP-DAT-173-B1独立场直接筛选.md)
