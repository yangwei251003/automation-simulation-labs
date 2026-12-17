"""Run with Python 3 and Node.js. No device or network required."""
from pathlib import Path
import csv, json, re, runpy, subprocess
root = Path(__file__).parent
model = runpy.run_path(str(root / 'mcu/rs485/protocol_model.py'))
vectors = []
for addr in (1, 2):
    for cmd in (0, 1):
        net = model['Network']()
        assert net.execute(addr, cmd)
        vectors.append([addr, cmd, net.log])
for folder, expected in [
    ('traffic-lights', ['T#10s','T#3s']*2),
    ('sequenced-lights', ['T#2s']*3 + ['T#500ms']*2),
    ('frame-counters', ['T#125ms','1','4','0','1','4','0'])
]:
    xml = (root / 'plc' / folder / 'Main.xml').read_text(encoding='utf-8')
    assert re.findall('<ConstantValue>(.*?)</ConstantValue>', xml) == expected
sim = root / 'mcu/8051-led-chaser/simulation'
html = (sim/'report/index.html').read_text(encoding='utf8')
points = json.loads(html.split('const data=')[1].split(';let t=')[0])['samples']
with (sim/'firmware/p0_trace.csv').open(encoding='utf-8-sig') as f:
    samples = list(csv.DictReader(f))
assert len(samples) == len(points) == 18
for row, s in zip(samples, points):
    assert (float(row['time_s']), int(row['states']), row['p0_hex']) == (s['time_s'], s['states'], s['P0'])
checks = """
const ok=require('node:assert/strict')
for(const [addr,cmd,trace] of vectors){
 const result=packets(addr,cmd,'')
 ok.equal(result.length,trace.length)
 result.forEach((r,i)=>ok(trace[i].includes(r.frame.split(' ·')[0])))
 ok.equal(packets(addr,cmd,'offline').length,4)
 ok.equal(packets(addr,cmd,'bad').at(-1).frame,'F0')
}
ok.deepEqual(sample(9,'reset'),[0,0,0,'0xC0','0xC0'])
ok.equal(sample(3,'roll')[2],0)
ok.equal(sample(13,'hold')[2],2)
"""
script=(root/'bench.js').read_text(encoding='utf8').split("addEventListener(")[0]
subprocess.run(['node','-'], input=(script+'\nconst vectors='+json.dumps(vectors)+';\n'+checks).encode(),check=True)
print('Verified PLC constants, 18 archived samples, RS-485 vectors and counter transitions.')
