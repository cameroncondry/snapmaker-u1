"""Read-back verification for the approved inventory batch; does not mutate Spoolman."""
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
before = json.loads((ROOT / 'before.json').read_text())
after = json.loads((ROOT / 'after.json').read_text())
journal = json.loads((ROOT / 'journal.json').read_text())
plan = json.loads((ROOT / 'changes.json').read_text())
failures = []

def check(condition, message):
    if not condition:
        failures.append(message)

expected = defaultdict(dict)
for entry in journal.values():
    check(entry['status'] == 'complete', 'Incomplete operation: ' + entry['path'])
    parts = entry['path'].strip('/').split('/')
    if parts[0] not in ('filament', 'spool'):
        continue
    entity = parts[0]
    identifier = entry['result']['id'] if entry['method'] == 'POST' else int(parts[1])
    target = expected[(entity, identifier)]
    for key, value in entry['payload'].items():
        if key == 'extra':
            target.setdefault(key, {}).update(value)
        else:
            target[key] = value

current = {'filament': {x['id']:x for x in after['filaments']},
           'spool': {x['id']:x for x in after['spools']}}
for (entity, identifier), values in expected.items():
    actual = current[entity][identifier]
    for key, value in values.items():
        observed = actual.get(key)
        if key == 'filament_id':
            observed = actual['filament']['id']
        elif key == 'vendor_id':
            observed = actual['vendor']['id']
        if key == 'extra':
            check(all(observed.get(k) == v for k,v in value.items()), f'{entity} {identifier}: extra mismatch')
        else:
            check(observed == value, f'{entity} {identifier}: {key} mismatch')

live_fields = {'first_used','last_used','used_weight','used_length','remaining_weight','remaining_length'}
for old in before['spools']:
    new = current['spool'][old['id']]
    allowed = set(expected.get(('spool',old['id']),{})) | live_fields | {'filament'}
    for key in set(old) | set(new):
        if key not in allowed:
            check(old.get(key) == new.get(key), f'Unintended spool change {old["id"]}: {key}')
    check(new['used_weight'] >= old['used_weight'], f'Consumption decreased for spool {old["id"]}')
    check(new['filament']['id'] == old['filament']['id'], f'Filament reassigned for spool {old["id"]}')
    check(new.get('first_used') == old.get('first_used'), f'First-use history changed for spool {old["id"]}')
for old in before['filaments']:
    new = current['filament'][old['id']]
    allowed = set(expected.get(('filament',old['id']),{}))
    for key in set(old) | set(new):
        if key not in allowed:
            check(old.get(key) == new.get(key), f'Unintended filament change {old["id"]}: {key}')
    for key,value in old.get('extra',{}).items():
        check(new.get('extra',{}).get(key) == value, f'Existing filament extra changed: {old["id"]}/{key}')
check(before['vendors'] == after['vendors'], 'Manufacturers changed')
check(before['spool_fields'] == after['spool_fields'], 'Spool/RFID field definitions changed')

old_ids = {s['id'] for s in before['spools']}
added = [s for s in after['spools'] if s['id'] not in old_ids]
check(len(added) == 15, 'Expected 15 new spools')
check(sum(s['initial_weight'] for s in added) == 14500, 'Expected 14500 g added')
check(all(s['location'] == 'Storage' and not s['archived'] for s in added), 'Added stock location/status mismatch')
check(all(s.get('price') is None for s in added), 'Unverified spool price populated')
active = [s for s in after['spools'] if not s['archived']]
check(len(active) == 34, 'Expected 34 active spools')
check(sum(s['archived'] for s in after['spools']) == 16, 'Archived inventory count changed')
pa_count = sum('u1_pa_reference_04' in f['extra'] for f in after['filaments'])
check(pa_count == 20, 'Expected 20 unambiguous PA references')
report = {
    'verified_at':after['captured_at'], 'status':'passed' if not failures else 'failed',
    'failures':failures, 'active_spools':len(active), 'archived_spools':16,
    'added_spools':len(added), 'added_net_g':sum(s['initial_weight'] for s in added),
    'active_remaining_g':sum(s['remaining_weight'] for s in active),
    'pa_reference_count':pa_count, 'server_backup':journal['server-backup']['result'],
    'preserved':['Existing spool IDs, filament associations, initial weights and first-use history',
                 'Archived flags and RFID/extra fields', 'Individual tare overrides except the four approved boxed refills',
                 'Live usage counters (never written; monotonic consumption verified)', 'Manufacturer records and printer settings'],
    'new_spools':[{'id':s['id'],'filament_id':s['filament']['id'],'manufacturer':s['filament']['vendor']['name'],
                   'material':s['filament']['material'],'color':s['filament']['name'],'net_g':s['initial_weight'],
                   'tare_g':s.get('spool_weight'),'url':f'http://192.168.4.22:7912/?sel=spool%3A{s["id"]}'} for s in added],
    'pending':plan['pending']
}
(ROOT / 'verification.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({k:report[k] for k in ['status','failures','active_spools','added_spools','added_net_g','pa_reference_count']}))
raise SystemExit(bool(failures))
