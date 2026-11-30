import json
import shutil

import h5py
import numpy as np
import pytest

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.data.full_cell_mixed import file_sha256
from phc2d.workflows.data.gap_dataset.materialization import materialize
from phc2d.data.gap_certified_intervals import certified_interval
from phc2d.workflows.data.gap_dataset.coverage import coverage
from phc2d.data.gap_frequency_assignment import assign_frequency_balanced
from phc2d.data import gap_verified_overlay
from phc2d.workflows.data.gap_dataset.materialization import overlay


def _fixture(tmp_path, *, bad=None):
    source, batch = tmp_path/'source', tmp_path/'batch'
    source.mkdir()
    batch.mkdir()
    masks = [np.array([[1, 0], [0, 0]], dtype=np.uint8),
             np.array([[1, 1], [0, 0]], dtype=np.uint8)]
    records = []
    with h5py.File(source/'positive.h5', 'w') as h:
        for i, mask in enumerate(masks):
            record = {'index':i, 'sample_id':f's{i}', 'mask_key':hash_raster_content(mask, material_kind='binary'),
                      'group':f'g{i}', 'split':'development', 'valid_pairs':[1], 'lower_band':1,
                      'lower':.1, 'upper':.3, 'uncertainty':.01, 'refinement_sha256':'primary', 'source_batch':'base'}
            g = h.create_group(f'sample_{i:06d}')
            g['binary_mask'] = mask
            g['k_points'] = np.zeros((2, 2))
            g['bands'] = np.tile([.1, .3, .6, .8], (2, 1))
            g.attrs['record_json'] = json.dumps(record)
            records.append(record)
    (source/'manifest.json').write_text(json.dumps({'structures':2, 'records':records,
        'positive_by_band':[2, 0, 0], 'positive_h5_sha256':file_sha256(source/'positive.h5')}))
    extra = {'index':0, 'sample_id':'s0', 'mask_key':records[0]['mask_key'], 'group':'g0',
             'split':'development', 'valid_pairs':[2], 'lower_band':2, 'lower':.4, 'upper':.5,
             'uncertainty':.01, 'refinement_sha256':'secondary', 'numerical_gate':True, 'target_hit':True}
    if bad == 'lineage':
        extra['group'] = 'different'
    if bad == 'duplicate':
        extra.update(lower_band=1, valid_pairs=[1])
    spectrum = np.tile([.1, .4, .5 if bad != 'spectrum' else .51, .8], (2, 1))
    with h5py.File(batch/'positive.h5', 'w') as h:
        g=h.create_group('candidate_0000')
        g['binary_mask']=masks[1] if bad == 'mask' else masks[0]
        g['k_points']=np.zeros((2, 2))
        g['bands']=spectrum
        g.attrs['record_json']=json.dumps(extra)
    (batch/'manifest.json').write_text(json.dumps({'candidates':[extra],
        'source_manifest_sha256':file_sha256(source/'manifest.json'),
        'positive_h5_sha256':file_sha256(batch/'positive.h5')}))
    return source, batch


def test_overlay_assignment_and_materialization_keep_pair_specific_spectra(tmp_path):
    assert gap_verified_overlay.overlay is overlay
    source, batch = _fixture(tmp_path)
    merged = tmp_path/'overlay'
    report = overlay(source, batch, merged)
    assert report['structures'] == 2 and report['positive_by_band'] == [2, 1, 0]
    assert report['records'][0]['valid_pairs'] == [1, 2]
    assert coverage(merged/'manifest.json', [(1, .2), (2, .47), (2, .55)])['targets'][1]['reliable_frequency_structures'] == 1
    assert coverage(merged/'manifest.json', [(2, .55)])['targets'][0]['reliable_frequency_structures'] == 0
    allocation = assign_frequency_balanced(report['records'], {'development':1},
                                          {'development':[(2, .47, 1)]}, band_pairs=2)
    assert allocation['complete']
    allocation['source_manifest_sha256'] = file_sha256(merged/'manifest.json')
    path=tmp_path/'allocation.json'
    path.write_text(json.dumps(allocation))
    output=tmp_path/'balanced'
    result=materialize(merged,path,output)
    assert result['structures']==2
    with h5py.File(output/'positive.h5') as h:
        for g in h.values():
            item=json.loads(g.attrs['allocation_json'])
            if item['lower_band']==2:
                record=json.loads(g.attrs['record_json'])
                assert record['lower_band']==2 and record['refinement_sha256']=='secondary'
                assert np.allclose(g['bands'][:,1:3], [.4,.5])
                assert np.allclose(g['source_primary_spectrum/bands'][:,1:3], [.3,.6])
                assert record['pair_labels']['1']['lower']==.1


def test_overlay_preserves_unaffected_samples_and_source_file(tmp_path):
    source, batch = _fixture(tmp_path)
    source_hash = file_sha256(source/'positive.h5')
    merged = tmp_path/'overlay'
    overlay(source, batch, merged)
    assert file_sha256(source/'positive.h5') == source_hash
    with h5py.File(source/'positive.h5') as before, h5py.File(merged/'positive.h5') as after:
        unchanged_before = before['sample_000001']
        unchanged_after = after['sample_000001']
        assert json.loads(unchanged_before.attrs['record_json']) == json.loads(unchanged_after.attrs['record_json'])
        for name in ('binary_mask', 'k_points', 'bands'):
            np.testing.assert_array_equal(unchanged_before[name][:], unchanged_after[name][:])
        assert 'certified_pairs' not in unchanged_after


@pytest.mark.parametrize('bad', ['lineage','duplicate','spectrum','mask'])
def test_overlay_rejects_unverified_or_mismatched_pair(tmp_path, bad):
    source,batch=_fixture(tmp_path,bad=bad)
    with pytest.raises(ValueError):
        overlay(source,batch,tmp_path/'out')
    assert not (tmp_path/'out').exists()


def test_materialization_checks_secondary_spectrum_even_with_updated_file_hash(tmp_path):
    source,batch=_fixture(tmp_path)
    merged=tmp_path/'overlay'
    report=overlay(source,batch,merged)
    with h5py.File(merged/'positive.h5','a') as h:
        h['sample_000000/certified_pairs/2/bands'][:,2]=.7
    report['positive_h5_sha256']=file_sha256(merged/'positive.h5')
    (merged/'manifest.json').write_text(json.dumps(report))
    allocation=assign_frequency_balanced(report['records'],{'development':1},
                                         {'development':[(2,.47,1)]},band_pairs=2)
    allocation['source_manifest_sha256']=file_sha256(merged/'manifest.json')
    path=tmp_path/'allocation.json'
    path.write_text(json.dumps(allocation))
    with pytest.raises(ValueError,match='secondary spectrum'):
        materialize(merged,path,tmp_path/'balanced')
    assert not (tmp_path/'balanced').exists()


def test_overlay_rejects_duplicate_certification(tmp_path):
    source,batch=_fixture(tmp_path)
    merged=tmp_path/'overlay'
    overlay(source,batch,merged)
    manifest=json.loads((batch/'manifest.json').read_text())
    manifest['source_manifest_sha256']=file_sha256(merged/'manifest.json')
    (batch/'manifest.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError,match='already certified'):
        overlay(merged,batch,tmp_path/'duplicate')


def test_primary_interval_cannot_conflict_with_pair_label():
    row={'valid_pairs':[1,2], 'lower_band':1, 'lower':.1, 'upper':.3, 'uncertainty':.01,
         'pair_labels':{'1':{'lower':.11,'upper':.3,'uncertainty':.01},
                        '2':{'lower':.4,'upper':.5,'uncertainty':.01}}}
    with pytest.raises(ValueError,match='conflicts'):
        certified_interval(row,1)
    assert certified_interval(row,2)==(.4,.5,.01)


def test_overlay_requires_exact_source_manifest(tmp_path):
    source,batch=_fixture(tmp_path)
    manifest=json.loads((batch/'manifest.json').read_text())
    manifest['source_manifest_sha256']='wrong'
    (batch/'manifest.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError,match='source manifest'):
        overlay(source,batch,tmp_path/'out')


def test_overlay_can_follow_an_expanded_source_when_origin_is_verified(tmp_path):
    source,batch=_fixture(tmp_path)
    newer=tmp_path/'newer'
    shutil.copytree(source,newer)
    manifest=json.loads((newer/'manifest.json').read_text())
    mask=np.array([[1,1],[1,0]],dtype=np.uint8)
    record={'index':2,'sample_id':'s2','mask_key':hash_raster_content(mask,material_kind='binary'),
            'group':'g2','split':'development','valid_pairs':[1],'lower_band':1,
            'lower':.1,'upper':.3,'uncertainty':.01,'refinement_sha256':'primary','source_batch':'new'}
    with h5py.File(newer/'positive.h5','a') as h:
        g=h.create_group('sample_000002')
        g['binary_mask']=mask
        g['k_points']=np.zeros((2,2))
        g['bands']=np.tile([.1,.3,.6,.8],(2,1))
        g.attrs['record_json']=json.dumps(record)
    manifest['records'].append(record)
    manifest['structures']=3
    manifest['positive_by_band']=[3,0,0]
    manifest['positive_h5_sha256']=file_sha256(newer/'positive.h5')
    (newer/'manifest.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError,match='source manifest'):
        overlay(newer,batch,tmp_path/'wrong')
    result=overlay(newer,batch,tmp_path/'rebased',origin=source)
    assert result['structures']==3 and result['positive_by_band']==[3,1,0]
    assert result['origin_manifest_sha256']==file_sha256(source/'manifest.json')


def test_multiple_overlays_keep_independent_certified_spectra(tmp_path):
    source,batch=_fixture(tmp_path)
    first=tmp_path/'first'
    overlay(source,batch,first)
    second_batch=tmp_path/'second_batch'
    second_batch.mkdir()
    original=json.loads((source/'manifest.json').read_text())['records'][0]
    record={'index':0,'sample_id':'s0','mask_key':original['mask_key'],'group':'g0','split':'development',
            'valid_pairs':[3],'lower_band':3,'lower':.6,'upper':.8,'uncertainty':.01,
            'refinement_sha256':'third','numerical_gate':True,'target_hit':True}
    with h5py.File(source/'positive.h5') as base, h5py.File(second_batch/'positive.h5','w') as h:
        g=h.create_group('candidate_0000')
        g['binary_mask']=base['sample_000000/binary_mask'][:]
        g['k_points']=np.zeros((2,2))
        g['bands']=np.tile([.1,.2,.6,.8],(2,1))
        g.attrs['record_json']=json.dumps(record)
    (second_batch/'manifest.json').write_text(json.dumps({'candidates':[record],
        'source_manifest_sha256':file_sha256(source/'manifest.json'),
        'positive_h5_sha256':file_sha256(second_batch/'positive.h5')}))
    result=overlay(first,second_batch,tmp_path/'second',origin=source)
    assert result['structures']==2 and result['positive_by_band']==[2,1,1]
    assert result['records'][0]['valid_pairs']==[1,2,3]
    with h5py.File(tmp_path/'second/positive.h5') as h:
        assert np.allclose(h['sample_000000/certified_pairs/2/bands'][:,1:3],[.4,.5])
        assert np.allclose(h['sample_000000/certified_pairs/3/bands'][:,2:4],[.6,.8])
