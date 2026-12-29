"""Combine independently hashed nine-pair candidate batches in frozen order."""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import tarfile
from pathlib import Path

import numpy as np

from phc2d.data.full_cell_hashing import hash_raster_content
from phc2d.query.frozen_models import file_sha256
from phc2d.workflows.physics.query_coarse import coarse_grid
from phc2d.workflows.physics.target_reference_inputs import read_coarse_archive


def merge(source_dirs, coarse_archives, assignment_path, output, *, source_hashes,
          coarse_hashes, assignment_sha256, grid_field='material_area_fraction_grid_64',
          expected_random=512, max_screened=8192):
    source_dirs=list(map(Path,source_dirs));coarse_archives=list(map(Path,coarse_archives));output=Path(output)
    if (output.exists() or len(source_dirs)<2 or len(source_dirs)!=len(coarse_archives)
            or len(source_hashes)!=len(source_dirs) or len(coarse_hashes)!=len(source_dirs)
            or file_sha256(assignment_path)!=assignment_sha256):
        raise ValueError('invalid frozen candidate sources')
    base_assignment=json.loads(Path(assignment_path).read_text(encoding='utf8'))['rows']
    all_images=[];identities=[];structures=[];assignment=[];spectra=[];provenance=[];sample_ids=set();area_hashes=set()
    for batch,(folder,archive,expected,coarse_sha) in enumerate(zip(source_dirs,coarse_archives,source_hashes,coarse_hashes)):
        paths={'geometry':folder/'geometry.npz','identities':folder/'blind_roster.jsonl','structures':folder/'structures.jsonl'}
        if any(file_sha256(path)!=expected[key] for key,path in paths.items()) or file_sha256(archive)!=coarse_sha:
            raise ValueError('candidate source hash mismatch')
        with np.load(paths['geometry'],allow_pickle=False) as data:images=np.asarray(data[grid_field],dtype=np.float32)
        ids=[json.loads(line) for line in paths['identities'].read_text(encoding='utf8').splitlines()]
        specs=[json.loads(line) for line in paths['structures'].read_text(encoding='utf8').splitlines()]
        with tarfile.open(archive,'r:gz') as tar:
            header=json.load(tar.extractfile('results/manifest.json'))
        if header['resolution']!=64 or not np.array_equal(np.asarray(header['k_points']),coarse_grid()):
            raise ValueError('coarse solver grids or resolution differ')
        coarse=read_coarse_archive(archive,structure_sha256=expected['structures'])
        if images.ndim!=3 or len(images)!=len(ids) or len(ids)!=len(specs) or len(specs)!=len(coarse):
            raise ValueError('candidate source lengths differ')
        if batch==0 and len(base_assignment)!=len(ids):raise ValueError('base assignment length differs')
        offset=len(identities)
        for i,(image,row,spec,frequency) in enumerate(zip(images,ids,specs,coarse)):
            if (row['index']!=i or row['sample_id']!=spec['sample_id'] or row['sample_id'] in sample_ids
                    or row['area_hash'] in area_hashes or row['area_hash']!=hash_raster_content(image,material_kind='area_fraction')):
                raise ValueError('candidate geometry identity, uniqueness or hash mismatch')
            if batch==0:
                prior=base_assignment[i]
                if prior['index']!=i or prior['sample_id']!=row['sample_id'] or prior['stratum']!=row['stratum']:
                    raise ValueError('original random assignment changed')
                assigned=dict(prior)
            else:
                assigned={'index':offset+i,'sample_id':row['sample_id'],'stratum':row['stratum'],'random_reserved':False}
            identity=dict(row,index=offset+i);record=dict(frequency,candidate_index=offset+i)
            sample_ids.add(row['sample_id']);area_hashes.add(row['area_hash'])
            identities.append(identity);structures.append(spec);assignment.append(assigned);spectra.append(record)
        all_images.append(images)
        provenance.append({'offset':offset,'count':len(images),'source_hashes':expected,'coarse_sha256':coarse_sha})
    if sum(bool(x['random_reserved']) for x in assignment)!=expected_random or len(assignment)-expected_random>max_screened:
        raise ValueError('random cohort or preregistered screening limit changed')
    output.mkdir(parents=True)
    np.savez_compressed(output/'geometry.npz',**{grid_field:np.concatenate(all_images)})
    (output/'blind_roster.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in identities),encoding='utf8')
    (output/'structures.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in structures),encoding='utf8')
    (output/'assignment.json').write_text(json.dumps({'scope':'original random cohort; ordered extension candidates','rows':assignment},indent=2),encoding='utf8')
    combined_structures_sha=file_sha256(output/'structures.jsonl')
    coarse_manifest={'source_sha256':combined_structures_sha,'candidates':len(spectra),'resolution':64,'k_points':coarse_grid().tolist(),
                     'scope':'ordered combination of independently verified coarse MPB sources','sources':provenance}
    records={'results/manifest.json':json.dumps(coarse_manifest).encode(),
             'results/partial.jsonl':(''.join(json.dumps(row)+'\n' for row in spectra)).encode()}
    archive=output/'coarse-evidence.tar.gz'
    with tarfile.open(archive,'w:gz') as tar:
        for name,data in records.items():
            info=tarfile.TarInfo(name);info.size=len(data);tar.addfile(info,io.BytesIO(data))
    manifest={'geometry':file_sha256(output/'geometry.npz'),'identities':file_sha256(output/'blind_roster.jsonl'),
              'structures':combined_structures_sha,'assignment':file_sha256(output/'assignment.json'),
              'coarse':file_sha256(archive),'sources':provenance,'cases':len(assignment),'random':expected_random}
    (output/'source-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
    return manifest


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sources',nargs='+',type=Path,required=True);p.add_argument('--coarse-archives',nargs='+',type=Path,required=True)
    p.add_argument('--hash-manifest',type=Path,required=True);p.add_argument('--assignment',type=Path,required=True)
    p.add_argument('--assignment-sha256',required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();h=json.loads(a.hash_manifest.read_text(encoding='utf8'))
    print(json.dumps(merge(a.sources,a.coarse_archives,a.assignment,a.output,source_hashes=h['source_hashes'],
                           coarse_hashes=h['coarse_hashes'],assignment_sha256=a.assignment_sha256)))


if __name__=='__main__':main()
