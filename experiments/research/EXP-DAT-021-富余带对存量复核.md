---
title: EXP-DAT-021 富余带对存量复核
summary: 对四个富余带对的存量候选进行硬掩膜密集 MPB 复核。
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

# EXP-DAT-021 富余带对存量复核

从十库已有频谱中，对 B1–B2 的 0.29、0.31，B4–B5 的 0.56、0.58，B8–B9 的 0.77、0.80，B9–B10 的 0.82、0.85 各随机选取 8 个历史目标覆盖候选。排除主动选样验证池，跨全部条件执行周期平移、正方晶格旋转和镜像去重；保留来源及掩膜身份。候选全部属于开发侧，不据此声称独立测试覆盖。

对每个硬掩膜直接进行 9、17、25、33 点边长的全 BZ 采样、局部带边搜索及 128、160、192 空间分辨率检查，保留全部复核结果，包括闭隙和目标不再覆盖。按带对和条件报告稳定正带隙数量、目标可靠命中数、谱系及求解成本。按已复核频谱构建开发数据集；正式均衡划分另需未参与探索的母系。配置见 [exp_dat_021_stock_replay.yaml](../../configs/research/exp_dat_021_stock_replay.yaml)。
