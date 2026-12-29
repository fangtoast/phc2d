# EXP-INV-528 方向选址独立起点

Draft · L3 · [配置](../../configs/research/exp_inv_528_direction_holdout.yaml) · [计划](../../docs/inverse/planning/带隙几何规律.md)

在 530 冻结方向权重后启动。接续 496 的独立随机场种子，参考库追加 496 全部保留晶胞。沿用 496 的 131072 个候选、B3–B4 TE 64 网格四点初筛、宽度在 (−0.01,0]、前两峰差小于 0.002、平移和正方形对称差异 2% 内排除。少于 40 或超过 160 个先检查，不按效果挑选。

M9 16 片每片四进程，64 核，预计 10 至 20 核时，限 30 分钟共 32 核时。WSL Ubuntu meep_env 核对频率、筛选、掩膜及近重复，异常停止。保存 freq.npz、cells.npz、ids.csv、metrics.json 与摘要。不作全区结论。
