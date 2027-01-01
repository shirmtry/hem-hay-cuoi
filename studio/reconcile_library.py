"""Admit only movies with both an intact release chain and a fresh local decode receipt."""
import collections
import json
from pathlib import Path

from library_decode import DECODE, PROFILE, poster_score
from library_proofs import DOM_TITLE, HHC_TITLE, normal
from library_sources import (ROOT, DOM, DELIVERY, WORK, SNAP, check, digest, freeze, now, read,
                             save_csv, table, write)

EVIDENCE = ROOT / 'evidence'
TARGET = 200


def checks(row, covers):
    key, sha = row['key'], row['sha256']
    receipt = DECODE / (sha+'.json')
    data = read(receipt)
    probe = data['probe']
    v, a = probe['streams']
    portrait = row['series']==DOM_TITLE
    w,h,fps = (1080,1920,30) if portrait else (1920,1080,24)
    check(data['profile']==PROFILE and data['sha256']==sha and data['bytes']==row['bytes'] and data['exit_code']==0, 'Decode binding')
    check((v['width'],v['height'],v['avg_frame_rate'],v['pix_fmt'],v['codec_name'])==(w,h,f'{fps}/1','yuv420p','h264'),'Video profile')
    check((a['codec_name'],a['channels'],int(a['sample_rate']))==('aac',2,48000),'Audio profile')
    check(abs(float(v['duration'])-row['seconds'])<.001 and abs(float(a['duration'])-row['seconds'])<.051,'Duration')
    check(int(v['nb_frames'])==row['frames']==data['frames_decoded'] and
          abs(data['audio_samples']-round(48000*float(a['duration'])))<=1024,'Frame or sample loss')
    check(-24 < data['integrated_lufs'] < -10 and -12 < data['true_peak_dbtp'] < .02,'Signal outside HHC QA range')
    check(not data['signal_warnings'], data['signal_warnings'])
    check(len(data['hashes'])==15 and len(set(data['hashes']))>=12, 'Insufficient visual diversity')
    poster = Path(row['poster'])
    check(digest(poster)==row['poster_sha256'], 'Changed artwork')
    score = poster_score(data,poster)
    if portrait:
        cover = covers[key]
        check(cover['match'] and cover['video_sha256']==sha and cover['frame_sha256']==cover['file_sha256']==row['poster_sha256'], 'Frame JPEG differs')
        method = 'Exact JPEG at '+cover['timestamp']+' s'
        check(row['prior_qa']=='MATCHED' and row['min_stereo_correlation']>.96 and row['max_voice_lag_ms']<=10, 'Corrected evidence')
    else:
        check(probe['format']['tags']['title']==f"{HHC_TITLE} • Tập {key[3:]} – {row['title']}", 'Embedded MP4 title')
        check(score<=10, 'Original poster differs from its animated title card')
        method = f"Git cover and title card frame {data['title_frame']}"
    check(Path(row['path']).stat().st_size==row['bytes'] and digest(Path(row['subtitle']))==row['subtitle_sha256'], 'Source changed')
    return dict(row, width=w,height=h,fps=fps,codec=v['codec_name'],pixel_format=v['pix_fmt'],
                video_duration=float(v['duration']),audio_duration=float(a['duration']),audio_codec=a['codec_name'],
                sample_rate=int(a['sample_rate']),channels=a['channels'],audio_samples=data['audio_samples'],
                decoded_frames=data['frames_decoded'],technical_qa='PASS',additional_qa='PASS',
                hash_verification='MATCH',lufs=data['integrated_lufs'],true_peak_dbtp=data['true_peak_dbtp'],
                black_silence_freeze_events=len(data['signal_warnings']),check_time=data['checked'],
                decode_evidence=str(receipt),decode_evidence_sha256=digest(receipt),decode_seconds=data['decode_seconds'],
                free_mb=data['free_mb'],poster_test=method,poster_mean_abs_error=score,
                video_hashes=data['hashes'],automatic_review_only=True)


def cross_check(rows):
    for field in ('key','path','sha256','poster_sha256','narration_sha256','title'):
        vals = collections.defaultdict(list)
        for r in rows:
            val = normal(r[field]) if field=='title' else r[field]
            vals[val].append(r['key'])
        dup = [v for v in vals.values() if len(v)>1]
        check(not dup, f'Duplicate {field} {dup}')
    marks = {r['key']:int(''.join(r['video_hashes']),16) for r in rows}
    for r in rows:
        k = r['key']
        d,near = min(((marks[k]^mark).bit_count()/3840, other) for other,mark in marks.items() if other!=k)
        check(d>.028,f'Visual duplicate review needed for {k} and {near}')
        r.update(nearest=near,visual_distance=round(d,8))


def reconcile():
    freeze()
    proofs = read(WORK/'source-checks.json')
    covers = read(WORK/'cover-checks.json')
    rows, errors = [], list(proofs['errors'])
    for r in proofs['passed']:
        try:
            rows.append(checks(r,covers))
        except Exception as e:
            errors.append(dict(key=r['key'],error=repr(e)))
    if errors:
        write(WORK/'review-required.json',errors)
        raise RuntimeError(f'{len(errors)} checks need review. {errors[:2]}')
    cross_check(rows)
    original = read(SNAP/'hhc.json')
    corrected = read(SNAP/'dom.json')['films']
    check([r['key'] for r in rows]==[f"HHC{e['n']:02}" for e in original]+[e['episode_id'] for e in corrected], 'Manifest order or coverage')
    physical = table(SNAP/'physical.csv')
    check(digest(SNAP/'physical.csv')==read(SNAP/'index.json')['physical_sha256'], 'Arrival inventory changed')
    retained = read(SNAP/'audit.json')['retained_revisions']
    originals = {v['working_path']:v for v in read(WORK/'recovery.json')}
    accepted = {r['path']:r for r in rows}
    for r in physical:
        path = Path(r['path'])
        if str(path) in accepted:
            source = accepted[str(path)]
            r.update(source_id=source['key'],title=source['title'],sha256=source['sha256'],status='REUSED')
        elif path.name in retained and path.parent==DELIVERY:
            check(digest(path)==retained[path.name], 'Retained version changed')
            r.update(source_id=path.name[:6],title=read(path.with_suffix('.story.json'))['title'],sha256=retained[path.name],
                     status='REJECTED_EDIT_RETAINED',reason=read(DOM/read(SNAP/'queue.json')[path.name[:6]]['previous'])['reason'])
        else:
            old = originals[str(path)]
            check(old['status']=='RECOVERED_EXACT' and old['manifest_sha256']!=old['working_sha256'], 'Unexplained media')
            r.update(source_id=f"HHC{old['n']:02}",title=old['title'],sha256=old['working_sha256'],
                     status='OTHER_LOCAL_EDIT_PRESERVED',reason='Different hash from website release. Exact published file recovered separately.')
    numbered = [dict(n=n,**row) for n,row in enumerate(rows,1)]
    summary = dict(checked=now(),target=TARGET,original_web=len(original),local_arrival=len(physical),
                   physical_status=dict(collections.Counter(r['status'] for r in physical)),
                   local_recovered=sum(r.get('recovery')=='RECOVERED_EXACT' for r in rows),
                   corrected_unlisted=len(corrected),verified_unique=len(rows),shortfall=max(0,TARGET-len(rows)),
                   actual_increase=len(rows)-len(original),prior_qa=dict(collections.Counter(r['prior_qa'] for r in rows if r['series']==HHC_TITLE)),
                   streams_both=len(rows),technical_pass=len(rows),additional_pass=len(rows),
                   bytes=sum(r['bytes'] for r in rows),seconds=round(sum(r['video_duration'] for r in rows),3),
                   decoded_frames=sum(r['decoded_frames'] for r in rows),audio_samples_per_channel=sum(r['audio_samples'] for r in rows),
                   cues=sum(r['cues'] for r in rows),nearest_distance=min(r['visual_distance'] for r in rows),
                   unique_video_pairs=len(rows)*(len(rows)-1)//2,legacy_included=0,website_renders=0,
                   ffmpeg=read(Path(rows[0]['decode_evidence']))['ffmpeg'],
                   decode_start_first_completed=min(r['check_time'] for r in rows),last_decode=max(r['check_time'] for r in rows),
                   min_start_free_mb=min(r['free_mb'] for r in rows if r['free_mb'] is not None),
                   hhc_max_poster_error=max(r['poster_mean_abs_error'] for r in rows if r['series']==HHC_TITLE))
    write(WORK/'verified.json',numbered)
    write(EVIDENCE/'sources.json',read(SNAP/'index.json'))
    write(EVIDENCE/'original-51.json',(SNAP/'hhc.json').read_bytes())
    write(EVIDENCE/'source-qa.jsonl',''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in numbered))
    save_csv(EVIDENCE/'verified-episodes.csv',[{k:v for k,v in r.items() if k!='video_hashes'} for r in numbered])
    save_csv(EVIDENCE/'arrival-physical.csv',physical)
    save_csv(EVIDENCE/'originals-reconciliation.csv',list(originals.values()))
    save_csv(EVIDENCE/'dom-snapshot.csv',table(SNAP/'catalog.csv'))
    summary.update(verified_index_sha256=digest(WORK/'verified.json'),qa_table_sha256=digest(EVIDENCE/'verified-episodes.csv'))
    write(EVIDENCE/'reconciliation.json',summary)
    print(json.dumps(summary,ensure_ascii=False,indent=2))


if __name__=='__main__':
    reconcile()
