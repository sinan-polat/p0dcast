"""Automatic tests for DIP Grafik-generator.

  python tests/run_tests.py            run every test
  python tests/run_tests.py --update   redraw the golden frames (after a deliberate design change)

1. The page opens without JavaScript errors.
2. Golden frames: every template is drawn at fixed times and compared with tests/golden/*.png,
   so an accidental change in layout, font, colour or animation is caught.
3. Exports: Navneskilt as MP4 (H.264, BT.709) and as transparent MOV, the three thumbnails,
   and a complete episode built from a generated test clip. Each file is checked with ffprobe.
"""
import base64, io, json, subprocess, sys, time, zipfile
from pathlib import Path
import numpy as np
from PIL import Image
from _dip import page, run, save, have, OUT, ROOT

GOLD = ROOT / 'tests' / 'golden'
UPDATE = '--update' in sys.argv
W, H = 960, 540
FRAMES = [('in', 2.0), ('in', 4.0), ('gi', 1.2), ('gi', 4.0), ('lt', 1.5), ('ch', 1.5), ('qt', 3.0),
          ('fo', 2.0), ('tr', 0.75), ('ou', 3.0), ('th', 0.0), ('rh', 1.2), ('re', 2.0), ('rb', 2.0), ('rp', 1.0)]
# reel graphics are 9:16 and get their text from the reel settings
OVER = {'rh': {'text': 'Jeg skal forsvare, *at jeg går påklædt*', 'tag': '#ForsvarTørklædet', 'ep': '24', 'dur': 5},
        're': {'tag': '#ForsvarTørklædet', 'ep': '24'}, 'rb': {'tag': '#ForsvarTørklædet', 'ep': '24', 'dur': 10},
        'rp': {'text': 'Det er *min* ret', 'style': 'word', 'pos': 'mid'}}

ok = True


def report(name, good, info=''):
    global ok
    ok &= good
    print(('  OK  ' if good else ' FEJL ') + name + (f'  ({info})' if info else ''), flush=True)


def probe(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(path)],
                       capture_output=True, text=True)
    return json.loads(r.stdout or '{}')


def decodes(path):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 'null', '-'], capture_output=True, text=True)
    return r.returncode == 0 and not r.stderr.strip(), r.stderr.strip()[:200]


def golden(pg):
    GOLD.mkdir(parents=True, exist_ok=True)
    for tpl, t in FRAMES:
        w, h = (H, W) if tpl in OVER else (W, H)
        url = pg.evaluate("a=>window.__dip.renderStill(a[0],a[1],a[2],a[3],a[4])", [tpl, t, w, h, OVER.get(tpl)])
        img = Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGB')
        f = GOLD / f'{tpl}_{t:.2f}.png'
        if UPDATE or not f.exists():
            img.save(f)
            report(f'golden {f.name}', True, 'gemt som ny reference')
            continue
        a = np.asarray(img, dtype=np.int16)
        b = np.asarray(Image.open(f).convert('RGB'), dtype=np.int16)
        if a.shape != b.shape:
            report(f'golden {f.name}', False, 'forkert størrelse')
            continue
        d = np.abs(a - b).max(axis=2)
        mean, bad = float(d.mean()), float((d > 48).mean() * 100)
        good = mean < 2.0 and bad < 0.8
        if not good:
            img.save(OUT / f'AFVIGER_{f.name}')
        report(f'golden {f.name}', good, f'gns. afvigelse {mean:.2f}, {bad:.2f}% pixels ændret')


def export_tpl(pg):
    pg.click('#mode button[data-v=tpl]')
    pg.evaluate("window.__dip.setTpl('lt')")
    pg.select_option('#res', 'hd')
    pg.uncheck('#both')
    for bg, ext in [('black', 'mp4'), ('alpha', 'mov')]:
        pg.select_option('#bg', bg)
        t0 = time.time()
        run(pg, '#export')
        f = save(pg, OUT / f'navneskilt.{ext}')
        s = probe(f).get('streams', [])
        v = next((x for x in s if x.get('codec_type') == 'video'), {})
        a = next((x for x in s if x.get('codec_type') == 'audio'), None)
        if ext == 'mp4':
            good = (v.get('codec_name') == 'h264' and v.get('width') == 1920 and v.get('color_primaries') == 'bt709'
                    and v.get('color_range') == 'tv' and a is not None)
            info = f"{v.get('codec_name')} {v.get('width')}x{v.get('height')} {v.get('pix_fmt')} {v.get('color_range')}"
        else:
            good = v.get('codec_name') == 'qtrle' and v.get('pix_fmt') == 'argb'
            info = f"{v.get('codec_name')} {v.get('pix_fmt')}"
        dec, err = decodes(f)
        report(f'eksport Navneskilt .{ext}', good and dec, f'{info}, {time.time() - t0:.0f} s {err}')


def export_thumbs(pg):
    pg.evaluate("window.__dip.setTpl('th')")
    time.sleep(.3)
    pg.check('#both')
    run(pg, '#export')
    f = save(pg, OUT / 'thumbnails.zip')
    pg.uncheck('#both')
    z = zipfile.ZipFile(f)
    sizes = {}
    for n in z.namelist():
        im = Image.open(io.BytesIO(z.read(n)))
        sizes[n.split('/')[-1]] = im.size
    yt = [s for n, s in sizes.items() if 'YouTube' in n]
    sq = [s for n, s in sizes.items() if 'Cover' in n]
    yt_bytes = max((i.file_size for i in z.infolist() if 'YouTube' in i.filename), default=0)
    good = yt == [(1920, 1080)] and len(sq) == 2 and all(s == (3000, 3000) for s in sq) and yt_bytes < 2_000_000
    report('thumbnails (YouTube + 2 covers)', good, ', '.join(f'{n} {s[0]}x{s[1]}' for n, s in sizes.items()))


def export_episode(pg):
    clip = OUT / 'testklip.mp4'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', 'testsrc2=s=1920x1080:r=30:d=8',
                    '-f', 'lavfi', '-i', 'aevalsrc=0.3*sin(2*PI*220*t)*lt(mod(t\\,2.6)\\,1.9):s=48000:d=8', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-g', '30',
                    '-c:a', 'aac', '-shortest', str(clip)], check=True)
    pg.click('#mode button[data-v=seq]')
    time.sleep(.5)
    pg.set_input_files('#srcFile', str(clip))
    pg.wait_for_function("/Klar|Kunne ikke/.test(document.getElementById('status').textContent)", timeout=120000)
    pg.evaluate("""(()=>{const s=window.__dip.state.seq;Object.assign(s,{voice:false,hook:false,intro:'none',mainIn:0,
        mainOut:6,ou:false,lt:true,ltAt:1,fo:false,bed:false,lut:true,zoom:false});window.__dip.seqFields();window.__dip.replan()})()""")
    t0 = time.time()
    res = pg.evaluate("""(async()=>{const d=await navigator.storage.getDirectory();window.__dip.setDir(d);
        const r=await window.__dip.exportSeqForTest('h');window.__dip.setDir(null);
        const f=await (await d.getFileHandle(r.name)).getFile();const ab=new Uint8Array(await f.arrayBuffer());
        let s='';for(let i=0;i<ab.length;i+=32768)s+=String.fromCharCode.apply(null,ab.subarray(i,i+32768));
        return {name:r.name,streamed:r.blob===null,b64:btoa(s)}})()""")
    f = OUT / 'episode.mp4'
    f.write_bytes(base64.b64decode(res['b64']))
    p = probe(f)
    v = next((x for x in p.get('streams', []) if x.get('codec_type') == 'video'), {})
    a = next((x for x in p.get('streams', []) if x.get('codec_type') == 'audio'), None)
    dur = float(p.get('format', {}).get('duration', 0))
    dec, err = decodes(f)
    good = res['streamed'] and v.get('codec_name') == 'h264' and a is not None and 5.5 < dur < 6.6 and dec
    report('samlet episode (streamet til disk)', good, f"{v.get('codec_name')} {v.get('width')}x{v.get('height')}, "
           f"{dur:.2f} s, {time.time() - t0:.0f} s {err}")


def export_reel(pg):
    clip = OUT / 'reelklip.mp4'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', 'testsrc2=s=1080x1920:r=30:d=22',
                    '-f', 'lavfi', '-i', 'aevalsrc=0.3*sin(2*PI*220*t)*lt(mod(t\\,2.6)\\,1.9):s=48000:d=22',
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-g', '30', '-c:a', 'aac', '-shortest', str(clip)], check=True)
    pg.click('#mode button[data-v=reel]')
    time.sleep(.5)
    pg.set_input_files('#rlFile', str(clip))
    pg.wait_for_function("/Klar|Kunne ikke/.test(document.getElementById('status').textContent)", timeout=120000)
    pg.evaluate("document.querySelector('details[data-sec=hook]').open=true")
    pg.fill('#rlText', 'Test af *hook*')
    pg.select_option('#rlSpk', 'Elias Lamrabet')
    pg.evaluate("(()=>{const r=window.__dip.state.reel;r.quotes=[{src:12,text:'Test af *citat*',dur:0}];r.pops=[{src:15,text:'73 %',sub:'test',style:'stat',pos:'mid'}];window.__dip.replan()})()")
    pl = pg.evaluate("(()=>{const p=window.__dip.buildReelPlan();return{tot:p.tot,cuts:p.cuts,hook:p.seq[0].hook===true}})()")
    pg.select_option('#res', 'hd')
    t0 = time.time()
    run(pg, '#export')
    f = save(pg, OUT / 'reel.mp4')
    p = probe(f)
    v = next((x for x in p.get('streams', []) if x.get('codec_type') == 'video'), {})
    a = next((x for x in p.get('streams', []) if x.get('codec_type') == 'audio'), None)
    dur = float(p.get('format', {}).get('duration', 0))
    dec, err = decodes(f)
    good = (pl['hook'] and pl['cuts'] >= 3 and v.get('width') == 1080 and v.get('height') == 1920
            and v.get('r_frame_rate') == '60/1' and a is not None and abs(dur - pl['tot']) < .2 and dec)
    report('reel 9:16 60 fps (hook, stramme klip, slutkort)', good,
           f"{v.get('width')}x{v.get('height')} {v.get('r_frame_rate')} fps, {dur:.1f} s, {pl['cuts']} klip, "
           f"hook={pl['hook']}, {time.time() - t0:.0f} s {err}")


def export_ffpack(pg):
    """Reel as FFmpeg render package: unpack next to the clip, run the start script, compare with the plan."""
    import shutil
    pg.evaluate("window.showDirectoryPicker=undefined")
    t0 = time.time()
    run(pg, '#rlFF')
    f = save(pg, OUT / 'ffpakke.zip')
    work = OUT / 'ffwork'
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir()
    zipfile.ZipFile(f).extractall(work)
    shutil.copy(OUT / 'reelklip.mp4', work / 'reelklip.mp4')
    d = next(p for p in work.iterdir() if p.is_dir())
    names = sorted(x.name for x in d.iterdir())
    r = subprocess.run(['bash', str(d / 'lav_video.command')], capture_output=True, text=True, timeout=900)
    out = next(d.glob('DIP_Reel_*.mp4'), None)
    tot = pg.evaluate("window.__dip.buildReelPlan().tot")
    good, info = False, (r.stderr or r.stdout)[-300:]
    if out:
        p = probe(out)
        v = next((x for x in p.get('streams', []) if x.get('codec_type') == 'video'), {})
        a = next((x for x in p.get('streams', []) if x.get('codec_type') == 'audio'), None)
        dur = float(p.get('format', {}).get('duration', 0))
        dec, err = decodes(out)
        good = (r.returncode == 0 and v.get('width') == 1080 and v.get('height') == 1920 and v.get('r_frame_rate') == '60/1'
                and a is not None and abs(dur - tot) < .1 and dec and 'Lav_video.bat' in names and 'render.ps1' in names)
        info = f"{v.get('codec_name')} {v.get('width')}x{v.get('height')} {v.get('r_frame_rate')}, {dur:.2f} s (plan {tot:.2f}), {time.time() - t0:.0f} s {err}"
    report('FFmpeg-renderpakke til reel', good, info)


def main():
    if not have('ffprobe'):
        sys.exit('ffmpeg/ffprobe mangler')
    with page() as pg:
        ver = pg.evaluate("document.title + ' ' + (document.querySelector('.ver')?.textContent||'')")
        print('Tester', ver.strip())
        golden(pg)
        if not UPDATE:
            export_tpl(pg)
            export_thumbs(pg)
            export_episode(pg)
            export_reel(pg)
            export_ffpack(pg)
        report('ingen JavaScript-fejl', not pg.errors, '; '.join(pg.errors)[:300])
    print('\nALT BESTÅET' if ok else '\nNOGLE TESTS FEJLEDE')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
