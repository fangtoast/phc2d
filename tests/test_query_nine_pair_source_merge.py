import hashlib
import io
import json
import tarfile

import numpy as np
import pytest

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.query.nine_pair_source_merge import merge
from phc2d.workflows.physics.query_coarse import coarse_grid
from phc2d.workflows.physics.target_reference_inputs import read_coarse_archive


def _sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def _batch(folder, values):
    folder.mkdir();images=np.asarray(values,dtype=np.float32).reshape((-1,2,2))
    np.savez_compressed(folder/'geometry.npz',material_area_fraction_grid_64=images)
    ids=[{'index':i,'sample_id':f'{folder.name}-{i}','stratum':i%2,
          'area_hash':hash_raster_content(image,material_kind='area_fraction')} for i,image in enumerate(images)]
    specs=[{'sample_id':row['sample_id']} for row in ids]
    for name,rows in [('blind_roster.jsonl',ids),('structures.jsonl',specs)]:
        (folder/name).write_text(''.join(json.dumps(row)+'\n' for row in rows))
    archive=folder/'input.tar.gz';entries={'results/manifest.json':json.dumps({'source_sha256':_sha(folder/'structures.jsonl'),'resolution':64,'k_points':coarse_grid().tolist()}).encode(),
             'results/partial.jsonl':''.join(json.dumps({'candidate_index':i,'spectrum':[[float(i)]*11]})+'\n' for i in range(len(ids))).encode()}
    with tarfile.open(archive,'w:gz') as tar:
        for name,data in entries.items():info=tarfile.TarInfo(name);info.size=len(data);tar.addfile(info,io.BytesIO(data))
    hashes={'geometry':_sha(folder/'geometry.npz'),'identities':_sha(folder/'blind_roster.jsonl'),'structures':_sha(folder/'structures.jsonl')}
    return ids,hashes,archive


def test_merge_preserves_random_cohort_order_and_solver_provenance(tmp_path):
    ids,a,aa=_batch(tmp_path/'a',[np.full((2,2),x) for x in (.1,.2,.3)])
    _,b,bb=_batch(tmp_path/'b',[np.full((2,2),x) for x in (.4,.5)])
    assignment=tmp_path/'assignment.json'
    assignment.write_text(json.dumps({'rows':[{'index':i,'sample_id':r['sample_id'],'stratum':r['stratum'],'random_reserved':i<2} for i,r in enumerate(ids)]}))
    out=tmp_path/'combined'
    result=merge([tmp_path/'a',tmp_path/'b'],[aa,bb],assignment,out,source_hashes=[a,b],
                 coarse_hashes=[_sha(aa),_sha(bb)],assignment_sha256=_sha(assignment),expected_random=2)
    assert result['cases']==5 and result['random']==2
    combined=json.loads((out/'assignment.json').read_text())['rows']
    assert [r['random_reserved'] for r in combined]==[True,True,False,False,False]
    assert [r['index'] for r in combined]==list(range(5))
    assert len(read_coarse_archive(out/'coarse-evidence.tar.gz',structure_sha256=result['structures']))==5
    with pytest.raises(ValueError):
        merge([tmp_path/'a',tmp_path/'b'],[aa,bb],assignment,tmp_path/'bad',source_hashes=[a,b],
              coarse_hashes=['wrong',_sha(bb)],assignment_sha256=_sha(assignment),expected_random=2)
