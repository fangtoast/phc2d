"""Recover a slow same-k case without discarding finished MPB spectra."""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import tarfile
from pathlib import Path

import numpy as np

from phc2d.query.adaptive_search import wrap_k
from phc2d.workflows.physics.query_same_k import merge_named_points


def split(roster_path, output, *, cell, chunks=32):
    source = Path(roster_path).read_bytes()
    rows = json.loads(source)['rows']
    matched = [r for r in rows if int(r['cell']) == int(cell)]
    if len(matched) != 1 or chunks < 1:
        raise ValueError('missing unique recovery cell or invalid chunk count')
    row = matched[0]
    points, _ = merge_named_points(row['named_points'])
    pieces = [x for x in np.array_split(np.arange(len(points)), min(chunks, len(points))) if len(x)]
    result = {'rows': [{'cell': i, 'structure': row['structure'], 'named_points': {'chunk': points[idx].tolist()}}
                       for i, idx in enumerate(pieces)],
              'source_roster_sha256': hashlib.sha256(source).hexdigest(), 'source_cell': int(cell),
              'point_indices': [idx.tolist() for idx in pieces]}
    output = Path(output)
    if output.exists():raise FileExistsError(output)
    output.write_text(json.dumps(result), encoding='utf8')
    return {'chunks': len(pieces), 'points': len(points)}


def merge(roster_path, partial_archive, chunk_roster_path, chunk_archive, output):
    roster_raw = Path(roster_path).read_bytes()
    rows = json.loads(roster_raw)['rows']
    chunks = json.loads(Path(chunk_roster_path).read_text(encoding='utf8'))
    if chunks['source_roster_sha256'] != hashlib.sha256(roster_raw).hexdigest():
        raise ValueError('chunk roster does not match original')
    missing = int(chunks['source_cell'])
    source = next(row for row in rows if int(row['cell']) == missing)
    target_points, _ = merge_named_points(source['named_points'])
    assembled = np.empty((len(target_points), 11), dtype=float)
    covered = set()
    with tarfile.open(chunk_archive, 'r:gz') as tar:
        for i, indices in enumerate(chunks['point_indices']):
            stream = tar.extractfile(f'results/{i}.npz')
            if stream is None:raise ValueError('missing MPB chunk')
            with np.load(io.BytesIO(stream.read()), allow_pickle=False) as data:
                k, bands = np.asarray(data['k']), np.asarray(data['bands'])
            indices = np.asarray(indices, dtype=int)
            if (len(set(indices.tolist())) != len(indices) or covered.intersection(indices.tolist())
                    or k.shape != (len(indices), 2) or bands.shape != (len(indices), 11)
                    or not np.isfinite(bands).all() or not np.allclose(wrap_k(k), target_points[indices], atol=1e-10, rtol=0)):
                raise ValueError('MPB chunk identities or spectra differ')
            covered.update(indices.tolist());assembled[indices] = bands
    if covered != set(range(len(target_points))):raise ValueError('incomplete recovered wavevectors')
    arrays = {}
    with tarfile.open(partial_archive, 'r:gz') as tar:
        original = tar.extractfile('roster.json')
        if original is None or hashlib.sha256(original.read()).hexdigest() != hashlib.sha256(roster_raw).hexdigest():
            raise ValueError('partial archive has different roster')
        for row in rows:
            cell = int(row['cell'])
            if cell == missing:continue
            stream = tar.extractfile(f'results/{cell}.npz')
            if stream is None:raise ValueError('missing completed spectrum')
            payload = stream.read()
            with np.load(io.BytesIO(payload), allow_pickle=False) as data:
                k, bands = np.asarray(data['k']), np.asarray(data['bands'])
            expected, _ = merge_named_points(row['named_points'])
            if bands.shape != (len(expected),11) or not np.isfinite(bands).all() or not np.allclose(wrap_k(k),expected,atol=1e-10,rtol=0):
                raise ValueError('completed spectrum does not match roster')
            arrays[cell] = payload
    buffer = io.BytesIO();np.savez_compressed(buffer,k=target_points,bands=assembled);arrays[missing]=buffer.getvalue()
    recovered_rows=[]
    for row in rows:
        points,mapping=merge_named_points(row['named_points'])
        recovered_rows.append({'cell':int(row['cell']),'unique_points':len(points),'method_indices':mapping,
                               'cpu_seconds':None,'cpu_time_note':'see original and recovery job accounting'})
    output=Path(output)
    if output.exists():raise FileExistsError(output)
    manifest={'roster_sha256':hashlib.sha256(roster_raw).hexdigest(),'resolution':128,'bands':11,
              'cells':len(rows),'scope':'recovered same-k MPB; original complete cells plus chunked missing cell',
              'source_partial_sha256':hashlib.sha256(Path(partial_archive).read_bytes()).hexdigest(),
              'source_chunks_sha256':hashlib.sha256(Path(chunk_archive).read_bytes()).hexdigest()}
    records={'results/manifest.json':json.dumps(manifest).encode(),
             'results/partial.jsonl':(''.join(json.dumps(r)+'\n' for r in recovered_rows)).encode(),
             'results/results.json':json.dumps({'completed':len(rows),'expected':len(rows),'recovered_cell':missing}).encode()}
    records.update({f'results/{cell}.npz':payload for cell,payload in arrays.items()})
    with tarfile.open(output,'w:gz') as tar:
        for name,data in records.items():
            info=tarfile.TarInfo(name);info.size=len(data);tar.addfile(info,io.BytesIO(data))
    return {'completed':len(rows),'recovered_cell':missing,'sha256':hashlib.sha256(output.read_bytes()).hexdigest()}


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='mode',required=True)
    a=sub.add_parser('split');a.add_argument('--roster',type=Path,required=True);a.add_argument('--output',type=Path,required=True);a.add_argument('--cell',type=int,required=True);a.add_argument('--chunks',type=int,default=32)
    b=sub.add_parser('merge')
    for name in ('roster','partial-archive','chunk-roster','chunk-archive','output'):b.add_argument('--'+name,type=Path,required=True)
    args=p.parse_args()
    result=split(args.roster,args.output,cell=args.cell,chunks=args.chunks) if args.mode=='split' else merge(args.roster,args.partial_archive,args.chunk_roster,args.chunk_archive,args.output)
    print(json.dumps(result))


if __name__=='__main__':main()
