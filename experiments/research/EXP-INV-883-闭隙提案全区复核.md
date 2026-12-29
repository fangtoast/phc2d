# EXP-INV-883 闭隙提案全区复核

Draft · L3 · [配置](../../configs/research/exp_inv_883_closed_proposals_fem.yaml) · [路线](../../docs/inverse/planning/带隙几何规律.md)

882 全部起点，复用同协议已算掩膜。192 有限元网格，293 点加四轮细化。长路径对 862、网络对同池物理与岭回归，有符号相对带宽差按噪声组重抽 20000 次，取 1/120 与 119/120 分位数。区间为正且开隙数增加才通过。限开发子集，阳性另需 MPB 验证。

M9 16 作业各两片 32 进程，全局至多 1024 核和 50 作业，预计 140 核时，限 35 分钟合计最多 597.34 核时。WSL Ubuntu meep_env 验证网格、掩膜、身份，失败停。保存 contrast.csv、metrics.json 和核验摘要。
