"""Read the season's annotated scripts. Each line carries a face, gesture, shot and beat."""
import asyncio
from pathlib import Path
from dataclasses import dataclass
import re,unicodedata,sys,os
from story import *
from voices import synthesize, take_path

@dataclass
class Ep:
    n:int
    title:str
    place:str
    prop:str
    reveal:str
    tag:str
    lines:list
    cues:list
    @property
    def slug(self):
        flat=unicodedata.normalize('NFD',self.title.lower().replace('đ','d'))
        flat=''.join(c for c in flat if unicodedata.category(c)!='Mn')
        return f'tap-{self.n:02d}-'+re.sub('[^a-z0-9]+','-',flat).strip('-')
    @property
    def folder(self):
        return BUILD/f'ep{self.n:02d}'
    @property
    def video(self):
        return VIDEO/(self.slug+'.mp4')
    @property
    def poster(self):
        return WEB/'assets'/f'tap-{self.n:02d}.webp'


def season():
    series={}
    for file in sorted((ROOT/'scripts').glob('*.txt')):
        for chunk in file.read_text(encoding='utf-8-sig').strip().split('## '):
            if not chunk.strip():continue
            header,*rows=chunk.strip().splitlines()
            n,title,place,prop,reveal,tag=header.split(' / ')
            n=int(n)
            assert n not in series
            e=Ep(n,title,place,prop,reveal,tag,[],[])
            for i,row in enumerate(rows):
                if not row.strip():continue
                who,face,gesture,camera,delay,words=row.split(' ',5)
                actor={'M':'mit','V':'mo'}[who]
                speed={'joy':7,'worry':5,'shock':6,'stern':7,'panic':11,'flat':-4,'smug':0,'plead':4,'sad':-3,'grin':5,'crazy':9,'doubt':0}.get(face,3)
                pitch={'mit':13,'mo':-4}[actor]+{'joy':3,'panic':9,'shock':7,'stern':3,'flat':-3,'crazy':11,'plead':6}.get(face,0)
                literal,_,spoken=words.partition('~')
                line=Line(f'e{n:02d}-{i:02d}',actor,literal,float(delay),speed,pitch,spoken)
                e.lines.append(line)
                e.cues.append((face,gesture,camera))
            assert len(e.lines)>=7,e.title
            series[n]=e
    return series


async def voices(lo,hi):
    VOICES.mkdir(exist_ok=True,parents=True)
    sem=asyncio.Semaphore(3)
    episodes=season()
    for attempt in range(4):
        todo=[ep for n,ep in sorted(episodes.items()) if lo<=n<=hi and not all(take_path(line).is_file() for line in ep.lines)]
        if not todo:break
        for ep in todo:
            pending=[line for line in ep.lines if not take_path(line).is_file()]
            await asyncio.gather(*(synthesize(line,sem) for line in pending),return_exceptions=True)
            print(ep.n,ep.title,'missing',sum(not take_path(line).is_file() for line in ep.lines),flush=True)
    bad=[line.key for n,ep in episodes.items() if lo<=n<=hi for line in ep.lines if not take_path(line).is_file()]
    print('Missing takes:',bad,flush=True)
    if bad:sys.exit(1)


if __name__=='__main__':
    asyncio.run(voices(int(sys.argv[1]),int(sys.argv[2])))
