"""Replay measured Keil P0 samples into a SPICE load fixture (one-way).
No analogue feedback to the CPU, crystal startup, or MCU output transistor model.
"""
from pathlib import Path
import json
import numpy as np
from run_analog import Spice,LED,save_csv,ROOT

samples=json.loads((ROOT.parent/'firmware/results.json').read_text(encoding='utf-8'))['samples']
stop=float(samples[-1]['time_s'])+.15
def circuit(resistance):
    lines=[f'Keil P0 trace driving LED load fixture R={resistance}',
           '* One-way P0 sample replay. Ideal low-level clamp=0.45V.',
           '* Not a coupled full AT89C51 simulation.',
           'VSUP vcc 0 5','VLOW low 0 0.45',LED,
           '.model P0TEST SW(Ron=0.01 Roff=1e12 Vt=0.5 Vh=0.05)']
    for i in range(8):
        values=['0 0'];last=0
        for row in samples:
            t=row['time_s'];state=int(not (int(row['P0'],16)&(1<<i)))
            if state!=last:values.extend([f'{t:.9f} {last}',f'{t+1e-7:.9f} {state}']);last=state
        values.append(f'{stop} {last}')
        lines += [f'VCTRL{i} ctrl{i} 0 PWL('+ ' '.join(values)+')',
            f'D{i} vcc led{i} YELLOW',f'RLED{i} led{i} p{i} {resistance}',
            f'RP{i} vcc p{i} 10k',f'VPIN{i} p{i} sink{i} 0',
            f'SP0{i} sink{i} low ctrl{i} 0 P0TEST']
    return '\n'.join(lines+[f'.tran 1m {stop} 0 1m','.end'])

s=Spice();summary=[]
for resistance in [120,1500]:
    name=f'keil_trace_load_R{resistance}'
    vectors=['time']+[f'p{i}' for i in range(8)]+[f'led{i}' for i in range(8)]+[f'vpin{i}#branch' for i in range(8)]
    d=s.run(name,circuit(resistance),vectors)
    columns={'time_s':d['time']}
    currents=[]
    for i in range(8):
        led=(d[f'led{i}']-d[f'p{i}'])/resistance*1000
        columns[f'LED_D{i+8}_mA']=led
        columns[f'P0_{i}_sink_mA']=d[f'vpin{i}#branch']*1000
        currents.append(led)
    save_csv(name,columns)
    checks=[]
    for a,b in zip(samples[1:-1],samples[2:]):
        t=(a['time_s']+b['time_s'])/2
        measured=np.array([np.interp(t,d['time'],v) for v in currents])
        active=np.array([not bool(int(a['P0'],16)&(1<<i)) for i in range(8)])
        assert np.all(measured[active]>1) and np.all(np.abs(measured[~active])<.001),(a,measured)
        checks.append({'time_s':t,'P0':a['P0'],'LED_on':int(np.argmax(active))+8,'LED_current_mA':float(measured[active][0])})
    summary.append({'R_LED_ohm':resistance,'sampled_lit_states':len(checks),'pattern_matches_Keil':True,
                    'peak_LED_current_mA':float(np.array(currents).max()),'checks':checks})
(ROOT/'trace_load_results.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps([{k:v for k,v in row.items() if k!='checks'} for row in summary]))
