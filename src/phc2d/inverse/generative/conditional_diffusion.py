"""Train and sample frequency-conditioned DDPMs from MPB-labeled hard cells.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""
from __future__ import annotations
import argparse,csv,hashlib,json,time
from pathlib import Path
import numpy as np
import yaml
from phc2d.inverse.generative.diffusion import DiffusionModel,NoiseScheduler,DiffusionSampler,diffusion_loss
from phc2d.inverse.generative.band_conditions import sample_multiband_conditions


def multiband_training_step(model, scheduler, optimizer, masks, bands, split_indices, *,
                            batch_size, rng, device, min_width=0.0):
    """One conditional update, restricted to explicitly supplied split indices."""
    import torch

    indices, condition = sample_multiband_conditions(
        bands, split_indices, count=batch_size, rng=rng, min_width=min_width)
    x = torch.as_tensor(np.asarray(masks)[indices, None], dtype=torch.float32, device=device)
    x = x * 2.0 - 1.0
    c = torch.as_tensor(condition, dtype=torch.float32, device=device)
    timesteps = torch.randint(scheduler.num_train_timesteps, (len(indices),), device=device)
    noisy, noise = scheduler.q_sample(x, timesteps)
    loss = diffusion_loss(model(noisy, timesteps, c), noise)
    optimizer.zero_grad(set_to_none=True)
    loss.backward()
    optimizer.step()
    return float(loss.detach()), indices


def condition_examples(masks,rows,split,config,seed):
    """Create periodic augmentations and conditions strictly inside sampled gaps."""
    rng=np.random.default_rng(seed); examples=[];targets=[];source=[]
    views=int(config['views_per_geometry']) if split=='train' else 1
    for row in rows:
        if row['split']!=split or 'gap' not in row:continue
        g=row['gap'];lo=float(g['lower_edge_frequency']);hi=float(g['upper_edge_frequency'])
        if hi<=lo:continue
        for _ in range(views):
            target=float(rng.uniform(lo+.1*(hi-lo),hi-.1*(hi-lo)))
            fixed=float(config['condition_center'])
            if lo<fixed<hi and rng.random()<float(config['target_oversampling']):target=fixed
            mask=masks[row['sample_index']]
            if split=='train':mask=np.roll(mask,tuple(rng.integers(0,mask.shape[0],2)),axis=(0,1))
            examples.append(mask);targets.append((target-fixed)/float(config['condition_scale']));source.append(row['sample_id'])
    if not examples:raise ValueError(f'no positive gap samples in {split}')
    return np.stack(examples),np.asarray(targets,dtype=np.float32)[:,None],source


def train(config_path,data_path,labels_path,output,*,resume=False):
    import torch
    from torch.utils.data import TensorDataset,DataLoader
    config=yaml.safe_load(Path(config_path).read_text(encoding='utf8'));t=config['training']
    with np.load(data_path) as d:masks=d['binary_mask']
    rows=json.loads(Path(labels_path).read_text());out=Path(output);out.mkdir(parents=True,exist_ok=resume)
    torch.manual_seed(t['seed']);device=torch.device(t['device']);rng=torch.Generator().manual_seed(t['seed'])
    train_x,train_c,train_ids=condition_examples(masks,rows,'train',t,t['seed']);val_x,val_c,val_ids=condition_examples(masks,rows,'val',t,t['seed']+1)
    if not resume:
        np.savez_compressed(out/'condition_examples.npz',train_masks=train_x,train_condition=train_c,train_source=np.asarray(train_ids),val_masks=val_x,val_condition=val_c,val_source=np.asarray(val_ids))
    def loader(x,c,shuffle):
        return DataLoader(TensorDataset(torch.tensor(x[:,None]*2.-1.,dtype=torch.float32),torch.tensor(c)),batch_size=t['batch_size'],shuffle=shuffle,generator=rng if shuffle else None)
    train_loader=loader(train_x,train_c,True);val_loader=loader(val_x,val_c,False)
    model=DiffusionModel({'model_params':config['model']}).to(device);sched=NoiseScheduler(torch=torch,device=device,**config['diffusion']);optim=torch.optim.AdamW(model.parameters(),lr=t['learning_rate']);best=float('inf');history=[];start=time.time()
    meta={'data_sha256':hashlib.sha256(Path(data_path).read_bytes()).hexdigest(),'labels_sha256':hashlib.sha256(Path(labels_path).read_bytes()).hexdigest(),'train_unique':len(set(train_ids)),'val_unique':len(set(val_ids)),'train_views':len(train_x),'val_examples':len(val_x),'device':str(device),'gpu':torch.cuda.get_device_name(device) if device.type=='cuda' else None,'seed':t['seed']}
    start_epoch=0
    if resume:
        saved=torch.load(out/'checkpoint_last.pt',map_location=device,weights_only=False)
        if saved['config']!=config or saved['dataset_sha256']!=meta['data_sha256'] or saved['labels_sha256']!=meta['labels_sha256']:
            raise ValueError('resume config or data identity mismatch')
        model.module.load_state_dict(saved['state_dict']);optim.load_state_dict(saved['optimizer_state']);torch.set_rng_state(saved['rng_state'].cpu());torch.cuda.set_rng_state_all([state.cpu() for state in saved['cuda_rng_state']]) if device.type=='cuda' else None;rng.set_state(saved['loader_rng_state'].cpu());history=saved['history'];start_epoch=saved['epoch'];best=min(r['val_loss'] for r in history)
    else:
        (out/'run.meta.json').write_text(json.dumps(meta,indent=2));(out/'config.resolved.yaml').write_text(yaml.safe_dump(config,sort_keys=False))
    for epoch in range(start_epoch,t['epochs']):
        model.module.train();losses=[]
        for x,c in train_loader:
            x=x.to(device);c=c.to(device);ts=torch.randint(sched.num_train_timesteps,(len(x),),device=device);z,noise=sched.q_sample(x,ts);pred=model(z,ts,c);loss=diffusion_loss(pred,noise);optim.zero_grad(set_to_none=True);loss.backward();optim.step();losses.append(float(loss.detach()))
        model.module.eval();val=[];gen=torch.Generator(device=str(device)).manual_seed(t['seed']+2)
        with torch.no_grad():
            for x,c in val_loader:
                x=x.to(device);c=c.to(device);ts=torch.randint(sched.num_train_timesteps,(len(x),),device=device,generator=gen);noise=torch.randn(x.shape,device=device,generator=gen);z,_=sched.q_sample(x,ts,noise);val.append(float(diffusion_loss(model(z,ts,c),noise)))
        v=float(np.mean(val));row={'epoch':epoch+1,'train_loss':float(np.mean(losses)),'val_loss':v,'elapsed_s':time.time()-start};history.append(row)
        if v<best:
            best=v;torch.save({'state_dict':model.module.state_dict(),'config':config,'epoch':epoch+1,'dataset_sha256':meta['data_sha256'],'labels_sha256':meta['labels_sha256'],'train_ids':sorted(set(train_ids))},out/'checkpoint_best.pt')
        if (epoch+1)%10==0 or epoch==0:
            torch.save({'state_dict':model.module.state_dict(),'optimizer_state':optim.state_dict(),'config':config,'epoch':epoch+1,'rng_state':torch.get_rng_state(),'cuda_rng_state':torch.cuda.get_rng_state_all() if device.type=='cuda' else None,'loader_rng_state':rng.get_state(),'history':history,'dataset_sha256':meta['data_sha256'],'labels_sha256':meta['labels_sha256']},out/'checkpoint_last.pt')
            print(json.dumps(row),flush=True)
            with (out/'history.csv').open('w',newline='') as f:
                writer=csv.DictWriter(f,fieldnames=row);writer.writeheader();writer.writerows(history)
    (out/'metrics.json').write_text(json.dumps({'best_val_loss':best,'epochs':len(history),'elapsed_s':time.time()-start,**meta},indent=2))


def sample(checkpoint,output):
    import torch
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    save=torch.load(checkpoint,map_location='cpu',weights_only=False);config=save['config'];t=config['training'];q=config['sampling'];device=torch.device(t['device']);model=DiffusionModel({'model_params':config['model']}).to(device);model.module.load_state_dict(save['state_dict']);model.module.eval();sched=NoiseScheduler(torch=torch,device=device,**config['diffusion']);condition=torch.tensor([[(q['target_frequency']-t['condition_center'])/t['condition_scale']]],device=device,dtype=torch.float32)
    n=q['candidates'];batch_size=q['batch_size'];outputs=[];frames=[];steps=[];capture={sched.num_train_timesteps,250,200,150,100,50,0}
    def callback(step,value):
        if step in capture:frames.append(value[0,0].cpu().numpy().copy());steps.append(int(step))
    with torch.no_grad():
        for i,start in enumerate(range(0,n,batch_size)):
            x=DiffusionSampler(sched).sample(model=model,condition=condition,num_samples=min(batch_size,n-start),seed=q['seed']+i,device=device,clip_x0=True,variance_type='posterior',trajectory_callback=callback if i==0 else None);outputs.append(x[:,0].cpu().numpy())
    raw=np.concatenate(outputs);out=Path(output);out.mkdir(parents=True,exist_ok=False)
    np.savez_compressed(out/'samples.npz',raw=raw,binary_mask=(raw>0).astype(np.uint8),seed=q['seed'],checkpoint_sha256=hashlib.sha256(Path(checkpoint).read_bytes()).hexdigest(),target_frequency=q['target_frequency'])
    np.savez_compressed(out/'trajectory.npz',frames=np.stack(frames),timesteps=np.array(steps),seed=q['seed'])
    fig,axes=plt.subplots(1,len(frames),figsize=(2*len(frames),2.5));
    for ax,frame,step in zip(axes,frames,steps):ax.imshow(frame,cmap='gray',vmin=-1,vmax=1);ax.set_title(f't = {step}',fontsize=9);ax.axis('off')
    fig.suptitle(f'Conditional reverse diffusion, target = {q["target_frequency"]:.2f} (a/λ)',fontsize=12);fig.tight_layout();fig.savefig(out/'diffusion_trajectory.png',dpi=200,bbox_inches='tight');fig.savefig(out/'diffusion_trajectory.svg',bbox_inches='tight');plt.close(fig)
    history_path=Path(checkpoint).parent/'history.csv'
    if history_path.exists():
        with history_path.open(newline='') as stream: history=list(csv.DictReader(stream))
        fig,ax=plt.subplots(figsize=(6,3.5))
        ax.plot([int(r['epoch']) for r in history],[float(r['train_loss']) for r in history],label='Train')
        ax.plot([int(r['epoch']) for r in history],[float(r['val_loss']) for r in history],label='Validation')
        ax.set(xlabel='Epoch',ylabel='Noise prediction MSE',yscale='log');ax.legend();ax.spines[['top','right']].set_visible(False);fig.tight_layout();fig.savefig(out/'training_curve.png',dpi=200,bbox_inches='tight');fig.savefig(out/'training_curve.svg',bbox_inches='tight');plt.close(fig)


def main():
    p=argparse.ArgumentParser();sp=p.add_subparsers(dest='cmd',required=True);a=sp.add_parser('train');a.add_argument('--config',required=True);a.add_argument('--data',required=True);a.add_argument('--labels',required=True);a.add_argument('--output',required=True);a.add_argument('--resume',action='store_true');b=sp.add_parser('sample');b.add_argument('--checkpoint',required=True);b.add_argument('--output',required=True);x=p.parse_args()
    if x.cmd=='train':train(x.config,x.data,x.labels,x.output,resume=x.resume)
    else:sample(x.checkpoint,x.output)
if __name__=='__main__':main()
