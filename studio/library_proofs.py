"""Check original Hẻm Hay Cười identity and corrected Đốm delivery chains against frozen records."""
import hashlib
import json
import re
import subprocess
import unicodedata
from functools import lru_cache
from pathlib import Path

from library_decode import ORIGINAL_DOM
from library_sources import (BASELINE, DOM, DELIVERY, ROOT, SNAP, WEB, WORK, check, digest, freeze,
                             now, read, table, write)

DOM_TITLE = 'Những việc nhỏ dưới biển'
HHC_TITLE = 'Hẻm Hay Cười'
TC = set('duration av_start count fps hd aspect h264 yuv aac stereo rate loudness true_peak full_av_decode black_freeze no_black_frames'.split())


def text_hash(text):
    return hashlib.sha256(text.encode('utf8')).hexdigest()


def normal(text):
    return ' '.join(re.findall(r'\w+', unicodedata.normalize('NFC',text).casefold()))


def unique(rows, key):
    data = {row[key]:row for row in rows}
    check(len(data)==len(rows), 'Duplicate '+key)
    return data


def timecode(s):
    hour,minute,second = s.replace(',', '.').split(':')
    check(0 <= int(minute) < 60 and 0 <= float(second) < 60,'Caption time')
    return 3600*int(hour)+60*int(minute)+float(second)


def captions(path, duration):
    body = path.read_text('utf-8-sig').strip()
    blocks = re.split(r'\n\s*\n',body)
    if path.suffix == '.vtt':
        check(blocks.pop(0)=='WEBVTT','WebVTT header')
    result = []
    for index,block in enumerate(blocks,1):
        lines = block.splitlines()
        # Converted WebVTT keeps each original numeric cue identifier.
        if path.suffix == '.srt' or (lines and lines[0].isdigit()):
            check(lines.pop(0)==str(index),'Subtitle sequence')
        start, end = map(timecode,lines.pop(0).split(' --> '))
        check((result[-1][1] if result else 0) <= start < end <= duration+.002, 'Subtitle timing')
        text = ' '.join(lines).strip()
        check(bool(text),'Empty subtitle')
        result.append((start,end,text))
    check(result,'No captions')
    return result


@lru_cache(maxsize=1)
def hhc_assets():
    from series import season
    from story import LINES, SLUG
    episodes = season()
    synopsis = {int(k):v for k,v in (s.split('\t',1) for s in (ROOT/'scripts/synopses.tsv').read_text('utf8').splitlines())}
    original = subprocess.check_output(['git','ls-tree','-r',BASELINE,'docs/assets'],cwd=ROOT).decode().splitlines()
    blobs = {x.split('\t')[1]:x.split()[2] for x in original}
    proofs = {x['n']:x for p in (ROOT/'build').glob('verified-*.json') for x in read(p)['episodes']}
    scripts = {1:ROOT/'studio/story.py'}
    for p in (ROOT/'scripts').glob('*.txt'):
        for n in re.findall(r'^## (\d+) / ',p.read_text('utf-8-sig'),re.M):
            scripts[int(n)] = p
    return episodes, LINES, SLUG, synopsis, blobs, proofs, scripts


def hhc_proof(ep, recovery):
    from story import CAST
    n = ep['n']
    key = f'HHC{n:02}'
    episodes, lines, slug, synopsis, blobs, historical, scripts = hhc_assets()
    title = 'Mật khẩu Wi-Fi'
    if n != 1:
        e = episodes[n]
        title, lines, slug = e.title, e.lines, e.slug
    check(ep['title']==title and ep['description']==synopsis[n] and ep['video'].endswith('/'+slug+'.mp4'), 'Script mismatch')
    check(ep['sha256']==recovery['manifest_sha256'] and recovery['status'] in ('RECOVERED_EXACT','MATCH_LOCAL'), 'No original movie')
    path = Path(recovery['selected'])
    check(path.name==slug+'.mp4' and path.stat().st_size==ep['bytes'],'Original bytes missing')
    folder = ROOT/'build' if n==1 else ROOT/'build'/f'ep{n:02}'
    timing = read(folder/'timeline.json')
    check(round(timing['frames']/24,3)==ep['seconds'],'Timeline duration')
    poster = ROOT/'build/first-public'/ep['poster']
    vtt = WEB/ep['vtt']
    check(vtt.stem==slug and ep['poster']==('assets/poster.webp' if n==1 else f'assets/tap-{n:02}.webp'), 'Cover ID')
    for src,kind in [(poster,'poster'),(vtt,'vtt')]:
        data = src.read_bytes()
        if kind=='vtt':
            data = data.replace(b'\r\n',b'\n')
        blob = hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data, usedforsecurity=False).hexdigest()
        check(blob==blobs['docs/'+ep[kind]], 'Asset differs from original git object '+src.name)
    cues = captions(vtt,ep['seconds'])
    check(len(cues)==len(lines)==len(timing['lines']), 'Cue coverage')
    for (start,end,text),line in zip(cues,lines):
        t = timing['lines'][line.key]
        check(t['actor']==line.actor and t['words']==line.words,'Timeline script')
        check(text==f'<v {CAST[line.actor][0]}>'+line.words.replace('|',' ')+'</v>', 'Cue dialogue '+text)
        tail = min(.22,line.gap*.75) if n==1 else min(.24,line.gap*.8)
        check(abs(t['start']-start)<.002 and abs(t['end']+tail-end)<.002, 'Cue synchronization')
    old = historical.get(n)
    if old and old['sha256']==ep['sha256']:
        check(old['frames']==timing['frames'] and old['cues']==len(cues) and old['bytes']==ep['bytes'], 'Historical evidence differs')
    return dict(key=key,series=HHC_TITLE,title=title,description=ep['description'],path=str(path),
                bytes=ep['bytes'],sha256=ep['sha256'],seconds=ep['seconds'],frames=timing['frames'],
                poster=str(poster),poster_sha256=digest(poster),subtitle=str(vtt),subtitle_sha256=digest(vtt),cues=len(cues),
                script=str(scripts[n]),script_sha256=digest(scripts[n]),narration_sha256=text_hash(normal(' '.join(x.words for x in lines))),
                timing=str(folder/'timeline.json'),timing_sha256=digest(folder/'timeline.json'),
                manifest=str(SNAP/'hhc.json'),recovery=recovery['status'],history_sha256=old['sha256'] if old else '',
                prior_qa='MATCHED' if old and old['sha256']==ep['sha256'] else 'OTHER_EDIT' if old else 'NO_PRIOR_REPORT',
                proof_type='Website release manifest, original script, timeline and Git assets',
                voice='vi-VN-NamMinhNeural / vi-VN-HoaiMyNeural',score='studio/audio.py' if n==1 else 'studio/soundtrack.py')


def corrected_proof(film, queue, prod, independent, sums):
    key = film['episode_id']
    sha = film['sha256']
    q, c, a = queue[key], prod[key], independent[key]
    path = DOM / film['local_path']
    check(path.resolve().parent==DELIVERY.resolve() and path.name.startswith(key+'_') and path.suffix=='.mp4', 'Not a corrected delivery')
    check(q['status']==c['status']==a['queue_status']=='COMPLETE' and a['classification']=='VERIFIED_COMPLETE' and
          a['independent_audit_included']=='True', 'Unverified delivery')
    check(q['checksum']==c['checksum']=='VERIFIED' and all(q[x]==c[x]=='PASS' for x in ('technical','additional','qa','asset_status')),
          'Production gate')
    check(a['technical_qa_result']==a['additional_qa_result']=='PASS' and float(a['distance'])>.028,'Independent QA/duplicate gate')
    check(q['movie']==c['movie']==a['video_path']==film['local_path'] and q['proof']==c['proof']==a['technical_qa_report']==film['qa'], 'Version identity')
    check(sha==sums[path.name]==q['sha256']==c['sha256']==a['actual_sha256']==a['recorded_sha256']==a['manifest_sha256'], 'Recorded hashes disagree')
    proof = DOM / film['qa']
    check(digest(proof)==film['qa_sha256']==q['proof_sha256']==a['qa_sha256'], 'QA hash')
    qa = read(proof)
    t = qa['technical']
    check(qa['episode_id']==key and qa['status']=='PASS' and sha==qa['sha256']==t['movie']['sha256'] and
          t['movie']['path']==film['local_path'] and path.stat().st_size==t['movie']['bytes']==int(a['bytes']), 'QA identity')
    check(TC<=set(t['checks']) and all(v is True for v in t['checks'].values()),'Incomplete production checks')
    check((t['width'],t['height'],t['frames'],t['fps'],t['duration_seconds'],t['codec'],t['audio'],t['channels'],int(t['hz'])) ==
          (1080,1920,900,'30/1',30,'h264','aac',2,48000),'Production format')
    check(-17<=float(t['levels']['input_i'])<=-13 and float(t['levels']['input_tp'])<=-1,'Production loudness')
    av, sub, visual = qa['audio_sync'],qa['subtitle'],qa['additional_qa']
    glyphs = sub['burned_glyph_verification']
    check(len(av['voice'])==len(glyphs)==len(sub['ass_cues'])==sub['cues']==6 and sub['status']=='PASS','Caption count')
    check(min(av['decoded_stereo_vs_master'])>.96 and all(abs(v['lag_ms'])<=10 and v['zero_lag_correlation']>=.88 for v in av['voice']), 'Audio synchronization')
    check(all(g['missing_inside']==0 and abs(g['first']-g['expected_first'])<=1 and
              abs(g['end_exclusive']-g['expected_end_exclusive'])<=1 for g in glyphs), 'Glyph synchronization')
    check(len(visual['hashes'])==15 and len(set(visual['hashes']))==visual['distinct']>=12 and
          len(visual['motion_per_shot'])==6 and min(visual['motion_per_shot'])>.3, 'Motion evidence')
    script = path.with_suffix('.story.json')
    story = read(script)
    script_hash = text_hash(json.dumps(story,ensure_ascii=False,sort_keys=True))
    title = film['title']
    check(title==story['title']==q['title']==c['title']==a['title'] and story['episode_id']==key and len(story['shots'])==6 and
          story['series']==DOM_TITLE and story['script_mode']=='individually_authored','Story identity')
    check(script_hash==q['script_hash']==qa['script_sha256']==a['script_sha256'], 'Script hash')
    # A corrected visual edit can keep the approved script, narration and cue revision.
    expected = q.get('delivery_stem',f"{key}_{story['slug']}_v{story['revision']}")
    check(path.stem==expected and re.fullmatch(re.escape(key+'_'+story['slug'])+r'_v[1-9]\d*',path.stem), 'Movie name does not match story')
    check(path.name not in q.get('retained_revisions',{}),'Retired version')
    check(path.with_suffix('.script.md').read_text('utf-8-sig').splitlines()[0]==f'# {key} · {title}', 'Title mismatch')
    dep_path = DOM / q['dependencies']
    check(digest(dep_path)==q['dependency_sha256'] and q['dependencies']==c['dependencies']==a['dependencies'],'Source manifest')
    dep = read(dep_path)
    check(dep['asset_status']=='PASS' and dep['episode_id']==key and dep['script_hash']==script_hash and
          all(dep['checks'][f]=='PASS' for f in ('script','voice','music','subtitle')) and not dep['invalid'] and not dep['missing'], 'Source QA')
    check(dep['details']['script']['editorial']=='PASS' and dep['details']['voice']['asr_word_error_ratio']<=.15, 'Editorial or ASR')
    for info in dep['files'].values():
        check((DOM/info['path']).stat().st_size == info['bytes'], 'Missing production component '+info['path'])
    def component(name):
        source = dep['files'][name]
        original = DOM / source['path']
        check(digest(original)==source['sha256'],'Component hash mismatch '+name)
        return original
    voice = read(component('voice.json'))
    score = component('score.json')
    ass = component('vi.ass')
    check(digest(ass)==sub['ass_sha256'], 'ASS digest')
    srt = path.with_suffix('.srt')
    check(digest(srt)==sub['srt_sha256']==dep['files']['vi.srt']['sha256'],'SRT digest')
    cues = captions(srt,30)
    check(len(cues)==6,'SRT count')
    for (start,end,words),shot,ass_cue in zip(cues,story['shots'],sub['ass_cues']):
        check(words==shot['text']==ass_cue['text'] and abs(ass_cue['start']-start)<.011 and abs(ass_cue['end']-end)<.011, 'Subtitle content or timing')
    poster = path.with_suffix('.jpg')
    poster_hash = digest(poster)
    if key in ORIGINAL_DOM:
        short_report = read(path.with_suffix('.qa.json'))
        check(short_report['status']=='PASS' and short_report['sha256']==sha and short_report['editorial']['status']=='PASS','Original acceptance')
    else:
        motion_path = DOM/q['motion_report']
        check(digest(motion_path)==q['motion_sha256']==qa['motion_sha256'], 'Motion digest')
        motion = read(motion_path)
        check(motion['status']=='PASS' and motion['episode_id']==key and motion['script_sha256']==script_hash and
              motion['frames']==900 and not motion['issues'] and motion['contacts'] and
              digest(path.with_suffix('.motion.json'))==motion['program']['sha256'], 'Motion report')
        package = read(DOM/q['packaging']/'package/bundle.json')
        check(package['episode_id']==key and package['stem']==path.stem and package['sha256']==sha, 'Packaging')
        bundle = {Path(x['path']).name:x['sha256'] for x in package['files']}
        check(bundle[poster.name]==poster_hash and bundle[srt.name]==sub['srt_sha256'] and bundle[script.name]==digest(script), 'Packaged assets')
    dialogue = [s['text'] for s in story['shots']]
    return dict(key=key,series=DOM_TITLE,title=title,description=' '.join(dialogue[:2]),path=str(path),
                sha256=sha,bytes=t['movie']['bytes'],seconds=30,frames=900,poster=str(poster),poster_sha256=poster_hash,
                subtitle=str(srt),subtitle_sha256=sub['srt_sha256'],cues=len(cues),script=str(script),script_sha256=digest(script),
                canonical_story_sha256=script_hash,narration_sha256=text_hash(normal(' '.join(dialogue))),
                manifest=str(SNAP/'dom.json'),prior_qa='MATCHED',production_qa=str(proof),production_qa_sha256=film['qa_sha256'],
                proof_type='Production and independent corrected QA',dependencies=str(dep_path),dependency_sha256=q['dependency_sha256'],
                motion=q.get('motion_report','original acceptance'),revision=int(path.stem.rsplit('_v',1)[1]),
                story_revision=story['revision'],
                voice=voice.get('voice','unresolved'),voice_model=voice.get('model','unresolved'),voice_path=dep['files']['voice.json']['path'],
                score=str(score),font_source=str(ass),min_stereo_correlation=min(av['decoded_stereo_vs_master']),
                max_voice_lag_ms=max(abs(v['lag_ms']) for v in av['voice']),asr_word_error_ratio=dep['details']['voice']['asr_word_error_ratio'],
                nearest_prior=a['nearest_episode'],prior_distance=float(a['distance']))


def collect(recheck=False):
    freeze()
    websites = read(SNAP/'hhc.json')
    restored = unique(read(WORK/'recovery.json'),'n')
    queue = read(SNAP/'queue.json')
    corrected = read(SNAP/'dom.json')
    prod = unique(table(SNAP/'catalog.csv'),'episode_id')
    independent = unique(table(SNAP/'independent.csv'),'episode_id')
    active = unique(corrected['films'],'episode_id')
    sums = {name:sha for sha,name in (line.split('  ',1) for line in (SNAP/'dom.sha256').read_text('utf8').splitlines())}
    check(set(queue)==set(prod)==set(independent)=={f'EP{n:04}' for n in range(1,1001)}, 'DOM ID coverage')
    check(set(active)=={k for k,r in independent.items() if r['classification']=='VERIFIED_COMPLETE'}==
          {k for k,r in queue.items() if r['status']=='COMPLETE'}==set(read(SNAP/'checkpoint.json')['completed']), 'DOM release sets differ')
    check(len(sums)==len(active)==corrected['count']==read(SNAP/'audit.json')['unique_verified'],'Source count')
    rows, errors = [], []
    previous = unique(read(WORK/'source-checks.json')['passed'],'key') if recheck else {}
    for i,ep in enumerate([*websites,*active.values()]):
        key = ep['episode_id'] if 'episode_id' in ep else 'HHC%02d'%ep['n']
        try:
            item = previous.get(key) or (hhc_proof(ep,restored[ep['n']]) if 'n' in ep else
                    corrected_proof(ep,queue,prod,independent,sums))
            rows.append(item)
        except Exception as exc:
            import traceback
            if len(errors)<6:
                print(key,repr(exc),flush=True)
            errors.append(dict(key=key,reason=str(exc),detail=traceback.format_exc()))
        if (i+1)%25==0:
            print(now(),i+1,'inspected',len(rows),'passed',len(errors),'issues',flush=True)
    write(WORK/'source-checks.json',dict(checked=now(),originals=len(websites),corrected=len(active),passed=rows,errors=errors))
    print(now(),len(rows),'accepted source records,',len(errors),'issues',flush=True)
    check(not errors, 'Investigate source-checks.json before packaging')


if __name__=='__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--retry-failed', action='store_true',help='Retry failed records in this same frozen snapshot')
    collect(parser.parse_args().retry_failed)
