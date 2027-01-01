"""Snapshot the corrected Windows controller without editing its files or changing any worker."""
import argparse
import collections
import msvcrt
import time
from pathlib import Path

import psutil

from library_sources import DOM, DELIVERY, RECOVERY, WORK, digest, now, read, write


def available(path):
    # Use the same non-blocking byte lock as runtime.lock_available, never create or truncate a lock.
    if not path.exists():
        return 'absent'
    with path.open('r+b') as handle:
        try:
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            return 'held'
        handle.seek(0)
        msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
    return 'free'


def snapshot():
    state = RECOVERY / 'state'
    status = {name: read(state / f'{name}.json') for name in ('controller','heartbeat','speech')}
    locations = [state / 'locks' / f'{kind}.lock' for kind in ('controller','worker','batch')]
    locations += [RECOVERY.parent / 'speech.lock', DOM / 'DOM_1000/production.lock', DOM / 'production_1000/producer.lock']
    procs = []
    for proc in psutil.process_iter(['pid','name','create_time']):
        if not (proc.info['name'] or '').lower().startswith('python'):
            continue
        try:
            args = proc.cmdline()
            cwd = proc.cwd()
        except psutil.Error:
            continue
        for a in args:
            if not a.endswith('.py'):
                continue
            file = (Path(cwd) / a).resolve()
            if file.is_relative_to(DOM):
                procs.append(dict(pid=proc.pid, script=str(file), started_epoch=proc.info['create_time']))
                break
    for _ in range(10):
        checkpoint = read(RECOVERY / 'CHECKPOINT.json')
        queue = read(state / 'queue.json')
        manifest = read(DELIVERY / 'DOM_1000_MANIFEST.json')
        queue_hash = digest(state / 'queue.json')
        completed = {k:v['sha256'] for k,v in queue.items() if v['status']=='COMPLETE'}
        consistent = (len(queue)==1000 and manifest['count']==len(manifest['films'])==len(completed)
                      and {v['episode_id']:v['sha256'] for v in manifest['films']}==completed
                      and len(set(completed.values()))==len(completed) and set(checkpoint['completed'])==set(completed)
                      and checkpoint['queue_sha256']==queue_hash)
        if consistent:
            break
        time.sleep(1)
    next_assets = {p.stem for p in (RECOVERY / 'next_assets').glob('EP*.json')} - set(completed)
    approved = {p.stem for p in (RECOVERY / 'authored').glob('EP*.json')} - set(completed)
    return dict(checked=now(), checkpoint=checkpoint['checked_at'], manifest_count=manifest['count'],
                aligned=consistent, queue_sha256=queue_hash, queue_counts=dict(collections.Counter(r['status'] for r in queue.values())),
                retry=read(state / 'retry.json'), media_final=completed,
                worker_state=status, live=procs, locks={p.name:available(p) for p in locations},
                awaiting_registration=sorted(k for k in next_assets if queue[k]['asset_status']!='PASS'),
                authored_unfinished=len(approved), stop_batch=(RECOVERY.parent / 'STOP_BATCH').exists(),
                automatic_upload=checkpoint['automatic_upload'], legacy_stop={k:(DOM / 'DOM_1000' / k).exists()
                    for k in ('STOP_PUBLISHING','STOP_SUPERVISOR','STOP_AFTER_CURRENT')},
                cpu_pct=psutil.cpu_percent(interval=1), memory_mb=psutil.virtual_memory().available//2**20,
                drive_free_gib=psutil.disk_usage(str(DOM)).free//2**30)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('label')
    args = parser.parse_args()
    record = snapshot()
    path = WORK / 'health' / (args.label+'.json')
    write(path,record)
    print(path)
    record.pop('media_final')
    print(record)
