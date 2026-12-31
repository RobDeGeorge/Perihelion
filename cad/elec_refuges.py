"""The refuges that are really there: source/halls.py without the numbers that set A has taken out (schedules/A_refuges.csv). The others keep their numbers."""
import os, csv, sheet, halls as HL
K_ = HL.NAC['k']; H_ = (1+K_*K_)**.5
NEW = {142: HL.refuge('reactor', -31.7, -358.5, -32., 1, 0, 4, False), 143: HL.refuge('engine', 8.3, -403.4, -28., 1, 0, 4, False), 144: HL.refuge('engine', -8.3, -403.4, -28., -1, 0, 4, False), 145: HL.refuge('nacelle', 102.4, -376.8, -4., -K_/H_, 1/H_, 4, False), 146: HL.refuge('nacelle', -102.4, -376.8, -4., K_/H_, 1/H_, 4, False)}      # cabins of set A, decided on 31 December, not yet in source/halls.py: door from A_refuges.csv of set A
def refuge_list():
    """[(index in halls.REFUGES, refuge)]; R1 has index 0"""
    f = os.path.join(sheet.HERE, 'schedules', 'A_refuges.csv'); keep = {q['Refuge'] for q in csv.DictReader(open(f, encoding='utf-8-sig'))} if os.path.exists(f) else None; return [(i, q) for i, q in enumerate(HL.REFUGES) if keep is None or f'R{i+1}' in keep]+[(n-1, q) for n, q in NEW.items() if n > len(HL.REFUGES)]
