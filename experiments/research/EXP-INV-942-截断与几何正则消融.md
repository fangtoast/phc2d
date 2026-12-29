# EXP-INV-942 截断与几何正则消融

Draft · L3 · [配置](../../configs/research/exp_inv_942_ablations.yaml)。

在配对 3 种子 × 64（`B2–B3: 0.46659` 与 `B3–B4: 0.48659`，每臂 384 候选）上完成两条最干净的控制变量消融，分离物理自由度与几何正则的各自贡献。

- **942-A 逆向平面波截断曲线**：固定 `binary_forward=true`、`direct_weight=0.25`、`schedule=[4..11]`，仅改变 `max_g2` 对应平面波数 `N_G ∈ {13, 29, 49, 81}`（`N_G=29` 直接复用 EXP-INV-938 结果，仅补 `13/49/81` 三档）。测量真实 MPB 有效命中率与单批耗时，与 EXP-INV-916 前向精度曲线配对。
- **942-B 几何正则双对照消融**：固定物理引导不变，在 `PhysLaw-Diff` 与 `PeriodicGapResNet` 上同时测 4 档：`none` / `tv_only` / `iso_only` / `tv_plus_iso`（`tv_plus_iso` 直接复用 EXP-INV-938 结果）。分离物理引导增益与孤立像素约束增益。
- **验收与预算**：M9 执行 TE `r=64` 居中 `9×9` MPB；WSL Ubuntu `meep_env` 独立抽验 8 例（0 翻转、`max|ΔW| < 1e-6`）。GPU ≤ 0.4 卡时；M9 CPU ≤ 12 核时。
