"""Update-scope contracts for the paired forward-network tuning experiment."""

import pytest

from phc2d.workflows.forward.training_studies.v51_update_scope import select_parameters


def test_only_local_and_optional_final_affine_get_gradients():
    torch = pytest.importorskip("torch")
    nn = torch.nn
    model = nn.Module()
    model.blocks = nn.ModuleList([nn.ModuleDict({"local": nn.Linear(3, 3), "spectral": nn.Linear(3, 3)})])
    model.head = nn.Sequential(nn.Linear(3, 4), nn.GELU(), nn.Linear(4, 5))
    local = {"blocks.0.local.weight", "blocks.0.local.bias"}
    for scope, expected in (("local_projection", local | {"head.2.weight", "head.2.bias"}), ("local", local)):
        enabled = select_parameters(model, scope)
        assert enabled == expected == {n for n, p in model.named_parameters() if p.requires_grad}
    with pytest.raises(ValueError, match="unknown"):
        select_parameters(model, "spectral")
