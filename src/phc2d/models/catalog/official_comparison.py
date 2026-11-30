"""Historical factory imports for saved comparison configurations."""

from phc2d.models.catalog.channel_gate import channel_gate as channel_gate, model_specs as native_specs
from phc2d.models.catalog.neuraloperator import official_fno as official_fno, official_tfno as official_tfno, model_specs as external_specs


def model_specs() -> tuple:
    return (*external_specs(), *native_specs())
