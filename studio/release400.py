"""Publish the active 21–400 collection and remove the explicitly retired 1–20 films."""
import argparse
from collections import Counter
import hashlib
import json
import re
from pathlib import Path
from library_sources import ROOT, WEB, check, digest, now, read, save_csv, write
from produce400 import OUT, BASE
from produce200 import source_signature

REPO = 'SHIRMTRY/hem-hay-cuoi'
HOST = f'https://huggingface.co/datasets/{REPO}/resolve/main/'
NUMBERS = list(range(21, 401))

def snapshot():
    path = BASE/'before/episodes.json'
    if not path.exists():
        original = read(WEB/'episodes.json')
        check([e['n'] for e in original]==list(range(1,201)), 'Expected the complete existing 200-film library')
        write(path, original)
        write(BASE/'before/viewer.html', (ROOT/'XEM-PHIM.html').read_bytes())
    return read(path)

def normal(text):
    return ' '.join(re.findall(r'\w+', text.casefold()))

def audit_scripts():
    from series import season
    from difflib import SequenceMatcher
    episodes = season()
    original = snapshot()
    new = [episodes[n] for n in range(201,401)]
    check(len({normal(e.title) for e in new}|{normal(e['title']) for e in original})==400, 'Duplicate episode title')
    check(all(len(e.lines)==8 and {l.actor for l in e.lines}=={'mit','mo'} and len(e.cues)==8 for e in new), 'Incomplete performance script')
    scripts = {n:normal(' '.join(l.words for l in e.lines)) for n,e in episodes.items()}
    check(len(set(scripts.values()))==len(scripts), 'Duplicate dialogue script')
    check(all(len(scripts[e.n].split())>=40 for e in new), 'Story too short')
    trigrams = {n:set(zip(words, words[1:], words[2:])) for n,text in scripts.items() for words in [text.split()]}
    pairs = []
    for n in range(201,401):
        for m in scripts:
            if m>=n:
                continue
            a,b = trigrams[n],trigrams[m]
            score = len(a&b)/max(1,len(a|b))
            if score>0:
                pairs.append(dict(a=m,b=n,trigram_jaccard=round(score,5)))
    pairs.sort(key=lambda p:p['trigram_jaccard'],reverse=True)
    check(not pairs or pairs[0]['trigram_jaccard']<.32, 'Substantially overlapping scripts need review')
    report = dict(status='PASS',checked_at=now(),new_scripts=200,dialogue_turns=1600,
        unique_titles=400,duplicate_dialogue_scripts=0,
        method='Normalized full-dialogue equality and all-pairs word trigram comparison; editorial premise review',
        editorial_replacements=[248,295,297,399,400],maximum_trigram_jaccard=pairs[0]['trigram_jaccard'] if pairs else 0,closest_pairs=pairs[:20],
        sources={p.relative_to(ROOT).as_posix():digest(p) for p in sorted((ROOT/'scripts').glob('season400-*.tsv'))},
        episodes=[dict(n=e.n,title=e.title,source_signature=source_signature(e)) for e in new])
    write(OUT/'content-audit.json', report)
    print('Content audit:',len(new),'new stories, 1600 turns, no identical scripts',flush=True)
    return report

def retired_paths(original):
    paths = []
    for ep in original:
        if ep['n']>20:
            continue
        for key in ('video','poster','vtt'):
            paths.append((WEB/ep[key]).resolve())
        paths.append((WEB/'assets'/f'tap-{ep["n"]:02}.webp').resolve())
        paths.append((ROOT/'video'/Path(ep['video']).name).resolve())
    return sorted(set(paths))

def finalize():
    from offline import viewer
    from series import season
    original = snapshot()
    audit_scripts()
    episodes = season()
    rows = [read(OUT/'episodes'/f'HHC{n}.json') for n in range(201,401)]
    for row in rows:
        check(row['source_signature']==source_signature(episodes[row['n']]), 'Changed script after render')
        check(row['technical_qa']==row['additional_qa']=='PASS', 'Unverified render')
    production=read(OUT/'production.json')
    production.update(seconds=round(sum(r['seconds'] for r in rows),3),dialogue_takes=sum(r['cues'] for r in rows),
        current_receipts_validated=True)
    write(OUT/'production.json',production)
    entries = [dict(ep) for ep in original if ep['n']>=21]
    for r in rows:
        entries.append(dict(n=r['n'],id=r['key'],series=r['series'],title=r['title'],description=r['description'],
            seconds=r['seconds'],width=r['width'],height=r['height'],
            poster=Path(r['poster']).relative_to(WEB).as_posix(),vtt=Path(r['subtitle']).relative_to(WEB).as_posix(),
            video='media/videos/'+Path(r['path']).name,bytes=r['bytes'],sha256=r['sha256'],
            posterSha256=r['poster_sha256'],vttSha256=r['subtitle_sha256']))
    for ep in entries:
        if ep['poster'].startswith('media/'):
            source=WEB/ep['poster']
            target=WEB/'assets'/source.name
            check(digest(source)==ep['posterSha256'],'Retained cover changed')
            write(target,source.read_bytes())
            ep['poster']=target.relative_to(WEB).as_posix()
        ep['localVideo'] = ep.get('localVideo',ep['video'])
        ep['video'] = HOST+'videos/'+Path(ep['localVideo']).name
        for key,checksum in [('localVideo','sha256'),('poster','posterSha256'),('vtt','vttSha256')]:
            path = (WEB/ep[key]).resolve()
            check(path.is_relative_to(WEB.resolve()) and path.is_file(), 'Missing local '+key)
            check(digest(path)==ep[checksum], f'Modified {key}: {ep["n"]}')
    check([e['n'] for e in entries]==NUMBERS and len({e['sha256'] for e in entries})==380, 'Wrong active collection')
    for key in ('id','title','video'):
        check(len({ep[key] for ep in entries})==380, 'Duplicate '+key)
    write(WEB/'episodes.json', entries)
    playlist=['#EXTM3U','#PLAYLIST:Hẻm Hay Cười — 380 tập, số 21–400']
    for ep in entries:
        playlist.extend([f'#EXTINF:{ep["seconds"]:.3f},Tập {ep["n"]} — {ep["title"]}',ep['video']])
    write(WEB/'HEM-HAY-CUOI.m3u8','\n'.join(playlist)+'\n')
    viewer(entries)
    # The generic preview must show an episode that remains in the active library.
    write(WEB/'assets/poster.webp', (WEB/entries[0]['poster']).read_bytes())
    legacy = ROOT/'XEM-KHO-395-TAP.html'
    if legacy.exists():
        if not (BASE/'before/legacy-viewer.html').exists():
            write(BASE/'before/legacy-viewer.html', legacy.read_bytes())
        write(legacy, '<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=XEM-PHIM.html"><a href="XEM-PHIM.html">Mở 380 tập Hẻm Hay Cười</a>\n')
    retirement = OUT/'retired-episodes.json'
    removed = read(retirement)['removed_files'] if retirement.exists() else []
    for path in retired_paths(original):
        check(path.is_relative_to(ROOT.resolve()) and path.drive.upper()=='D:', 'Retirement outside the D: workspace')
        if path.is_file():
            removed.append(dict(path=path.relative_to(ROOT).as_posix(),sha256=digest(path),bytes=path.stat().st_size))
            path.unlink()
    # Remove the retired performance chunks as well; keep episode 21 in its existing file.
    for source in (ROOT/'scripts').glob('*.txt'):
        chunks = [c for c in source.read_text('utf-8-sig').split('## ') if c.strip()]
        remaining = [c for c in chunks if int(c.split(' / ',1)[0].strip())>20]
        if len(remaining)!=len(chunks):
            write(BASE/'before/scripts'/source.name, source.read_bytes())
            if remaining:
                write(source, ''.join('## '+c for c in remaining))
            else:
                source.unlink()
    synopsis = ROOT/'scripts/synopses.tsv'
    text = ''.join(s+'\n' for s in synopsis.read_text('utf8').splitlines() if int(s.split('\t',1)[0])>20)
    write(synopsis,text)
    save_csv(OUT/'catalog.csv',entries)
    removed = list({row['path']:row for row in removed}.values())
    write(retirement, dict(retired=list(range(1,21)),removed_files=removed,at=now()))
    write(OUT/'catalog-state.json', dict(status='COMPLETE',target=380,first=21,last=400,retired=20,
        retained=180,new=200,verified_unique=380,catalog_sha256=digest(WEB/'episodes.json'),updated=now()))
    print('ACTIVE: 380 films, 21–400; removed films 1–20',flush=True)
    return entries

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--finalize', action='store_true')
    args=parser.parse_args()
    finalize() if args.finalize else audit_scripts()
