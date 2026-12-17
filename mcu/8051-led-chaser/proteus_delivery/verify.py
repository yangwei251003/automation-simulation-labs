import json,re,xml.etree.ElementTree as E
from pathlib import Path
p=Path(__file__).parent
t=E.parse(p/'circuit/netlist.xml')
nets=[{(n.get('ref'),n.get('pin')) for n in x.findall('node')} for x in t.findall('.//nets/net')]
rs=['R11','R13','R14','R15','R16','R17','R18','R19']
checks=[]
def check(name,nodes):
    assert set(nodes) in nets, name
    checks.append(name)
for i,r in enumerate(rs):
    check(f'P0.{i}',[('U1',str(39-i)),('RP1',str(i+2)),(r,'2')])
    check(f'LED{i}',[(f'D{i+8}','1'),(r,'1')])
check('XTAL1',[('C1','2'),('X1','1'),('U1','19')])
check('XTAL2',[('C2','2'),('X1','2'),('U1','18')])
check('RST',[('SW1','2'),('C3','2'),('R1','1'),('U1','9')])
check('P3.0',[('U1','10'),('R2','1')])
check('D1 anode',[('R2','2'),('D1','2')])
check('GND',[('C1','1'),('C2','1'),('R1','2'),('U1','20'),('D1','1')])
check('VCC',[('SW1','1'),('C3','1'),('RP1','1'),('U1','31'),('U1','40')]+[(f'D{i+8}','2') for i in range(8)])
samples=re.findall(r'^SAMPLE states=(\d+) P0=0x([A-F0-9]+) P3=0x([A-F0-9]+)',(p/'firmware/simulator.log').read_text(),re.M)
assert len(samples)==17
for i,(time,p0,p3) in enumerate(samples):
    assert int(p0,16)==(255^(1<<(i%8)))
    assert int(p3,16)&1 == (1 if i%2==0 else 0)
intervals=[(int(b[0])-int(a[0]))/1e6 for a,b in zip(samples,samples[1:])]
result=dict(schematic='PASS',components=len(t.findall('.//components/comp')),nets_checked=len(checks),firmware_keil_simulator='PASS',samples=len(samples),step_seconds_min=min(intervals),step_seconds_max=max(intervals),proteus_integrated_simulation='NOT_COMPLETED')
(p/'verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
