"""Compile authored Mít and Mơ stories into the studio's performance scripts."""
from pathlib import Path
from library_sources import ROOT, check, write


def compile_stories():
    synopsis_path = ROOT/'scripts/synopses.tsv'
    descriptions = {int(k):v for k,v in (row.split('\t',1) for row in synopsis_path.read_text('utf8').splitlines()) if int(k)<52}
    numbers, titles = set(), set()
    for source in sorted((ROOT/'scripts').glob('season200-*.tsv')):
        compiled = []
        for row in source.read_text('utf8').splitlines():
            if not row.strip():
                continue
            n,title,place,prop,reveal,tag,description,dialogue = row.split('\t')
            n = int(n)
            check(52<=n<=200 and n not in numbers and title not in titles, f'Duplicate story {n}')
            numbers.add(n)
            titles.add(title)
            turns = dialogue.split('|')
            check(len(turns)==8 and turns[0][:2] in ('M:','V:'), f'Eight authored turns required: {n}')
            actor = turns[0][0]
            turns[0] = turns[0][2:]
            compiled.append(f'## {n:02} / {title} / {place} / {prop} / {reveal} / {tag}')
            cameras = ['wide','close','close','insert','action','close','punch','wide']
            moods = ['joy','doubt','smug','flat','shock','stern','grin','flat']
            if n==200:moods = ['joy','joy','smug','calm','plead','joy','grin','joy']
            gestures = ['prop','point','open','prop','two','point','open','prop']
            pauses = [.38,.40,.40,.52,.68,.42,1.02,1.18]
            for i,words in enumerate(turns):
                check(words.strip() and '~' not in words, f'Empty dialogue {n}:{i}')
                compiled.append(f'{actor} {moods[i]} {gestures[i]} {cameras[i]} {pauses[i]:.2f} {words.strip()}')
                actor = 'V' if actor=='M' else 'M'
            descriptions[n] = description
        write(source.with_suffix('.txt'), '\n'.join(compiled)+'\n')
    write(synopsis_path, ''.join(f'{n}\t{description}\n' for n,description in sorted(descriptions.items())))
    print('Authored new stories:', len(numbers), 'through', max(numbers, default=51), flush=True)
    return numbers


if __name__=='__main__':
    compile_stories()
