# EXP-INV-882 闭隙起点的扩幅与残差提案

Draft · L3 · [配置](../../configs/research/exp_inv_882_closed_proposals.yaml) · [路线](../../docs/inverse/planning/带隙几何规律.md)

862 原样和九推荐都闭隙的 119 例。复现 862 后延长同向路径至 48 点，另在 24 点内两方向第 1、5、9、13、17、21 步分别取第二或第四名一次，随后恢复逐点选择。原样和所有四点倍数短终点同池，比较物理、881 折外岭回归和三网络平均残差按最大有符号相对带宽推荐。长路径仅用原物理评分，允许保留原推荐。核对折、位置、周期距离和预测，失败停。WSL Ubuntu meep_env 单线程限 20 分钟，保存 contrast.csv、metrics.json、choices.npz。实算见 883。
