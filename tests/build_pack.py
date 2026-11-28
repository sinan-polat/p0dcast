"""Build a complete episode pack (all motion graphics + thumbnails) from the site, without a browser at hand.

Used by the GitHub Action "Byg episodepakke". Settings come from environment variables:
  EP, TITEL, UNDERTITEL, TALERE (comma-separated names), OPLOESNING (4k or hd)
Speaker photos: put taler1.jpg, taler2.jpg, taler3.jpg (or .png) in the folder pakke/ in the repo.
Result: tests/out/DIP_Episodepakke.zip
"""
import json, os, sys, time
from pathlib import Path
from _dip import page, run, save, OUT, ROOT

ep = os.environ.get('EP', '').strip()
titel = os.environ.get('TITEL', '').strip()
under = os.environ.get('UNDERTITEL', '').strip()
talere = [n.strip() for n in os.environ.get('TALERE', '').split(',') if n.strip()][:4]
res = 'hd' if os.environ.get('OPLOESNING', '4k').lower() in ('hd', '1080p', '1080') else '4k'

with page() as pg:
    pg.click('#mode button[data-v=tpl]')
    pg.evaluate("window.__dip.setTpl('gi')")
    time.sleep(.3)
    s = {'ep': ep, 'title': titel, 'sub': under, 'names': talere}
    pg.evaluate("""s=>{const st=window.__dip.state;
        if(s.ep)st.th.ep=s.ep;
        if(s.title){st.th.title=s.title;st.gi.title=s.title}
        if(s.sub){st.th.sub=s.sub;st.gi.label=s.sub}
        if(s.names.length){st.gi.count=s.names.length;s.names.forEach((n,i)=>st.gi.speakers[i].name=n)}
        window.__dip.setTpl('gi')}""", s)
    for i in range(4):
        for ext in ('jpg', 'jpeg', 'png'):
            f = ROOT / 'pakke' / f'taler{i + 1}.{ext}'
            if f.exists() and pg.locator(f'#sf{i}').count():
                pg.set_input_files(f'#sf{i}', str(f))
                print('Foto:', f.name)
                break
    time.sleep(1)
    pg.select_option('#res', res)
    t0 = time.time()
    print(run(pg, '#pack', timeout=5_400_000))
    out = save(pg, OUT / 'DIP_Episodepakke.zip')
    print(f'{out} ({out.stat().st_size / 1e6:.1f} MB) på {time.time() - t0:.0f} s')
    if pg.errors:
        sys.exit('JavaScript-fejl: ' + '; '.join(pg.errors))
