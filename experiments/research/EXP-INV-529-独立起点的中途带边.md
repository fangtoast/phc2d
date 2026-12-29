# EXP-INV-529 独立起点的中途带边

Draft · L3 · [配置](../../configs/research/exp_inv_529_direction_midpoint.yaml) · [计划](../../docs/inverse/planning/带隙几何规律.md)

在 528 全体保留晶胞上复用 497 的十三点五步四增四减等面积更新、278 点 FEM 定位中途峰。复核相同的一邻与两邻增料同场匹配、192 与 256 网格固定点频降、置信区间和覆盖门槛。无论匹配或收益如何，全部中途晶胞都进入 530。

M9 64 核、64 个单线程进程，预计 20 核时，限 75 分钟共 80 核时。WSL Ubuntu meep_env 核对每步选址、掩膜与频率，异常停止。保存 frozen.npz、response.npz、contrast.csv、metrics.json 和摘要。
