"""Explicit analytical/Monte Carlo model, not an automatic verdict on game difficulty."""
from __future__ import annotations
import math, pathlib, random, statistics
from studio import digest, read_json, result, write_json

def analyze(input_path,report_path):
 envelope=read_json(input_path)
 cfg=envelope.get('data',envelope)
 if not isinstance(cfg,dict): raise ValueError('Input data must be a JSON object')
 attacker=cfg.get('attacker',cfg); target=cfg.get('target',cfg)
 damage=float(attacker.get('damage',0)); interval=float(attacker.get('attack_interval',0)); hp=float(target.get('hp',target.get('target_hp',0)))
 accuracy=float(attacker.get('accuracy',1)); uptime=float(attacker.get('uptime',1)); chance=float(attacker.get('crit_chance',0)); multiplier=float(attacker.get('crit_multiplier',2)); reduction=float(target.get('flat_reduction',0))
 first=float(cfg.get('first_hit_seconds',0)); trials=int(cfg.get('trials',1000)); seed=int(cfg.get('seed',1))
 values=[damage,interval,hp,accuracy,uptime,chance,multiplier,reduction,first]
 if not all(math.isfinite(x) for x in values): raise ValueError('All model inputs must be finite')
 if damage<=0 or interval<=0 or hp<=0: raise ValueError('damage, attack_interval and target_hp must be positive')
 if not all(0<=p<=1 for p in [accuracy,uptime,chance]): raise ValueError('accuracy, uptime and crit_chance must be between 0 and 1')
 if multiplier<1 or min(reduction,first)<0 or not 1<=trials<=100000: raise ValueError('Invalid multiplier, reduction, first hit, or trial count')
 normal=max(0,damage-reduction); critical=max(0,damage*multiplier-reduction)
 expected=(1-chance)*normal+chance*critical
 dps=expected/interval*accuracy*uptime
 ideal_hits=math.ceil(hp/normal) if normal>0 else None
 ideal_ttk=first+(ideal_hits-1)*interval if ideal_hits else None
 simulated=[]; censored=0
 if dps>0:
  rng=random.Random(seed)
  for _ in range(trials):
   remaining=hp; count=0
   while remaining>0 and count<100000:
    count+=1
    if rng.random()<=accuracy: remaining-=critical if rng.random()<chance else normal
   if remaining>0: censored+=1
   else: simulated.append(first+(count-1)*interval/uptime)
 else: censored=trials
 ordered=sorted(simulated)
 def quantile(q): return ordered[round((len(ordered)-1)*q)] if ordered else None
 output=result('passed',evidence_kind='computed',input_path=str(pathlib.Path(input_path).resolve()),input_sha256=digest(input_path),
  source_resource_sha256=envelope.get('resource_sha256'),engine=envelope.get('engine'),
  model={'damage':damage,'attack_interval':interval,'target_hp':hp,'accuracy':accuracy,'uptime':uptime,'crit_chance':chance,'crit_multiplier':multiplier,'flat_reduction':reduction,'first_hit_seconds':first,'seed':seed,'trials':trials},
  analytical={'expected_damage_per_hit':expected,'expected_effective_dps':dps,'ideal_hits_without_crit':ideal_hits,'ideal_ttk_without_crit':ideal_ttk},
  simulation={'completed':len(simulated),'censored':censored,'mean_ttk':statistics.fmean(simulated) if simulated else None,'p10':quantile(.1),'p50':quantile(.5),'p90':quantile(.9)},
  assumptions=['independent hit and crit rolls','flat reduction applied after crit','constant attack interval','uptime modeled by spacing attempts','no movement, collision, AI, stagger or area damage'],
  calibration='not_performed',game_balance_verdict='not_measured')
 write_json(report_path,output)
 return output
