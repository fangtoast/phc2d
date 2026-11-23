---
title: EXP-DAT-055 B3 独立母体扩充
summary: 扩充训练侧不同目标频率的独立母体候选并进行物理验证。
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
related_results: [EXP-DAT-043, EXP-DAT-047, EXP-DAT-048, EXP-DAT-049]
---

# EXP-DAT-055 B3 独立母体扩充

从 EXP-DAT-043 的开发侧独立周期场中随机抽取1,024个此前未在 EXP-DAT-047、048、049 使用的母体，按固定顺序各512个指定 B3–B4 目标频率0.46、0.49。抽样仅依据母体身份，不用其 MPB 标签；固定引导参数与 EXP-DAT-048 一致，保留原始种子、母系、输入和输出掩膜及参数哈希。[配置](../../configs/research/exp_dat_055_b3_guided_expansion.yaml)

先对后代与已有冻结评估母体及候选进行周期平移和 D4 对齐近重复筛查，隔离匹配后再用于训练。全部候选以81点全 BZ MPB 粗算，依实际缺额选择粗开隙晶胞作密集 k 网格与空间分辨率复核；入库仅计入稳定正带隙，覆盖目标的判断使用收紧后的带边。各频率分别报告独立母系、每母系最多5个的有效数量和失败原因。固定的两个频率是阶段补样目标，不替代连续调频或九带对最终目标。
