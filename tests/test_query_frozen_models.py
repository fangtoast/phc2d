import pytest

from phc2d.query.frozen_models import load_frozen_models


def test_formal_loading_requires_frozen_model_hash(tmp_path):
    model, eigen = tmp_path/'model', tmp_path/'eigen'
    model.mkdir(); eigen.mkdir()
    (model/'model.pt').write_bytes(b'checkpoint')
    with pytest.raises(ValueError, match='checkpoint hash'):
        load_frozen_models(model, eigen, (4, 4), [[0, 0]], eigen_sha256='unused')
