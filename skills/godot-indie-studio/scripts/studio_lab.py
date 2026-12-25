"""Timing, matched probe comparisons and fixed-camera frame deltas."""
import argparse, json, math, statistics, sys
from pathlib import Path

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))

def number(x):
    return type(x) in (float, int) and math.isfinite(x)

def timing(data):
    keys = ['legal', 'start', 'active', 'target_free']
    require(all(type(data[k]) is int and data[k] >= 0 for k in keys), 'ticks must be nonnegative integers')
    require(data['active'] >= data['start'], 'active tick precedes startup')
    require(all(number(data[k]) and data[k] >= 0 for k in ['gap','reach']), 'invalid distance')
    time = data['target_free'] - data['active']
    space = data['reach'] - data['gap']
    return dict(kind='computed', legal_start=data['start'] >= data['legal'],
                ticks_left=time, distance_left=space,
                timing='early' if time>0 else 'late' if time<0 else 'check_order',
                range='inside' if space>0 else 'outside' if space<0 else 'check_boundary')

def sample(path):
    r=load(path)
    require(r['status']=='passed', f'incomplete or failed probe: {path}')
    if 'engine_result' in r:
        game=r['engine_result']
        require(game['status']=='passed' and game['assertions'], 'missing engine evidence')
        scenario=load(path.with_name(path.stem+'.scenario.json'))
        import hashlib
        require(hashlib.sha256(path.with_name(path.stem+'.scenario.json').read_bytes()).hexdigest()==r['scenario_sha256'],'scenario mismatch')
        timeline=game['observations']
        require(timeline[-1]['frame']==scenario['frames'], 'missing last frame')
        return ('godot',scenario['seed'],scenario['frames'],scenario['events']),timeline[-1]['state']
    require(r['checks'] and r['clock']=='manual','use a manual Web run with assertions')
    scenario=r['scenario']
    require(r['samples'][-1]['step']==len(scenario['steps'])-1,'missing last step')
    return ('web',scenario),r['samples'][-1]['state']

def field(state,key):
    for part in key.split('.'):
        state=state[part]
    require(number(state), 'metric needs a finite numeric field: '+key)
    return state

def compare(data,base):
    require(data['before'] and data['after'] and data['before']!=data['after'],'name two distinct builds')
    require(data['metrics'] and data['pairs'], 'empty experiment')
    seen=set()
    used=set()
    rows=[]
    for pair in data['pairs']:
        key=(pair['scene'],pair['strategy'],pair['seed'])
        require(key not in seen, 'duplicate scene/strategy/seed')
        seen.add(key)
        paths=[(base/pair[k]).resolve() for k in ['a','b']]
        require(paths[0]!=paths[1] and not used.intersection(paths),'same report used twice')
        used.update(paths)
        (ca,a),(cb,b)=map(sample,paths)
        require(ca==cb,'unmatched input or timing')
        if ca[0]=='godot':
            require(key[2]==ca[1],'seed differs from replay')
        else:
            require(a['seed']==b['seed']==key[2],'Web snapshot must expose actual seed')
        values={}
        for k,bounds in data['metrics'].items():
            require(len(bounds)==2 and all(number(x) for x in bounds) and bounds[0]<=bounds[1], 'bad interval')
            x,y=field(a,k),field(b,k)
            values[k]=dict(before=x,after=y,delta=y-x,inside_before=bounds[0]<=x<=bounds[1],inside_after=bounds[0]<=y<=bounds[1])
        rows.append(dict(pair=pair,metrics=values))
    groups={}
    for scene,strategy in sorted({(r['pair']['scene'],r['pair']['strategy']) for r in rows}):
        group=[r for r in rows if r['pair']['scene']==scene and r['pair']['strategy']==strategy]
        groups.setdefault(scene,{})[strategy]={k:dict(n=len(group),median_delta=statistics.median(r['metrics'][k]['delta'] for r in group),outside_after=sum(not r['metrics'][k]['inside_after'] for r in group)) for k in data['metrics']}
    return dict(kind='paired_observations',before=data['before'],after=data['after'],targets=data['metrics'],groups=groups,rows=rows)

def frames(data,base):
    from PIL import Image,ImageChops
    paths=data['frames']
    require(len(paths)>=2,'need at least two frames')
    last=None
    changes=[]
    for name in paths:
        with Image.open(base/name) as src:
            im=src.convert('RGBA')
        if 'region' in data:
            x,y,w,h=data['region']
            require(0<=x<x+w<=im.width and 0<=y<y+h<=im.height,'region outside frame')
            im=im.crop((x,y,x+w,y+h))
        if last is not None:
            require(last.size==im.size,'mismatched frame dimensions')
            diff=ImageChops.difference(last,im)
            bands=diff.split()
            peak=bands[0]
            for band in bands[1:]:
                peak=ImageChops.lighter(peak,band)
            changes.append(dict(to=name,changed_pixels=im.width*im.height-peak.histogram()[0],bbox=peak.getbbox()))
        last=im
    return dict(kind='pixel_deltas',size=last.size,changes=changes)

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('mode',choices=['timing','compare','frames'])
    cli.add_argument('input',type=Path)
    args=cli.parse_args()
    try:
        d=load(args.input)
        result=timing(d) if args.mode=='timing' else {'compare':compare,'frames':frames}[args.mode](d,args.input.parent)
        print(json.dumps(result,ensure_ascii=True,indent=2,allow_nan=False))
    except (ValueError,KeyError,IndexError,TypeError,OSError,ImportError) as exc:
        sys.exit('No comparison: '+str(exc))
