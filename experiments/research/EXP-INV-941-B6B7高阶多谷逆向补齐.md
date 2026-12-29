# EXP-INV-941 B6–B7 高阶多谷逆向补齐

Draft · L3 · [配置](../../configs/research/exp_inv_941_b6b7_inverse.yaml)。

在冻结 50 步 Flow Matching 先验上补齐 `B6–B7` 高阶多谷带对的统一逆向对照（3 种子 × 64 候选/目标，共享 SHA-256 锁定初始噪声），对比 `none`（无引导）与 `pwe`（`PhysLaw-Diff` 统一接口，不针对 `B6–B7` 做额外调参），补齐 `B1–B7` 完整纵向链条。

- **物理复核**：M9 执行 TE `r=64` 居中 `9×9` 全布里渊区 MPB（11 条能带），并对确认解追加 `15×15` 加密复核；本地 WSL Ubuntu `meep_env` 独立抽验 8 例（0 翻转、`max|ΔW| < 1e-6`）。
- **预算上限**：GPU ≤ 0.3 卡时；M9 CPU ≤ 12 核时。
