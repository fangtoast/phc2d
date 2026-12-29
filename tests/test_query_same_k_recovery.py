import io
import json
import tarfile

import numpy as np
import pytest

from phc2d.workflows.physics.query_same_k import merge_named_points
from phc2d.workflows.physics.same_k_recovery import merge, split


def _archive(path, entries):
    with tarfile.open(path, 'w:gz') as tar:
        for name, data in entries.items():
            info=tarfile.TarInfo(name);info.size=len(data);tar.addfile(info,io.BytesIO(data))


def _spectrum(points):
    buf=io.BytesIO();np.savez_compressed(buf,k=points,bands=np.repeat(points[:, :1],11,axis=1));return buf.getvalue()


def test_recovery_preserves_point_order_and_named_mappings(tmp_path):
    rows=[{'cell':0,'structure':{},'named_points':{'a':[[0,0],[.2,0]]}},
          {'cell':3,'structure':{},'named_points':{'a':[[.1,0],[.2,0]],'b':[[.2,0],[.4,0]]}}]
    roster=tmp_path/'roster.json';roster.write_text(json.dumps({'rows':rows}))
    chunks=tmp_path/'chunks.json';split(roster,chunks,cell=3,chunks=2)
    specs=json.loads(chunks.read_text())['rows']
    chunk_archive=tmp_path/'chunks.tar.gz'
    _archive(chunk_archive,{f'results/{r["cell"]}.npz':_spectrum(merge_named_points(r['named_points'])[0]) for r in specs})
    partial=tmp_path/'partial.tar.gz'
    _archive(partial,{'roster.json':roster.read_bytes(),'results/0.npz':_spectrum(merge_named_points(rows[0]['named_points'])[0])})
    out=tmp_path/'recovered.tar.gz';result=merge(roster,partial,chunks,chunk_archive,out)
    assert result['completed']==2 and result['recovered_cell']==3
    with tarfile.open(out) as tar:
        recovered=[json.loads(line) for line in tar.extractfile('results/partial.jsonl')]
        assert recovered[1]['method_indices']=={'a':[0,1],'b':[1,2]}
        with np.load(io.BytesIO(tar.extractfile('results/3.npz').read())) as data:
            np.testing.assert_allclose(data['k'],[[.1,0],[.2,0],[.4,0]])
    bad=tmp_path/'bad.tar.gz';_archive(bad,{'results/0.npz':_spectrum(np.array([[0.,0.]]))})
    with pytest.raises((ValueError,KeyError)):
        merge(roster,partial,chunks,bad,tmp_path/'bad-out.tar.gz')
