"""Resume the 200 new films, preserving numbering and verifying each complete render."""
import argparse
import asyncio
from concurrent.futures import ProcessPoolExecutor
from library_sources import ROOT, check, now, read, write
import produce200 as pipeline

OUT = ROOT / 'evidence/season400'
BASE = ROOT / 'build/season400'
PROFILE = 'mitmo400-gpu-v1'

def finish(n):
    # The authoring queue can add scripts after a worker has drawn an earlier prop.
    from season_objects import labels
    labels.cache_clear()
    pipeline.OUT, pipeline.BASE, pipeline.PROFILE = OUT, BASE, PROFILE
    return pipeline.finish(n)

async def run(workers):
    from series import season
    from voices import take_path
    episodes = season()
    numbers = list(range(201, 401))
    errors, receipts = {}, {}
    semaphore = asyncio.Semaphore(workers + 1)
    loop = asyncio.get_running_loop()
    with ProcessPoolExecutor(max_workers=workers) as pool:
        async def produce(n):
            async with semaphore:
                for attempt in range(3):
                    try:
                        e = episodes[n]
                        e.folder.mkdir(parents=True, exist_ok=True)
                        check(all(take_path(ln).is_file() for ln in e.lines), f'Voice takes missing: {n}')
                        receipts[n] = await loop.run_in_executor(pool, finish, n)
                        errors.pop(n, None)
                        write(BASE/'progress.json', dict(at=now(), complete=len(receipts), requested=len(numbers),
                            latest=n, errors=errors, episodes=sorted(receipts)))
                        print(now(), 'VERIFIED', n, e.title, '|', len(receipts), '/', len(numbers), flush=True)
                        return
                    except Exception as exc:
                        errors[n] = repr(exc)
                        print(now(), 'RETRY', n, attempt, repr(exc), flush=True)
                        if attempt < 2:
                            await asyncio.sleep(3)
                write(BASE/'errors.json', errors)
        tasks = {}
        while len(receipts) < 200:
            try:
                episodes = season()
            except PermissionError:
                await asyncio.sleep(2)
                continue
            for n in numbers:
                if n not in tasks and n in episodes and all(take_path(ln).is_file() for ln in episodes[n].lines):
                    tasks[n] = asyncio.create_task(produce(n))
            if errors and all(task.done() for task in tasks.values()):
                check(False, errors)
            await asyncio.sleep(2)
        await asyncio.gather(*tasks.values())
    check(not errors and len(receipts)==len(numbers), errors)
    write(OUT/'production.json', dict(status='PASS', completed=now(), new=len(receipts),
        first=min(numbers), last=max(numbers), width=1920, height=1080, fps=24, failures=errors,
        dialogue_takes=sum(r['cues'] for r in receipts.values()),
        seconds=round(sum(r['seconds'] for r in receipts.values()), 3)))

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workers', type=int, choices=range(1, 7), default=4)
    asyncio.run(run(p.parse_args().workers))
