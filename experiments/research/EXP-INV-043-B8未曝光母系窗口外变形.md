---
title: EXP-INV-043 B8 未曝光母系窗口外变形
summary: 检验四个未曝光母系的固定正反变形是否产生可在封存窗外抽样的认证 B8 带隙。
page_type: experiment
status: draft
audience: 逆向设计研究者与实验执行者
owner: fangtoast
last_reviewed: 2026-12-09
primary_layer: L3
---

<!--
  Freeze a small B8 development-lineage deformation feasibility test.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-INV-043 B8 未曝光母系窗口外变形

**问题：能否让原 B8 训练中没有可用条件的开发母系，产生保持母系身份且可在封存频率窗外抽样的认证子代？** 已有 80 个开发母系认证覆盖 0.80，其中 27 个按原抽样规则没有 B8 可用频率。四个母系分别来自 field、F10、F50 和 K5 来源，每个来源按认证带隙的抽样内区距最近允许频段的频移量从小到大选首个；它们均属于这 27 个母系。该选择使用了 0.80 开发目标，不是盲选的频率泛化证据。[配置](../../configs/research/exp_inv_043_b8_excluded_lineage_deformation.yaml) · [母系审计](../../docs/results/inverse/EXP-INV-042-B8最终引导强度对照.md)

每个母本在周期四邻域边界做材料向外、向内各一张变形，分别翻转 32 像素；以固定伪随机种子确定候选次序，最多试 100 次，保留两相周期连通分量数不变的首个掩膜。母本与子代哈希、翻转坐标、连通分量及沿用的开发母系身份在求解前冻结；掩膜重复或几何身份不一致时停止受影响环节。该数据小试不训练模型，不以新晶胞代替纯噪声交付评价。

最多八张新掩膜在 WSL Ubuntu `meep_env` 使用原密集 TE MPB 协议。只有数值门通过、带隙宽度大于两倍总误差、扣除误差并按原 10% 内缘收缩后，存在不与 0.775–0.785 和 0.795–0.805 封存窗相交的正长度频率区间，才计为可训练子代。逐张报告带边、不确定度、窗口外区间和母系；不把代理评分或未判定候选计入可训练子代。至少两个不同母系各有一张可训练子代时，才设计保持训练步数与划分的配对训练对照；否则先复盘变形与数值失败，不直接训练。

本阶段 WSL 预留至多 16 分配 CPU 小时，每张超时上限 7190 秒；子代对验证和测试掩膜的周期平移、D4 及 1% 像素近重复审计也计入该上限。GPU 和训练为零。完成八张后汇总实际用量、物理结果及可复用的子代清单。
