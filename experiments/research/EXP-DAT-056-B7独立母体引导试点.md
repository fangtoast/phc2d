---
title: EXP-DAT-056 B7 独立母体引导试点
summary: 检验物理引导能否补充B7目标频率的新母体结构。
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
related_results: [EXP-DAT-043, EXP-DAT-047, EXP-DAT-055]
---

# EXP-DAT-056 B7 独立母体引导试点

现有 B7–B8 / 0.57 的训练侧可靠结构距离首轮目标仍有缺口。从 EXP-DAT-043 开发侧随机场中，排除 EXP-DAT-047、048、049、055 已用母体后，按固定种子不看物理标签随机取128个独立母体。沿用 B3 试点的平面波引导参数，仅将带对和目标改为 B7–B8 / 0.57；记录来源、母系、掩膜和参数哈希。[配置](../../configs/research/exp_dat_056_b7_guided_pilot.yaml)

先对后代与冻结评估结构及彼此进行40像素周期对齐近重复筛查，再用81点全 BZ MPB 求解，与同母体已完成的粗谱比较。对粗覆盖0.57的二值结构进行密集 k 网格和分辨率复核，报告稳定带隙数、可靠目标命中数和不同母系数。该方法只构造候选，不能将近似求解结果或粗开隙作为最终物理结果；失败时保留结果并调整后续补样方法。
