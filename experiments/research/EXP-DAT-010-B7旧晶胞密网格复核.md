---
title: EXP-DAT-010 B7旧晶胞密网格复核
summary: 对24个已选硬晶胞独立复核 B7–B8 是否覆盖 0.57。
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
related_results: []
---

# EXP-DAT-010 B7旧晶胞密网格复核

从冻结清单中提取24个逐像素不同的 B7–B8 候选，对各硬二值晶胞独立计算完整布里渊区带边，判定 0.57 是否位于数值收敛后的正带隙内。源库的81点解析几何标签用于候选选择，密采样计算使用实际硬掩膜。

数据来自 `data/metadata/positive_gap_round1_candidates.csv` 和正带隙盘点 HDF5，逐条固定源行、源样本、掩膜和源文件哈希。采用 r128 的 9、17、25、33 网格与局部极值细化，并在带边波矢核查 r160、r192，采样和分辨率变化均不超过 0.0005 且目标裕量大于总误差时记录命中。采样结果属于有限网格证据。

每个候选通过独立数组任务执行。每项保存求解日志、身份、谱和 refinement.json；结果汇总须检查输入哈希与求解协议，缺失和失败项单独记录。统计命中数、数值门通过数、各形状族和计算成本。24个候选均已用于开发选样，结果作为数据生成依据。

配置为 [exp_dat_010_b7_replay.yaml](../../configs/research/exp_dat_010_b7_replay.yaml)。原始输出放在 `runs/{yyyymmdd}/EXP-DAT-010_时间戳/`，结果归档前不得将部分结果描述为完整复核。
