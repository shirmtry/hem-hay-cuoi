"""Compile individually authored episodes 201–400 with varied performance direction."""
from library_sources import ROOT, check, write

def compile_stories():
    path = ROOT / 'scripts/synopses.tsv'
    descriptions = {int(k): v for k, v in (s.split('\t', 1) for s in path.read_text('utf8').splitlines()) if int(k) <= 200}
    seen, titles = set(), set()
    for source in sorted((ROOT / 'scripts').glob('season400-*.tsv')):
        compiled = []
        for row in source.read_text('utf8').splitlines():
            if not row.strip():
                continue
            n, title, place, prop, reveal, tag, description, dialogue = row.split('\t')
            n = int(n)
            check(201 <= n <= 400 and n not in seen and title not in titles, f'Duplicate story {n}')
            turns = dialogue.split('|')
            check(len(turns) == 8 and turns[0][:2] in ('M:', 'V:'), f'Eight turns required: {n}')
            actor, turns[0] = turns[0][0], turns[0][2:]
            check(len(set(turns)) == 8, f'Repeated dialogue: {n}')
            seen.add(n)
            titles.add(title)
            compiled.append(f'## {n} / {title} / {place} / {prop} / {reveal} / {tag}')
            moods = ['joy', 'doubt', 'smug', 'flat', 'shock', 'stern', 'grin', 'flat']
            if n % 5 == 0:
                moods = ['doubt', 'joy', 'worry', 'calm', 'shock', 'smug', 'joy', 'grin']
            for i, words in enumerate(turns):
                check(words.strip() and '~' not in words, f'Invalid dialogue {n}:{i}')
                camera = ['wide', 'close', 'insert', 'close', 'action', 'close', 'punch', 'wide'][i]
                gesture = ['prop', 'point', 'open', 'prop', 'two', 'point', 'open', 'prop'][i]
                pause = [.34, .37, .42, .48, .65, .40, .96, 1.12][i]
                compiled.append(f'{actor} {moods[i]} {gesture} {camera} {pause:.2f} {words.strip()}')
                actor = 'V' if actor == 'M' else 'M'
            descriptions[n] = description
        target, text = source.with_suffix('.txt'), '\n'.join(compiled) + '\n'
        if not target.exists() or target.read_text('utf8') != text:
            write(target, text)
    text = ''.join(f'{n}\t{description}\n' for n, description in sorted(descriptions.items()))
    if path.read_text('utf8') != text:
        write(path, text)
    print('Compiled', len(seen), 'new stories; latest:', max(seen, default=200), flush=True)
    return seen

if __name__ == '__main__':
    compile_stories()
