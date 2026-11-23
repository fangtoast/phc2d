---
title: EXP-DAT-058 稀缺带对独立母体引导
summary: 为B2、B5和B6探索多个频率的独立母体候选。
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
related_results: [EXP-DAT-046, EXP-DAT-047, EXP-DAT-056]
---

# EXP-DAT-058 稀缺带对独立母体引导

训练侧 B2–B3、B5–B6 和 B6–B7 仍距离最终每对800个训练晶胞较远。先创建768个独立开发周期场母体，排除已有训练和冻结评估掩膜的周期等价，并按固定顺序分为六组各128个，分别对应 B2 / 0.40、0.42，B5 / 0.64、0.66，B6 / 0.67、0.70。频率是现有缺口分析使用的阶段锚点，不定义最终频域范围。[配置](../../configs/research/exp_dat_058_sparse_pairs_guided_pilot.yaml)

固定使用 B3 试点的 PWE 引导参数生成二值后代，记录母体、掩膜、目标及参数哈希。先对冻结验证、测试池及新候选进行40像素周期对齐近重复筛查，再对合格后代执行81点全 BZ MPB；逐组报告正带隙和目标粗覆盖。粗覆盖候选密集复核后才计入稳定结构、可靠频率和母系数量。对失败组保留结果，后续改变形貌来源或引导方式；不能用近似求解或重复样本凑平九带对配额。
