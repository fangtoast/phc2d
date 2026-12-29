"""Architecture labels and explicit registry groups for the eight-figure atlas.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations


# Each stage gives the label, its explanatory text, and the atlas color key.
FULL_CELL_UPGRADES: dict[str, tuple[tuple[str, str, str], ...]] = {
    "mlp_mixer_band_v1": (
        ("adaptive pool", "16x16 tokens", "baseline"),
        ("token projection", "C -> 256 + position", "local"),
        ("Mixer x 8", "token MLP then channel MLP", "operator"),
        ("LN + token mean", "z [B,256]", "inverse"),
    ),
    "res_mlp_gated_v2": (
        ("flatten + Linear", "4096 -> 320", "baseline"),
        ("gated block x 8", "GELU(Wg u) * Wv u", "local"),
        ("scale + DropPath", "residual add", "operator"),
        ("LayerNorm", "z [B,320]", "inverse"),
    ),
    "convnext_band_v1": (
        ("patch stem", "4x4 / stride 4", "baseline"),
        ("stages 2/3/6", "48 -> 96 -> 192", "local"),
        ("periodic DW 7x7", "channel MLP + residual", "operator"),
        ("GAP + LayerNorm", "z [B,192]", "inverse"),
    ),
    "tfno2d_band_v3": (
        ("1x1 lift", "C -> 64", "baseline"),
        ("operator x 6", "Tucker spectral + local 3x3 + channel", "operator"),
        ("learned gates", "normalized sigmoid fusion", "local"),
        ("GN + GELU + mean", "z [B,64]", "inverse"),
    ),
    "dual_lane_band_operator_v1": (
        ("grid + lane id", "Embedding(2,16)", "warning"),
        ("operator x 6", "TFNO three branches", "operator"),
        ("per-block FiLM", "gamma,beta from lane", "local"),
        ("GN + GELU + mean", "z [B,64]", "inverse"),
    ),
    "global_local_band_operator_v1": (
        ("1x1 lift", "C -> 64", "baseline"),
        ("operator x 6", "Tucker spectral + periodic local", "hero"),
        ("fixed mean", "no learned branch gate", "local"),
        ("GN + GELU + mean", "z [B,64]", "inverse"),
    ),
    "official_fno_band_v1": (
        ("material grid", "periodic cell", "baseline"),
        ("FNO", "NeuralOperator backbone", "operator"),
        ("spatial mean", "pooled features", "local"),
        ("dense head", "band matrix", "inverse"),
    ),
    "official_tucker_tfno_band_v1": (
        ("material grid", "periodic cell", "baseline"),
        ("TFNO", "Tucker spectral factors", "operator"),
        ("spatial mean", "pooled features", "local"),
        ("dense head", "band matrix", "inverse"),
    ),
    "global_local_channel_gate_v1": (
        ("global + local", "parallel feature updates", "baseline"),
        ("channel gates", "branch logits per channel", "operator"),
        ("softmax fusion", "weighted branch sum", "hero"),
        ("spatial mean", "band head", "inverse"),
    ),
    "global_local_region_query_v1": (
        ("global + local", "spatial features", "baseline"),
        ("region pooling", "spatial tokens", "local"),
        ("cross-attention", "wavevector and band queries", "operator"),
        ("frequency head", "one value per query", "inverse"),
    ),
    "global_local_spectral_basis_v1": (
        ("global + local", "pooled features", "baseline"),
        ("coefficient head", "normalized latent", "local"),
        ("spectral basis", "weighted sum of basis vectors", "operator"),
        ("add center", "band matrix", "inverse"),
    ),
    "hybrid_bloch_pwe_gl_v1": (
        ("material grid", "inverse dielectric tensor", "baseline"),
        ("global + local", "D4 tensor correction", "local"),
        ("Bloch PWE", "solve at requested wavevectors", "operator"),
        ("eigenfrequencies", "bands at each wavevector", "inverse"),
    ),
}


REGISTERED_MODEL_GROUPS: dict[str, tuple[str, ...]] = {
    "Fixed full-band / pilot": (
        "mlp",
        "res_mlp",
        "res_mlp_wide",
        "pod_res_mlp",
        "lifted_cnn",
        "fno_lite",
        "fno2d_band",
        "fno2d_band_v2",
    ),
    "Continuous query": (
        "mlp_query",
        "deep_onet_query",
        "deep_onet_query_v2",
        "fno2d_query",
        "fno2d_query_v2",
    ),
    "TE field": (
        "unet_field",
        "unet_field_v2",
        "fno_field",
        "fno_field_v2",
    ),
    "Full-cell upgrades": tuple(FULL_CELL_UPGRADES),
    "Component and generative identities": (
        "fno2d_band_component_v1",
        "tfno2d_band_component_v1",
        "convnext_band_component_v1",
        "dual_lane_band_component_v1",
        "standard_conditional_ddpm_grid",
        "periodic_conditional_ddpm_grid",
        "conditional_patch_dit",
        "periodic_seam_dit",
        "lattice_relative_dit",
        "conditional_vae_grid",
        "conditional_gan_grid",
        "mdn_parametric",
        "cinn_parametric",
    ),
}
