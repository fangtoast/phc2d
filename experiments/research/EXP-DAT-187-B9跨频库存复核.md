---
title: EXP-DAT-187 B9跨频库存复核
summary: 对已完成粗算的B9开隙开发候选按母体去重并密集复核。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-23
related_results: [EXP-DAT-186, EXP-DAT-162]
---

<!--
  B9 cross-frequency replay of existing coarse candidates.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-187 B9跨频库存复核

EXP-DAT-186 未在各自目标0.82和0.95上取得粗覆盖，但其中61个唯一晶胞在 B9 存在其他频率的粗开隙。按母体去重，每个母体选择粗带宽最大的一个，预期59个候选；依照已有密集波矢与分辨率协议复核，并报告稳定正带隙和可靠频率区间。复核参考频率0.90用于统一求解身份，数据入库依据实际带边和数值误差，而非必须覆盖0.90。[来源结果](../../docs/results/data-provenance/EXP-DAT-186-B9二值投影配对对照.md) · [配置](../../configs/research/exp_dat_187_b9_cross_frequency_replay.yaml)

来源候选在粗算前已针对既有参考库筛查1%周期对称近重复，同母体候选按一条谱系计数。本次选择发生在粗算之后，是库存续补，不用于估计主动学习的前瞻命中率。数据只用于开发，纳入任何数据集前仍须针对后续新增数据完成跨划分与身份审计。若候选未通过密集复核则保留失败记录。

并行检查 EXP-DAT-183 和185 的49个已验证开发晶胞与 v49 验证、测试集的1%周期对称近重复，以及它们彼此之间的近重复；保持各来源清晰，不把新增开发数据当作冻结测试。检查通过后才评估训练采样或下一版数据集的纳入方式。

运行证据保存在 `runs/20261123/EXP-DAT-187_202611231300/`。

59个候选全部完成密集复核，21个保留稳定正带隙，并完成既定近重复和抽样固定带边交叉检查。[复核结果](../../docs/results/data-provenance/EXP-DAT-187-B9跨频库存复核.md)
