# EXP-INV-940 OOD 几何与跨带对泛化

Draft · L3 · [配置](../../configs/research/exp_inv_940_ood_generalization.yaml)。

检验当任务沿 `In-Distribution → Unseen Geometry → Unseen Task` 偏离监督分布时，学习型神经代理（`PeriodicGapResNet` / `PeriodicConvNeXtHead` / `PeriodicFNOHead`）与免训练 `PhysLaw-Diff` 的性能衰减分离假说（`Δ_OOD > Δ_ID`）。

- **940-A Unseen Geometry（拓扑家族零泄漏）**：按 `periodic_winding_rank` 计算 `(r_mat, r_air)`，对 3,200 标注开发集严格隔离——仅用 2D 连通网络 `(2, 0)`（合计 1,783 样本：`B1–B2: 716, B2–B3: 133, B3–B4: 647, B4–B5: 287`）训练三类神经代理，将 `(1, 1)`（1,115）、`(0, 2)`（286）及稀有族 `(1, 0)/(0, 1)`（16）完全留作未见几何域（`tests/test_ood_surrogate_splits.py` 强制 0 泄漏）。同时报告离线未见拓扑裕量 MAE（零新 MPB）与在线 938 8 频率生成评估（1,536 候选/法，含未见拓扑有效占比）。
- **940-B Unseen Task（跨带对零监督留一，方案 B 全量 B1–B7）**：使用 `build_band_conditioned_input` 构造带对条件代理，同时执行两套严格零泄漏留一划分：`{B1–B2, B2–B3, B3–B4} → B4–B5` 与 `{B1–B5} → B6–B7`。共享冻结 50 步 Flow 先验与锁定噪声，在被排除带对的 2 个目标频率上各生成 3 × 64 = 192 候选（合计 384/法），全量执行 `9×9` MPB（并支持 `15×15` 加密）；`PhysLaw-Diff` 禁止针对测试带对额外调参。
- **诚实边界与门控**：若某神经代理在 Unseen Geometry 上衰减较小，如实记录并分析局部短程特征迁移性，绝不篡改划分。WSL Ubuntu `meep_env` 独立抽验 16 例（0 翻转、`max|ΔW| < 1e-6`）。
- **预算上限**：N40/N56 GPU ≤ 1.0 卡时；M9 CPU ≤ 35 核时。
