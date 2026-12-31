"""Writes manual.json for example-2017-hanoi-klebsiella-antibiogram. Run from the repository root: python3 scripts/make-manual.py ."""
import json, sys, pathlib

repo = pathlib.Path(sys.argv[1])
DRUGS = ['Amikacin', 'AmoxClav', 'Ampicillin', 'Aztreonam', 'Cefalotin', 'Cefepime', 'Cefotaxime', 'Cefoxitin',
         'Ceftazidime', 'Cefuroxime', 'CefuroximeAxetil', 'Ciprofloxacin', 'Ertapenem', 'Gentamicin', 'Meropenem',
         'PipTaz', 'Tigecycline', 'Tobramycin', 'Trimethoprim', 'TrimethoSulf']
SAMPLE = 'sample types [samplecollection.csv]samplecollection!$G$324'
TESTS, ISOLATES, BREAKPOINTS = 'Susceptibility tests, one row per isolate', 'Isolates and their patients', 'EUCAST v17 breakpoints'
EACH, READ = 'Each test, its bound and its number', 'Each test read against EUCAST v17, by its bound'
ALL, RANKED, FIRST, BYHOSP = ('Antibiogram, all 357 isolates', "Each patient's isolates, ranked", "Each patient's first isolate",
                              'Antibiogram, first isolate per patient, by hospital')
QUESTION = 'Which drugs still work on K. pneumoniae from two ICUs in Hanoi, read against EUCAST v17?'

steps = []
def s(**k): steps.append(k)
def note(t): s(note=t)
def label(prefix, value): s(fill=f'{prefix}-label', label='Label', value=value); s(click=f'[data-label-form="{prefix}-label"] button', label='Apply label')

def table(as_, path, sheet, keys, values, lab, why):
    note(why)
    s(add='table_input', **{'as': as_}); s(select=as_)
    s(click='#configure-step', label='Configure\u2026', opens='Tabular data')
    s(file='table-file', label='CSV, Excel, Stata, Parquet or PSMSL file', path=path, dialog='Tabular data')
    if sheet: s(choose='table-sheet', label='Sheet', value=sheet, dialog='Tabular data')
    s(choose='table-shape', label='Shape of the file', value='wide', shown='Wide \u00b7 one row per subject, a column per variable', dialog='Tabular data')
    if keys is None:
        note('A file this narrow lists its columns in the dialog: its words are proposed as keys and its numbers as values, as wanted here.')
        s(click='#table-dialog #config-apply', label='Apply', dialog='Tabular data'); label('table', lab); return
    s(click='#table-keys-choose', label='Include these columns\u2026', opens='Key columns', dialog='Tabular data')
    s(fill='table-keys-paste', label='Columns to keep, pasted or typed', value=', '.join(keys), dialog='Key columns')
    s(click='#table-keys-keep', label='Keep these', dialog='Key columns'); s(click='#table-keys-done', label='Done', dialog='Key columns')
    if values:
        s(click='#table-values-choose', label='Choose value columns\u2026', opens='Value columns', dialog='Tabular data')
        s(fill='table-values-paste', label='Columns to keep, pasted or typed', value=', '.join(values), dialog='Value columns')
        s(click='#table-values-keep', label='Keep these', dialog='Value columns'); s(click='#table-values-done', label='Done', dialog='Value columns')
    s(click='#table-dialog #config-apply', label='Apply', dialog='Tabular data')
    label('table', lab)

def query(as_, inputs, sql, lab, why, units=None):
    note(why)
    s(add='query_tables', **{'as': as_})
    if len(inputs) == 1: s(connect={'from': inputs[0], 'to': as_, 'port': 'records'})
    s(select=as_); label('query', lab)
    s(click='#configure-step', label='Configure\u2026', opens='Query tables with SQL')
    if len(inputs) > 1: s(fill='query-count', label='How many tables it reads', value=str(len(inputs)), dialog='Query tables with SQL')
    s(fill='query-text', label='The query', value=sql, dialog='Query tables with SQL')
    s(click='#config-apply', label='Apply', dialog='Query tables with SQL')
    if len(inputs) == 1: show(f'{as_}-shown', as_, lab)
    if len(inputs) > 1:
        for n, i in enumerate(inputs): s(connect={'from': i, 'to': as_, 'port': 'records' if n == 0 else f'records_{n + 1}'})
    show(f'{as_}-shown', as_, lab)
    if units:
        note('Each number the query made is a concentration. Give it its unit, so a rule compares measurements.')
        s(select=as_); s(click='#configure-step', label='Configure\u2026', opens='Query tables with SQL')
        for column, unit in units.items():
            s(fill=f'[data-query-unit="{column}"]', label=f'Unit of {column}', value=unit, dialog='Query tables with SQL')
        s(click='#config-apply', label='Apply', dialog='Query tables with SQL')

def show(as_, from_, lab):
    s(add='table_output', **{'as': as_}); s(connect={'from': from_, 'to': as_, 'port': 'table'})
    s(select=as_); s(fill='table-label', label='Label', value=lab); s(run=True)

s(click='#new-project', label='New project', opens='New project')
s(fill='project-name-input', label='Name', value='Klebsiella pneumoniae in two ICUs in Hanoi', dialog='New project')
for t in ('publication', 'gallery'):
    s(click=f'label:has(input[name="project-target-new"][value="{t}"])', label=t.capitalize(), dialog='New project')
s(click='#project-create', label='Create project', dialog='New project')
s(fill='workflow-name-edit', view='project', label='This workflow\u2019s name \u2014 the question it answers', value=QUESTION)
note('357 K. pneumoniae isolates from 69 patients in the intensive care units of Bach Mai Hospital and the National Hospital '
     'for Tropical Diseases, Hanoi, June 2017 to January 2018, and from their bed spaces. Every swab was grown on two '
     'selective plates, one for ESBL producers and one for carbapenem-resistant organisms, and the panel measured each '
     'isolate\u2019s MIC to 20 drugs. The question: which drugs still work, read against today\u2019s breakpoints rather '
     'than the instrument\u2019s own calls.')
s(source={'what': 'Appendix 2 of Pham and others, Lancet Microbe 2023 (doi:10.1016/S2666-5247(22)00338-X, CC BY 4.0), '
          'one sheet of susceptibility tests and one of isolates, byte for byte', 'names': ['mmc2.xlsx'], 'from': 'this repository, under data/'})
table('tests', 'data/mmc2.xlsx', 'phenotypic data', ['ID', 'laneid'] + [f'Vitek{k}{d}' for d in DRUGS for k in ('MIC', 'SR')], [],
      TESTS, 'The workbook has five sheets. Its phenotypic data sheet holds each isolate\u2019s MIC as the panel wrote it, '
      'with its bound in the same cell (<=2, >=32, 16), and the panel\u2019s own call beside it. They are read as written, '
      'so every column is a key.')
table('isolates', 'data/mmc2.xlsx', 'genotypic data', ['supplier Name', 'patientID', 'laneid', 'outcome', 'coTTection_times', SAMPLE,
      'cre_esbl_vre', 'collection_date'], ['length of stay'], ISOLATES,
      'Its genotypic data sheet ties each isolate to a patient, a round of sampling (T1 to T10), a specimen (ST stool, SP '
      'sputum, UR urine, PS pus, ENV a bed space) and the plate it grew on (cre_esbl_vre).')
s(source={'what': 'EUCAST Clinical breakpoint tables, version 17.0, Enterobacterales: the breakpoints for the panel\u2019s drugs, '
          'quoted with the row each comes from. \u00a9 EUCAST; the table itself is not carried', 'names': ['eucast-v17-breakpoints.csv'],
          'from': 'this repository, under data/'})
table('breakpoints', 'data/eucast-v17-breakpoints.csv', None, None, None,
      BREAKPOINTS, 'EUCAST writes a breakpoint pair as S at most one number and R above another. Three of the panel\u2019s drugs '
      'have none for Klebsiella, and the table says why. Trimethoprim-sulfamethoxazole\u2019s are for trimethoprim alone.')

unions = '\n  UNION ALL '.join(f"SELECT laneid, '{d}' AS drug, \"VitekMIC{d}\" AS written, \"VitekSR{d}\" AS vitek FROM \"{TESTS}\"" for d in DRUGS)
split_bound = "CASE WHEN SUBSTR(t.written, 1, 2) IN ('<=', '>=') THEN SUBSTR(t.written, 1, 2) ELSE '=' END"
split_number = "CAST(CASE WHEN SUBSTR(t.written, 1, 2) IN ('<=', '>=') THEN SUBSTR(t.written, 3) ELSE t.written END AS REAL) / b.divide_by"
query('each', ['tests', 'breakpoints'],
      f"-- One row per isolate and drug. The bound (<=, >= or = for an exact reading) is split from its number;\n"
      f"-- a drug the panel did not test (NA) and a drug with no breakpoint are left out.\n"
      f"-- Trimethoprim-sulfamethoxazole's MIC is divided by 20: EUCAST gives it as trimethoprim, in the ratio 1:19.\n"
      f"WITH tests AS (\n  {unions}\n)\n"
      f"SELECT t.laneid, t.drug, t.written,\n  {split_bound} AS bound,\n  {split_number} AS mic,\n"
      f"  b.S_at_most, b.R_above,\n  {split_number} - b.S_at_most AS above_S,\n  {split_number} - b.R_above AS above_R,\n  t.vitek\n"
      f"FROM tests t JOIN \"{BREAKPOINTS}\" b ON b.drug = t.drug\nWHERE t.written <> 'NA' AND b.S_at_most IS NOT NULL",
      EACH, units={c: 'mg/L' for c in ('mic', 'S_at_most', 'R_above', 'above_S', 'above_R')}, why='The first query makes one row per test, its bound split from its number, beside its drug\u2019s breakpoints. '
      'above_S and above_R say how far the number lies above each breakpoint, so a rule can compare it with zero.')

note('The rules read each test by its bound alone. An exact reading is S at or below the S breakpoint, R above the R '
     'breakpoint, I between. <=x is S only where x is at or below the S breakpoint; >=x is R only where x is above the R '
     'breakpoint. Anything else could lie on either side, and is not interpretable (NI).')
s(add='apply_ruleset', **{'as': 'read'}); s(select='read')
s(click='#configure-step', label='Configure\u2026', opens='Apply ruleset')
s(choose='ruleset-choice', label='Ruleset', value='authored', shown='Write rules for this step', dialog='Apply ruleset')
s(click='#ruleset-config #config-apply', label='Apply', dialog='Apply ruleset')
s(click='#rule-editor #config-apply', label='Apply', dialog='Apply ruleset')
s(connect={'from': 'each', 'to': 'read', 'port': 'subjects'}); s(select='read')
s(click='#configure-step', label='Configure\u2026', opens='Apply ruleset')
note('A rule compares a measurement only where its unit is stated: give the two distances theirs.')
for column in ('above_S', 'above_R'):
    s(fill=f'[aria-label="Unit for {column}"]', label=f'Unit for {column}', value='mg/L', dialog='Apply ruleset')
RULES = [([('bound', 'equals', '='), ('above_S', 'notGreaterThan', '0')], 'S'),
         ([('bound', 'equals', '='), ('above_R', 'greaterThan', '0')], 'R'),
         ([('bound', 'equals', '='), ('above_S', 'greaterThan', '0'), ('above_R', 'notGreaterThan', '0')], 'I'),
         ([('bound', 'equals', '<='), ('above_S', 'notGreaterThan', '0')], 'S'),
         ([('bound', 'equals', '>='), ('above_R', 'greaterThan', '0')], 'R')]
for r, (conditions, then) in enumerate(RULES):
    s(click='#rule-editor-add', label='+ Add a rule', dialog='Apply ruleset')
    for c, (field, comparator, value) in enumerate(conditions):
        if c: s(click=f'[data-rule="{r}"][data-group="0"][data-part="add-condition"]', label='+ and', dialog='Apply ruleset')
        at = f'[data-rule="{r}"][data-group="0"][data-condition="{c}"]'
        s(choose=f'{at}[data-part="field"]', label='Field', option=field, dialog='Apply ruleset')
        s(choose=f'{at}[data-part="comparator"]', label='Comparator', value=comparator, dialog='Apply ruleset')
        s(fill=f'{at}[data-part="value"]', label='Value', value=value, dialog='Apply ruleset')
    s(fill=f'[data-rule="{r}"][data-then="0"][data-part="predicate"]', label='Conclusion name', value='eucast_v17', dialog='Apply ruleset')
    s(fill=f'[data-rule="{r}"][data-then="0"][data-part="conclusion"]', label='Conclusion value', value=then, dialog='Apply ruleset')
s(click='#rule-editor-add-otherwise', label='+ Add an otherwise', dialog='Apply ruleset')
s(choose='[data-otherwise="0"][data-otherwise-part="column"]', label='Column the otherwise gives a value to', value='eucast_v17', dialog='Apply ruleset')
s(fill='[data-otherwise="0"][data-otherwise-part="value"]', label='Value where no rule gave one', value='NI', dialog='Apply ruleset')
s(click='#rule-editor #config-apply', label='Apply', dialog='Apply ruleset')
label('ruleset', READ)
show('read-shown', 'read', READ)

COUNTS = ("COUNT(*) AS tested,\n  SUM(r.eucast_v17 = 'S') AS S, SUM(r.eucast_v17 = 'I') AS I, SUM(r.eucast_v17 = 'R') AS R, SUM(r.eucast_v17 = 'NI') AS NI,\n"
          "  ROUND(100.0 * SUM(r.eucast_v17 = 'R') / NULLIF(SUM(r.eucast_v17 IN ('S', 'I', 'R')), 0), 1) AS percent_R,\n"
          "  ROUND(100.0 * SUM(r.vitek = 'R') / COUNT(*), 1) AS percent_R_panel")
query('all', ['read'], f"-- Per drug: how many tests read S, I, R and NI, and the share resistant among those read.\n"
      f"-- NI is left out of the share. percent_R_panel is the share the panel itself called R.\n"
      f"SELECT r.drug, {COUNTS}\nFROM \"{READ}\" r\nGROUP BY r.drug\nORDER BY r.drug", ALL,
      'The antibiogram of every isolate, as a laboratory would first count it.')

COMPARE = 'Share resistant, EUCAST v17 against the panel'
query('compare', ['all'], f"-- The share resistant two ways, one row each, so a chart can set them side by side.\n"
      f"SELECT drug, 'EUCAST v17, by its bound' AS reading, percent_R FROM \"{ALL}\"\n"
      f"UNION ALL\nSELECT drug, 'The panel\u2019s own call' AS reading, percent_R_panel FROM \"{ALL}\"", COMPARE,
      'Where the two differ, the breakpoints changed after the panel\u2019s calls were made, or the panel\u2019s expert '
      'system overruled its own reading.', units={'percent_R': 'percent'})
s(add='chart_output', **{'as': 'compare-chart'}); s(connect={'from': 'compare', 'to': 'compare-chart', 'port': 'records'}); s(select='compare-chart')
s(click='#configure-step', label='Configure\u2026', opens='Chart')
s(choose='chart-key-column', label='Category column', value='drug', dialog='Chart')
s(choose='chart-panels-by', label='One panel per', value='reading', dialog='Chart')
s(fill='chart-title', label='Chart title', value='K. pneumoniae, two ICUs in Hanoi, 2017: share resistant by drug, 357 isolates', dialog='Chart')
s(fill='chart-source-note', label='Source / method note', value='Pham and others, Lancet Microbe 2023, appendix 2 (CC BY 4.0). '
  'EUCAST Clinical breakpoint tables v17.0, read by the MIC\u2019s bound alone; not interpretable left out.', dialog='Chart')
s(click='#config-apply', label='Apply', dialog='Chart')
label('chart', 'Share resistant by drug')
s(run=True)
query('ranked', ['isolates'],
      f"-- Each patient's isolates, the bed spaces left out, ranked: the earliest round first, then sputum, urine and pus\n"
      f"-- before stool, then the ESBL plate before the carbapenem plate. The rank looks at nothing the test found.\n"
      f"SELECT laneid, patientID,\n  CASE WHEN patientID LIKE 'BM%' THEN 'Bach Mai' ELSE 'National Hospital for Tropical Diseases' END AS hospital,\n"
      f"  CAST(SUBSTR(coTTection_times, 2) AS INTEGER) * 100\n"
      f"  + CASE \"{SAMPLE}\" WHEN 'SP' THEN 0 WHEN 'UR' THEN 1 WHEN 'PS' THEN 2 ELSE 3 END * 10\n"
      f"  + CASE cre_esbl_vre WHEN 'ESBL' THEN 0 ELSE 1 END AS rank\n"
      f"FROM \"{ISOLATES}\"\nWHERE \"{SAMPLE}\" <> 'ENV'", RANKED,
      'Counting every isolate counts a patient once for each swab. An antibiogram counts each patient\u2019s first isolate. '
      'Most patients have more than one on their first day, one from each plate, so the order is stated before any result is seen.')
note('Keep the isolate with the smallest rank in each patient.')
s(add='select_rows', **{'as': 'first'}); s(connect={'from': 'ranked', 'to': 'first', 'port': 'records'}); s(select='first')
s(click='#configure-step', label='Configure\u2026', opens='Select rows by value')
s(choose='select-key', label='Key column to choose by', value='patientID', dialog='Select rows by value')
s(choose='select-mode', label='Keep', value='first', dialog='Select rows by value')
note('A number column is offered once the first rows are asked for: choose rank now.')
s(choose='select-key', label='Key column to choose by', value='rank', dialog='Select rows by value')
s(fill='select-first-n', label='How many rows', value='1', dialog='Select rows by value')
s(choose='select-first-order', label='With the', value='smallest', dialog='Select rows by value')
s(choose='select-first-within', label='In each value of (optional)', value='patientID', dialog='Select rows by value')
s(click='#config-apply', label='Apply', dialog='Select rows by value')
label('select', FIRST)
query('byhosp', ['first', 'read'],
      f"-- The same counts for each patient's first isolate, by hospital and for both together.\n"
      f"WITH firsts AS (\n  SELECT f.hospital, r.* FROM \"{FIRST}\" f JOIN \"{READ}\" r ON r.laneid = f.laneid\n  UNION ALL\n"
      f"  SELECT 'Both hospitals', r.* FROM \"{FIRST}\" f JOIN \"{READ}\" r ON r.laneid = f.laneid\n)\n"
      f"SELECT r.hospital, r.drug, {COUNTS}\nFROM firsts r\nGROUP BY r.hospital, r.drug\nORDER BY r.hospital, r.drug", BYHOSP,
      'The antibiogram again, one isolate per patient, for each hospital.')

manual = {'schema': 'fieldwork/manual/1', 'example': 'example-2017-hanoi-klebsiella-antibiogram',
          'intro': 'Builds this example in Fieldwork from an empty canvas. The files are this repository\u2019s own, chosen from a copy you have downloaded.',
          'workflows': [{'name': QUESTION, 'steps': steps}]}
(repo / 'manual.json').write_text(json.dumps(manual, indent=1, ensure_ascii=False) + '\n')
print(len(steps), 'steps')
