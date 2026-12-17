from pathlib import Path

root = Path(__file__).resolve().parent.parent
source = (root / 'build_replica.py').read_text(encoding='utf-8')
source = source.replace("OUT=Path(__file__).parent/'AT89C51_电路复刻'", "OUT=Path(__file__).parent/'circuit'")
extra = '''
# P3.0 indicator from the full reference photograph.
place('R','R2','120',234.95,160.02,(232.41,154.94),(232.41,157.48),angle=90)
items[-1] = items[-1].replace('(at 232.41 154.94 0)', '(at 232.41 154.94 90)').replace('(at 232.41 157.48 0)', '(at 232.41 157.48 90)')
place('LED','D1','LED-YELLOW',279.4,177.8,(284.48,175.26),(284.48,179.07))
wire((189.23,160.02),(227.33,160.02))
wire((242.57,160.02),(279.4,160.02),(279.4,170.18))
wire((279.4,185.42),(279.4,190.5))
power('GND',279.4,190.5)
'''
source = source.replace("sch='(kicad_sch", extra + "\nsch='(kicad_sch", 1)
exec(compile(source, str(root / 'build_replica.py'), 'exec'), {'__file__': str(Path(__file__).resolve())})
