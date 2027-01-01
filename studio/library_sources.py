"""Freeze production data. Only --recover reads missing catalog bytes from the project's own library."""
import argparse
import csv
import hashlib
import io
import json
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / 'docs'
DOM = Path(os.environ.get('HHC_DOM_ROOT', 'D:/SHORT/AI_SHORT_FILM')).resolve()
DELIVERY = DOM / 'VIDEO_DA_SUA'
RECOVERY = DOM / 'CONTENT_REPAIR/batch1000/recovery'
AUDIT = RECOVERY / 'mission314/audits/a0344'
WORK = ROOT / 'build' / 'library'
SNAP = WORK / 'sources'
PUBLIC = 'https://huggingface.co/datasets/SHIRMTRY/hem-hay-cuoi/resolve/main/videos/'
BASELINE = '3fbe483'


def now():
    return datetime.now().astimezone().isoformat(timespec='seconds')


def check(condition, message):
    if not condition:
        raise ValueError(str(message))


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def table(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f'.{path.name}.{uuid4().hex}.tmp')
    if isinstance(data, bytes):
        tmp.write_bytes(data)
    else:
        tmp.write_text(data if isinstance(data, str) else json.dumps(data, ensure_ascii=False, indent=2) + '\n',
                       encoding='utf8', newline='\n')
    os.replace(tmp, path)


def save_csv(path, rows):
    output = io.StringIO(newline='')
    writer = csv.DictWriter(output, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
    writer.writeheader()
    writer.writerows(rows)
    write(path, output.getvalue().encode('utf-8-sig'))


def freeze():
    # Bind this local collection to a coherent point in the moving production queue.
    stamp = SNAP / 'index.json'
    if stamp.exists():
        for rec in read(stamp)['sources']:
            check(digest(SNAP / rec['copy']) == rec['sha256'], rec['copy'])
        return
    committed = subprocess.check_output(['git', 'show', BASELINE+':docs/episodes.json'], cwd=ROOT)
    old = read(WEB / 'episodes.json')
    check(json.loads(committed) == old, 'Start from the original website catalog')
    check([x['n'] for x in old] == list(range(1, 52)), 'Original numbering')
    files = {
        'hhc.json': WEB / 'episodes.json', 'offline-original.html': ROOT / 'XEM-PHIM.html',
        'offline-original.m3u8': ROOT / 'video/HEM-HAY-CUOI.m3u8',
        'index-original.html': WEB / 'index.html', 'player-original.js': WEB / 'player.js',
        'style-original.css': WEB / 'style.css',
        'dom.json': DELIVERY / 'DOM_1000_MANIFEST.json', 'dom.sha256': DELIVERY / 'DOM_1000_SHA256SUMS',
        'catalog.csv': RECOVERY / 'CATALOG.csv', 'queue.json': RECOVERY / 'state/queue.json',
        'checkpoint.json': RECOVERY / 'CHECKPOINT.json', 'independent.csv': AUDIT / 'episodes.csv',
        'audit.json': AUDIT / 'report.json', 'preflight-controller.json': RECOVERY / 'state/controller.json',
        'preflight-speech.json': RECOVERY / 'state/speech.json', 'preflight-heartbeat.json': RECOVERY / 'state/heartbeat.json',
        'preflight-retry.json': RECOVERY / 'state/retry.json', 'live.json': RECOVERY / 'mission143/LIVE_CHECKPOINT.json',
        'legacy-hold.json': DOM / 'DOM_1000/EDITORIAL_HOLD.json', 'legacy-status.json': DOM / 'DOM_1000/MISSION_STATUS.json',
    }
    sources = []
    for name, src in files.items():
        data = src.read_bytes()
        write(SNAP / name, data)
        sources.append(dict(source=str(src), copy=name, sha256=hashlib.sha256(data).hexdigest()))
    report = read(SNAP / 'audit.json')
    check(not report['errors'] and not report['exceptions'], 'Unresolved audit errors')
    for name, key in [('dom.json', 'source_manifest_sha256'), ('independent.csv', 'table_sha256'),
                      ('queue.json', 'queue_sha256')]:
        check(digest(SNAP / name) == report[key], 'Snapshot changed '+name)
    check(read(SNAP / 'checkpoint.json')['queue_sha256'] == report['queue_sha256'], 'Queue changed')
    physical = []
    for folder in (ROOT / 'video', DELIVERY):
        for path in sorted(folder.glob('*.mp4')):
            stat = path.stat()
            physical.append(dict(path=str(path), bytes=stat.st_size, mtime_ns=stat.st_mtime_ns))
    save_csv(SNAP / 'physical.csv', physical)
    write(stamp, dict(checked=now(), commit=subprocess.check_output(['git','rev-parse',BASELINE], cwd=ROOT,
          text=True).strip(), sources=sources, physical=len(physical), physical_sha256=digest(SNAP / 'physical.csv')))
    print(now(), 'Frozen', len(physical), 'files,', report['unique_verified'], 'corrected in prior audit', flush=True)


def restore(ep):
    name = ep['video'].rsplit('/', 1)[1]
    check(ep['video'] == PUBLIC + name and Path(name).name == name and name.endswith('.mp4'), name)
    local = ROOT / 'video' / name
    actual = digest(local) if local.is_file() else None
    row = dict(n=ep['n'], title=ep['title'], original_url=ep['video'], manifest_sha256=ep['sha256'],
               manifest_bytes=ep['bytes'], working_path=str(local), working_sha256=actual,
               working_bytes=local.stat().st_size if actual else 0, checked=now())
    if actual == ep['sha256'] and local.stat().st_size == ep['bytes']:
        return dict(row, selected=str(local), status='MATCH_LOCAL')
    target = WORK / 'originals' / name
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        if not target.exists():
            tmp = target.with_name(name+'.partial')
            # Anonymous GET of existing project media only. No credentials or publishing APIs.
            subprocess.run(['curl.exe','-q','--proto','=https','--proto-redir','=https','-fsSL','--connect-timeout','15',
                            '--max-time','300','--retry','3','--max-filesize',str(ep['bytes']),'-o',str(tmp),ep['video']],
                           check=True, timeout=1300, stderr=subprocess.PIPE)
            check(tmp.stat().st_size == ep['bytes'] and digest(tmp) == ep['sha256'], 'Recovery digest mismatch')
            tmp.rename(target)
        check(target.stat().st_size == ep['bytes'] and digest(target) == ep['sha256'], 'Unexpected existing file')
        return dict(row, selected=str(target), status='RECOVERED_EXACT')
    except Exception as exc:
        return dict(row, selected='', status='FAILED', reason=str(exc))


def recover():
    freeze()
    rows = []
    with ThreadPoolExecutor(max_workers=2) as pool:
        for row in pool.map(restore, read(SNAP / 'hhc.json')):
            print(now(), row['n'], row['status'], row.get('reason', ''), flush=True)
            rows.append(row)
            write(WORK / 'recovery.json', rows)
    save_csv(WORK / 'web-originals.csv', rows)
    check(all(r['selected'] for r in rows), 'Recovery incomplete')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--recover', action='store_true', help='Read original project MP4s with missing/mismatched local bytes')
    if parser.parse_args().recover:
        recover()
    else:
        freeze()
