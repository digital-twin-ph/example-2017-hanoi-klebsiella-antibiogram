"""The antibiogram computed again without Fieldwork, from the same two files.

Run from the repository's root:  python check/reference.py > check/reference.json
Needs openpyxl. Reads data/mmc2.xlsx (the article's appendix 2) and data/eucast-v17-breakpoints.csv.

Each MIC is read against EUCAST v17 by its bound only:
  exact x       S if x <= S, R if x > R, otherwise I
  <=x           S if x <= S, otherwise not interpretable (NI): the true MIC could lie on either side
  >=x           R if x > R, otherwise NI
Trimethoprim-sulfamethoxazole is divided by 20 first: EUCAST gives it as trimethoprim, the panel writes both.
NI is counted and left out of the share resistant. A drug with no breakpoint is left out.

First isolate per patient: environmental samples left out; each patient's isolate with the smallest rank, where
rank = round x 100 + specimen x 10 + plate (specimen: sputum 0, urine 1, pus 2, stool 3; plate: ESBL 0, CRE 1);
no patient has two isolates of the same rank, so nothing else is needed.
"""
import csv, json, re, sys
from collections import Counter
import openpyxl

wb = openpyxl.load_workbook('data/mmc2.xlsx', read_only=True, data_only=True)

def sheet(name):
    rows = [r for r in wb[name].iter_rows(values_only=True)]
    head = [str(h).strip() if h is not None else '' for h in rows[0]]
    return [dict(zip(head, r)) for r in rows[1:] if any(v not in (None, '') for v in r)]

def text(v):
    if v is None: return ''
    if isinstance(v, float) and v.is_integer(): return str(int(v))
    return str(v).strip()

tests = {text(r['laneid']): r for r in sheet('phenotypic data')}
isolates = sheet('genotypic data')
SAMPLE = 'sample types [samplecollection.csv]samplecollection!$G$324'
breakpoints = {b['drug']: b for b in csv.DictReader(open('data/eucast-v17-breakpoints.csv')) if b['S_at_most']}

def reading(written, s, r, divide):
    m = re.match(r'^(<=|>=)?([0-9.]+)$', written)
    if not m: return None                       # NA: not tested
    sign, x = m.group(1) or '=', float(m.group(2)) / divide
    if sign == '=': return 'S' if x <= s else 'R' if x > r else 'I'
    if sign == '<=': return 'S' if x <= s else 'NI'
    return 'R' if x > r else 'NI'

def antibiogram(rows):
    out = {}
    for drug, b in breakpoints.items():
        s, r, divide = float(b['S_at_most']), float(b['R_above']), float(b['divide_by'])
        eucast, vitek = Counter(), Counter()
        for row in rows:
            t = tests[text(row['laneid'])]
            got = reading(text(t['VitekMIC' + drug]), s, r, divide)
            if got is None: continue
            eucast[got] += 1; vitek[text(t['VitekSR' + drug])] += 1
        decided = eucast['S'] + eucast['I'] + eucast['R']
        tested = sum(eucast.values())
        out[drug] = {'tested': tested, 'S': eucast['S'], 'I': eucast['I'], 'R': eucast['R'], 'NI': eucast['NI'],
                     'percentR': round(100 * eucast['R'] / decided, 6) if decided else None,
                     'vitekR': vitek['R'], 'vitekPercentR': round(100 * vitek['R'] / tested, 6) if tested else None}
    return out

ROUND = lambda t: int(text(t)[1:]) if text(t).startswith('T') else None
SPECIMEN = {'SP': 0, 'UR': 1, 'PS': 2, 'ST': 3}
PLATE = {'ESBL': 0, 'CRE': 1}
patients = [g for g in isolates if text(g[SAMPLE]) != 'ENV']
first = {}
for order, g in enumerate(patients):
    rank = ROUND(g['coTTection_times']) * 100 + SPECIMEN[text(g[SAMPLE])] * 10 + PLATE[text(g['cre_esbl_vre'])]
    pid = text(g['patientID'])
    if pid not in first or rank < first[pid][0]: first[pid] = (rank, order, g)
chosen = [v[2] for v in first.values()]
ties = Counter(text(g['patientID']) for g in patients
               if (ROUND(g['coTTection_times']) * 100 + SPECIMEN[text(g[SAMPLE])] * 10 + PLATE[text(g['cre_esbl_vre'])])
               == first[text(g['patientID'])][0])
hospital = lambda g: 'Bach Mai' if text(g['patientID']).startswith('BM') else 'National Hospital for Tropical Diseases'

json.dump({
    'isolates': len(isolates), 'patientIsolates': len(patients), 'patients': len(first),
    'tiesLeftAfterRank': sum(1 for n in ties.values() if n > 1),
    'firstIsolates': sorted(text(g['laneid']) for g in chosen),
    'all': antibiogram(isolates),
    'first': antibiogram(chosen),
    'firstByHospital': {h: antibiogram([g for g in chosen if hospital(g) == h])
                        for h in ('Bach Mai', 'National Hospital for Tropical Diseases')},
}, sys.stdout, indent=1)
print()
