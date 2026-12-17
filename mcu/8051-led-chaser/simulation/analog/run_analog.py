"""Reproducible electrical checks using the installed, real ngspice library.

This is a load/RC model, NOT a transistor model of the AT89C51 or its crystal.
The pin clamp in DC tests asks how much load current is required at VOL=0.45V.
"""
from pathlib import Path
import ctypes as C,os,json,csv,hashlib
import numpy as np

ROOT=Path(__file__).resolve().parent
DLL=Path(os.environ.get('NGSPICE_LIBRARY', 'ngspice.dll'))
BIN=DLL.resolve().parent
class Vector(C.Structure):
    _fields_=[('name',C.c_char_p),('type',C.c_int),('flags',C.c_short),('real',C.POINTER(C.c_double)),('complex',C.c_void_p),('length',C.c_int)]
class Spice:
    def __init__(self):
        self.dllpath=os.add_dll_directory(str(BIN)) if os.name=='nt' else None
        self.lib=C.CDLL(str(DLL));self.log=[]
        self.callback=C.CFUNCTYPE(C.c_int,C.c_char_p,C.c_int,C.c_void_p)(self.output)
        self.lib.ngSpice_Init.argtypes=[C.c_void_p]*7
        self.lib.ngSpice_Init.restype=C.c_int
        self.lib.ngSpice_Command.argtypes=[C.c_char_p];self.lib.ngSpice_Command.restype=C.c_int
        self.lib.ngSpice_Circ.argtypes=[C.POINTER(C.c_char_p)];self.lib.ngSpice_Circ.restype=C.c_int
        self.lib.ngGet_Vec_Info.argtypes=[C.c_char_p];self.lib.ngGet_Vec_Info.restype=C.POINTER(Vector)
        assert self.lib.ngSpice_Init(C.cast(self.callback,C.c_void_p),None,None,None,None,None,None)==0
        self.cmd('version')
        self.version='\n'.join(self.log)
        self.has_circuit=False
    def output(self,msg,ident,user):
        self.log.append(msg.decode('utf-8',errors='replace'));return 0
    def cmd(self,command):
        status=self.lib.ngSpice_Command(command.encode('ascii'))
        if status:raise RuntimeError((command,status,self.log[-12:]))
    def run(self,name,text,vectors):
        if self.has_circuit:
            self.cmd('destroy all');self.cmd('remcirc')
        start=len(self.log)
        (ROOT/(name+'.cir')).write_text(text,encoding='ascii')
        lines=[line.encode('ascii') for line in text.splitlines()]
        array=(C.c_char_p*(len(lines)+1))(*lines,None)
        status=self.lib.ngSpice_Circ(array)
        if status:raise RuntimeError((status,self.log[start:]))
        self.has_circuit=True
        self.cmd('run')
        result={}
        for name_v in vectors:
            ptr=self.lib.ngGet_Vec_Info(name_v.encode('ascii'))
            if not ptr:raise RuntimeError((name_v,self.log[start:]))
            info=ptr.contents
            assert info.length>0 and info.real
            result[name_v]=np.ctypeslib.as_array(info.real,shape=(info.length,)).copy()
        logs=self.log[start:]
        assert not any('fatal' in l.lower() or 'timestep too small' in l.lower() for l in logs),logs
        (ROOT/(name+'.log')).write_text('\n'.join(logs),encoding='utf-8')
        return result

def save_csv(name,columns):
    keys=list(columns)
    with (ROOT/(name+'.csv')).open('w',newline='',encoding='utf-8-sig') as out:
        writer=csv.writer(out);writer.writerow(keys)
        writer.writerows(zip(*(columns[k] for k in keys)))

LED='.model YELLOW D(Is=1e-19 N=2 Rs=2 Cjo=10p Eg=2.1)'
def dc_case(r,vcc=5.,vol=.45):
    lines=[f'AT89C51 photo LED load demand R={r} VCC={vcc} VOL={vol}',
           '* Pin voltage is a test clamp, NOT an AT89C51 transistor model.',
           '* Yellow LED model is illustrative: original diode part number unknown.',
           f'VSUP vcc 0 {vcc}',LED]
    for i in range(8):
        lines += [f'D{i} vcc led{i} YELLOW',f'RLED{i} led{i} p{i} {r}',
                  f'RP{i} vcc p{i} 10k',f'VP{i} p{i} 0 {vol}']
    return '\n'.join(lines+['.op','.end'])

def reset_case(r,rise,internal=100000):
    start=.001;stop=max(.15,rise+.12)
    return f'''AT89C51 photo reset Rext={r}, C=10uF, VCC rise={rise}s
* RST internal pull-down nominal 100k within datasheet 50k to 300k.
* Oscillator startup is not modeled. No switch pressed in this test.
VSUP vcc 0 PWL(0 0 {start} 0 {start+rise} 5 {stop} 5)
C3 vcc rst 10u
R1 rst 0 {r}
RINTERNAL rst 0 {internal}
.options reltol=1e-6 abstol=1e-12
.tran 10u {stop} 0 10u
.end
'''

def measure_reset(data,rise):
    t=data['time'];s=data['vcc'];r=data['rst']
    # Check only after the supply first enters the 4.0V specified DC range.
    valid=(s>=4.) & (r>=.7*s)
    dt=np.diff(t)
    high_duration=float(np.sum(dt[(valid[:-1]&valid[1:])]))
    end=.001+rise
    high5=(t>=end)&(r>=3.5)
    return {'valid_RST_high_after_VCC_4V_ms':1000*high_duration,
            'RST_at_end_of_ramp_V':float(np.interp(end,t,r)),
            'RST_peak_V':float(r.max()),
            'valid_RST_high_after_ramp_ms':float(np.sum(dt[(high5[:-1]&high5[1:])])*1000),
            'note':'Clock startup is not included; high pulse alone does not verify oscillator startup.'}

def main():
    s=Spice();results={'engine':s.version,'dll_sha256':hashlib.sha256(DLL.read_bytes()).hexdigest(),
        'conditions':{'supply_V':5,'firmware_clock_Hz':12000000,'temperature_C':27,
        'led_model':'illustrative diode, Is=1e-19 N=2 Rs=2; actual LED unknown',
        'load_test_VOL_V':.45,'RP_each_ohm':10000,'reset_cap_F':1e-5,'RST_internal_ohm':100000},
        'dc':[],'reset':[]}
    for r in [120,1500]:
        name=f'load_R{r}'
        d=s.run(name,dc_case(r),['vcc','p0','led0']+[f'vp{i}#branch' for i in range(8)])
        pin=float(d['vp0#branch'][0]);led=float((d['led0'][0]-d['p0'][0])/r)
        item={'R_LED_ohm':r,'pin_sink_demand_mA':pin*1000,'LED_current_mA':led*1000,
              'pullup_current_mA':(5-.45)/10000*1000,
              'P0_total_all8_on_mA':sum(float(d[f'vp{i}#branch'][0]) for i in range(8))*1000,
              'within_10mA_pin_limit':pin<=.010,'within_3p2mA_VOL_test_condition':pin<=.0032,
              'within_26mA_port_limit':pin*8<=.026}
        results['dc'].append(item);save_csv(name,{k:v for k,v in d.items()})
    # Check load demand across ordinary supply and VOL planning cases.
    sweep=[]
    for r in [120,1500]:
        for v in [4.5,5.,5.5]:
            for vol in [0.,.45]:
                name=f'load_sweep_R{r}_V{v}_VOL{vol}'.replace('.','p')
                d=s.run(name,dc_case(r,v,vol),['vp0#branch'])
                i=float(d['vp0#branch'][0])*1000
                sweep.append({'R_LED_ohm':r,'VCC_V':v,'VOL_clamp_V':vol,'pin_sink_demand_mA':i,'all8_mA':i*8})
    results['dc_sweep']=sweep
    for r in [200,10000]:
        for rise in [1e-6,.001,.01,.1]:
            name=f'reset_R{r}_rise{rise:g}'.replace('.','p')
            d=s.run(name,reset_case(r,rise),['time','vcc','rst'])
            save_csv(name,d)
            item={'R_RESET_ohm':r,'rise_time_ms':rise*1000,**measure_reset(d,rise)}
            results['reset'].append(item)
    # Manual reset, with the existing pushbutton in parallel with C3.
    manual='''AT89C51 manual reset after a 10ms power ramp
VSUP vcc 0 PWL(0 0 1m 0 11m 5 100m 5)
C3 vcc rst 10u
R1 rst 0 200
RINTERNAL rst 0 100k
VBUTTON button 0 PULSE(0 1 40m 1u 1u 20m 100m)
SBUTTON vcc rst button 0 CONTACT
.model CONTACT SW(Ron=1 Roff=1e12 Vt=0.5 Vh=0.05)
.tran 10u 100m 0 10u
.end
'''
    d=s.run('manual_reset_R200',manual,['time','vcc','rst','button'])
    save_csv('manual_reset_R200',d)
    results['manual_reset']={'R_RESET_ohm':200,'button_on_s':.04,'button_hold_s':.02,
        'RST_at_50ms_V':float(np.interp(.05,d['time'],d['rst'])),
        'note':'Assumes oscillator already running; switch Ron=1ohm is an illustrative contact model.'}
    (ROOT/'analog_results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
    (ROOT/'ngspice_session.log').write_text('\n'.join(s.log),encoding='utf-8')
    print(json.dumps({'dc':results['dc'],'reset':results['reset']},ensure_ascii=False,indent=2))

if __name__=='__main__':main()
