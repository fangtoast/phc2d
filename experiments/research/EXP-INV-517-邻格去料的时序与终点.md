# EXP-INV-517 邻格去料的时序与终点

Draft · L3 · [配置](../../configs/research/exp_inv_517_removal_timing.yaml) · [计划](../../docs/inverse/planning/带隙几何规律.md)

已知 494 和 511 的带宽结果，回溯交互相对关闭交互的五步等面积修改。逐起点比较周期正交邻接的去料格对，同步与最终累计分别计数，每对仅计一次。两批分开按起点配对自举两万次，四项差的双侧 98.75% 区间上界均负才支持同时减少同步与最终邻接。同步减少而累计未减少时检查跨步邻接。报告第四带谷变化与累计减少的分组关系，不作因果解释。

WSL Ubuntu meep_env 从每轮位置重建每个终点，对照掩膜及 287 点 FEM 带宽，任一不一致停止。仅本地回放，不新增求解。保留逐例 contrast.csv、metrics.json 与 verified.sha256。
