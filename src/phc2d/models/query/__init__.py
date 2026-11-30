"""Query model builders."""

from phc2d.models.query.branch_trunk import (
    build_deep_onet_query,
)
from phc2d.models.query.mlp import (
    build_mlp_query,
)
from phc2d.models.query.fourier import (
    build_fno2d_query,
)

__all__ = [
    "build_deep_onet_query",
    "build_mlp_query",
    "build_fno2d_query",
]
