"""Apply the explicitly approved October 27 stock reconciliation, with a durable journal."""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
BASE = 'http://192.168.4.22:7912/api/v1'

def save(name, data):
    path = ROOT / name
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')
    temporary.replace(path)

def api(path, method='GET', body=None):
    raw = None if body is None else json.dumps(body).encode()
    request = Request(BASE + path, data=raw, method=method,
                      headers={'Content-Type': 'application/json'})
    with urlopen(request, timeout=30) as response:
        data = response.read()
        return json.loads(data) if data else None

def snapshot(name):
    data = {'captured_at': datetime.now(timezone.utc).isoformat(), 'base_url': BASE}
    for key, path in [('info','/info'), ('vendors','/vendor'), ('filaments','/filament'),
                      ('spools','/spool?allow_archived=true'), ('filament_fields','/field/filament'),
                      ('spool_fields','/field/spool')]:
        data[key] = api(path)
    save(name, data)
    return data

def main():
    command = sys.argv[1]
    if command == 'snapshot':
        if (ROOT / 'before.json').exists():
            raise RuntimeError('Refusing to replace the original snapshot')
        data = snapshot('before.json')
        save('api-schema.json', api('/openapi.json'))
        print(json.dumps({'spools':len(data['spools']), 'active':sum(not s['archived'] for s in data['spools']),
                          'filaments':len(data['filaments']), 'fields':data['filament_fields']}))
    elif command == 'apply':
        plan = json.loads((ROOT / 'changes.json').read_text())
        journal_path = ROOT / 'journal.json'
        journal = json.loads(journal_path.read_text()) if journal_path.exists() else {}
        if set(journal) <= {'server-backup'}:
            before = json.loads((ROOT / 'before.json').read_text())
            for key, path in [('spools','/spool?allow_archived=true'), ('filaments','/filament')]:
                if {x['id'] for x in api(path)} != {x['id'] for x in before[key]}:
                    raise RuntimeError('Inventory membership changed; reconcile before adding stock')
            if api('/field/filament') != before['filament_fields']:
                raise RuntimeError('Filament field definitions changed; inspect before applying')
        for action in plan['actions']:
            key = action['key']
            if key in journal:
                if journal[key]['status'] != 'complete':
                    raise RuntimeError('Uncertain prior outcome; inspect before retrying: ' + key)
                continue
            payload = dict(action.get('payload', {}))
            if 'filament_ref' in action:
                payload['filament_id'] = journal[action['filament_ref']]['result']['id']
            if 'guard' in action:
                current = api(action['path'])
                for field, expected in action['guard'].items():
                    if current.get(field) != expected:
                        raise RuntimeError(f'Concurrent change in {key}: {field}')
            journal[key] = {'status':'pending', 'method':action['method'], 'path':action['path'],
                            'payload':payload, 'started_at':datetime.now(timezone.utc).isoformat()}
            save('journal.json', journal)
            result = api(action['path'], action['method'], payload or None)
            journal[key].update(status='complete', result=result,
                                completed_at=datetime.now(timezone.utc).isoformat())
            save('journal.json', journal)
            print(json.dumps({'action':key, 'id':result.get('id') if isinstance(result,dict) else None}), flush=True)
        snapshot('after.json')
    elif command == 'refresh':
        snapshot('after.json')
    else:
        raise ValueError(command)

if __name__ == '__main__':
    main()
