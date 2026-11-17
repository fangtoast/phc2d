"""Render MPB replay galleries for frequency-conditioned inverse pilots.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations
import argparse,json
from pathlib import Path
import numpy as np


def render(selected_path,scores_path,output,frequency,lower_band):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    with np.load(selected_path) as d:masks=d['binary_mask'];ids=d['candidate_id']
    rows=json.loads(Path(scores_path).read_text());out=Path(output);out.mkdir(parents=True,exist_ok=False)
    valid=[x for x in rows if x.get('status')=='computed' and 'gap' in x]
    if not valid:raise ValueError('no completed MPB results')
    fig,axes=plt.subplots(4,4,figsize=(9,9))
    for i,ax in enumerate(axes.flat):
        ax.axis('off')
        if i>=len(masks):continue
        ax.imshow(masks[i],cmap='gray',vmin=0,vmax=1,interpolation='nearest')
        row=next((r for r in valid if r['sample_index']==i),None)
        if row:
            g=row['gap'];ax.set_title(f"{ids[i]}\nmargin={g['target_margin']:+.4f}",fontsize=8,color='darkgreen' if g['sampled_target_hit'] else 'black')
        else:ax.set_title('MPB failed',fontsize=8,color='red')
    fig.suptitle('Generated hard cells: MPB 81-point target margins (pilot)',fontsize=12);fig.tight_layout();fig.savefig(out/'mpb_candidate_gallery.png',dpi=200,bbox_inches='tight');fig.savefig(out/'mpb_candidate_gallery.svg',bbox_inches='tight');plt.close(fig)
    best=max(valid,key=lambda x:x['gap']['target_margin']);idx=best['sample_index'];bands=np.load(Path(scores_path).parent/'shards'/f"{best['sample_id']}.npy");g=best['gap']
    fig,(a,b)=plt.subplots(1,2,figsize=(9,4));a.imshow(masks[idx],cmap='gray',vmin=0,vmax=1);a.set_title(f"{ids[idx]}: hard material mask");a.axis('off')
    b.plot(bands[:,lower_band-1],label=f'Band {lower_band}',lw=1);b.plot(bands[:,lower_band],label=f'Band {lower_band+1}',lw=1);b.axhline(frequency,color='black',ls='--',label=f'target {frequency:g}');b.axhline(g['lower_edge_frequency'],color='C0',ls=':');b.axhline(g['upper_edge_frequency'],color='C1',ls=':');b.set(xlabel='Full-BZ grid index (not a band path)',ylabel='Frequency a/λ');b.legend(fontsize=8);b.spines[['top','right']].set_visible(False);fig.tight_layout();fig.savefig(out/'best_coarse_spectrum.png',dpi=200,bbox_inches='tight');fig.savefig(out/'best_coarse_spectrum.svg',bbox_inches='tight');plt.close(fig)
    result={'best_candidate_id':str(ids[idx]),'best_sample_index':idx,'gap':g,'computed':len(valid),'hits':sum(r['gap']['sampled_target_hit'] for r in valid)};(out/'summary.json').write_text(json.dumps(result,indent=2));return result


def main():
    p=argparse.ArgumentParser();p.add_argument('--selected',required=True);p.add_argument('--scores',required=True);p.add_argument('--output',required=True);p.add_argument('--frequency',type=float,required=True);p.add_argument('--lower-band',type=int,required=True);a=p.parse_args();print(json.dumps(render(a.selected,a.scores,a.output,a.frequency,a.lower_band),indent=2))
if __name__=='__main__':main()
