"""Cache each synthetic line separately so an edit only regenerates that take."""
import asyncio
import hashlib
import os
from pathlib import Path
import subprocess
import edge_tts
from story import CAST, LINES, VOICES


def take_path(line):
    signature = (CAST[line.actor][1], line.spoken or line.words, line.speed, line.pitch)
    stamp = hashlib.sha256(repr(signature).encode()).hexdigest()[:10]
    return VOICES / f'{line.key}-{stamp}.mp3'


async def synthesize(line, sem):
    dest = take_path(line)
    if dest.exists() and dest.stat().st_size > 1800:
        return
    async with sem:
        tmp = dest.with_suffix('.partial')
        for n in range(5):
            try:
                tts = edge_tts.Communicate(line.spoken or line.words.replace('|', ' '), CAST[line.actor][1],
                    rate=f'{line.speed:+d}%', pitch=f'{line.pitch:+d}Hz', receive_timeout=25)
                await tts.save(str(tmp))
                subprocess.run(['ffmpeg', '-v', 'error', '-i', str(tmp), '-f', 'null', '-'], check=True)
                os.replace(tmp, dest)
                print(dest.name, dest.stat().st_size, flush=True)
                return
            except Exception as err:
                print(f'{line.key}: {type(err).__name__}', flush=True)
                if n == 4:
                    raise
                await asyncio.sleep(2 ** n)


async def record():
    VOICES.mkdir(parents=True, exist_ok=True)
    sem = asyncio.Semaphore(3)
    await asyncio.gather(*(synthesize(line, sem) for line in LINES))


if __name__ == '__main__':
    asyncio.run(record())
