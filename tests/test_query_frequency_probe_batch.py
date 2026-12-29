import io
import tarfile

import numpy as np
import pytest

from phc2d.query.frequency_probe_batch import load_probe_archive


def test_probe_archive_requires_matching_resolutions(tmp_path):
    archive = tmp_path/'probe.tar.gz'
    with tarfile.open(archive, 'w:gz') as tar:
        for resolution in (64, 128):
            data = io.BytesIO()
            np.savez_compressed(data, k=[[0, 0]], bands=np.ones((1, 11)), category=['grid'])
            info = tarfile.TarInfo(f'results/7_r{resolution}.npz'); info.size = len(data.getvalue())
            tar.addfile(info, io.BytesIO(data.getvalue()))
    result = load_probe_archive(archive)
    assert set(result) == {(7, 64), (7, 128)}
    empty = tmp_path/'empty.tar.gz'
    with tarfile.open(empty, 'w:gz'):
        pass
    with pytest.raises(ValueError, match='incomplete'):
        load_probe_archive(empty)
