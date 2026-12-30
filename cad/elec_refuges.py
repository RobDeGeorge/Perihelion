"""The refuges that are really there: source/halls.py without the numbers that set A has taken out (schedules/A_refuges.csv). The others keep their numbers."""
import os, csv, sheet, halls as HL
def refuge_list():
    """[(index in halls.REFUGES, refuge)]; R1 has index 0"""
    f = os.path.join(sheet.HERE, 'schedules', 'A_refuges.csv'); keep = {q['Refuge'] for q in csv.DictReader(open(f, encoding='utf-8-sig'))} if os.path.exists(f) else None; return [(i, q) for i, q in enumerate(HL.REFUGES) if keep is None or f'R{i+1}' in keep]
