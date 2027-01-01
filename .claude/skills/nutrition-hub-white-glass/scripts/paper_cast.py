#!/usr/bin/env python3
"""Gym Gang cast: ready see-through PNGs of the paper characters and props for b-roll (templates/paper-cast.html).

  paper_cast.py make jeeta out.png [--mood worried] [--talk .6] [--up .8] [--text "Chal bro!"] [--color "#2F6DB5"] [--depth PY]
  paper_cast.py sheet outdir        every character and prop
Characters: jeeta cap side coach dada.  Props: jar barbell shades bed table bubble.
--depth PY = the python that has bpy (set-up in paper3d.py): real paper thickness and shadows; without it the flat paper look.
Then grade it to its background: paper_grade.py put bg.jpg out.png still.jpg --x .5 --feet .9 --h .5 --sink .05
"""
import argparse, os, subprocess, sys, tempfile, urllib.parse
D = os.path.dirname(os.path.abspath(__file__)); PAGE = os.path.join(D, '..', 'templates', 'paper-cast.html')
WHO = 'jeeta cap side coach dada'.split(); PROP = 'jar barbell shades bed table bubble'.split()
SHOT = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:+process.argv[3]});let e=0;
p.on('pageerror',x=>{console.error(x.message);e=1});await p.goto(process.argv[1]);await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:process.argv[2],omitBackground:true});await b.close();process.exit(e)})()"""


def make(name, out, o):
    q = {'who' if name in WHO else 'prop': name, **{k: v for k, v in o.items() if v is not None and k in ('mood', 'talk', 'up', 'text', 'color', 'k')}}
    query = '?' + urllib.parse.urlencode(q, quote_via=urllib.parse.quote); out = os.path.abspath(out)
    if o.get('depth') and name != 'bubble' and name != 'jar':              # words stay flat and sharp
        with tempfile.TemporaryDirectory() as t:
            subprocess.run(['node', os.path.join(D, 'paper3d_extract.cjs'), os.path.relpath(PAGE) + query, '0', t, '0'], check=True, stdout=subprocess.DEVNULL)
            subprocess.run([o['depth'], os.path.join(D, 'paper3d.py'), t + '/p0.json', out, '1080', '20'], check=True, stdout=subprocess.DEVNULL)
    else: subprocess.run(['node', '-e', SHOT, 'file://' + os.path.realpath(PAGE) + query, out, '2'], check=True)
    print(out)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('cmd', choices=['make', 'sheet']); p.add_argument('a'); p.add_argument('b', nargs='?')
    for k in ('mood', 'text', 'color', 'depth'): p.add_argument('--' + k)
    for k in ('talk', 'up', 'k'): p.add_argument('--' + k, type=float)
    o = vars(p.parse_args())
    if o['cmd'] == 'sheet':
        os.makedirs(o['a'], exist_ok=True)
        for n in WHO + PROP: make(n, os.path.join(o['a'], n + '.png'), o)
    elif o['a'] not in WHO + PROP or not o['b']: p.error('make needs one of: ' + ' '.join(WHO + PROP) + ', and out.png')
    else: make(o['a'], o['b'], o)
