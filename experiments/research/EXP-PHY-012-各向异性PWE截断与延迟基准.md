# EXP-PHY-012 各向异性 PWE 截断与延迟基准

Draft · L3 · 2026-12-26

在 060 全部 1000 个 K5 Binary 开发晶胞上，固定 81 波矢与十条 TE 带，比较同维标量和张量界面处理，分离升阶影响。[配置](../../configs/research/exp_phy_012_anisotropic_pwe_benchmark.yaml)冻结六档圆盘基。报告 B2–B10 MRE、九对硬极值误差、严格零界 FN/FP，与 060 A/B 同口径。

计时含同步和反向传播，对比原生 GPU、CPU 多线程和按波矢分块的 Hermitian 分解。以 64 样本批次乘 125 估计每轮求解开销，超过 45 秒不能直接晋级。另需实测完整训练步。2 GPU 小时和 3 CPU 核时到限保留部分结果，缺档或非有限数不得晋级。
