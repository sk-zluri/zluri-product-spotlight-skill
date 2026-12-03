"""Readable text view of a dump.jsx JSON: python aep_dump_text.py dump.json out.txt [comp-name-filter]"""
import json, sys, contextlib
sys.stdout.reconfigure(encoding="utf-8")

def walk(props, path, out):
    for p in props:
        if 'c' in p:
            walk(p['c'], path + [p['n']], out)
        else:
            out.append((path + [p['n']], p))

def fmtv(v):
    s = json.dumps(v)
    return s if len(s) < 140 else s[:140] + '…'

def main(fn, comp_filter=None):
    d = json.load(open(fn, encoding='utf-8'))
    for it in d['items']:
        if it['kind'] != 'Composition':
            continue
        if comp_filter and comp_filter not in it['n']:
            continue
        print(f"\n######## COMP '{it['n']}' {it['w']}x{it['h']} {it['fps']}fps dur={it['dur']:.3f}s folder={it.get('folder')} bg={it.get('bg')} markers={it.get('markers')}")
        for L in it['layers']:
            if 'err' in L:
                print('  ERR', L); continue
            extra = ' '.join(f"{k}={L[k]}" for k in ('parent','matte','matteLayer','isMatte','threeD','mb','timeRemap','collapse','blend','audio','comment','label','en') if k in L)
            print(f"  [{L['i']}] {L['type']:10s} '{L['n']}' src={L.get('src')} in={L['in']:.3f}({L['inF']}f) out={L['out']:.3f}({L['outF']}f) start={L['start']:.3f} stretch={L['stretch']} {extra}")
            flat = []
            walk(L['props'], [], flat)
            for path, p in flat:
                name = '/'.join(path)
                if 'keys' in p:
                    print(f"      KEYS {name}:")
                    for k in p['keys']:
                        e = f"in={k.get('iI')}{k.get('eIn')} out={k.get('oI')}{k.get('eOut')}"
                        sp = ''
                        if 'sIn' in k: sp = f" sIn={k['sIn']} sOut={k['sOut']}"
                        print(f"        f{k['f']:>7} t={k['t']:.3f} v={fmtv(k.get('v'))} {e}{sp}")
                elif 'expr' in p:
                    print(f"      EXPR {name}: {p['expr'][:600]!r}" + (f"  under it = {fmtv(p['pre'])}" if 'pre' in p else ''))
                elif 'v' in p:
                    print(f"      {name} = {fmtv(p['v'])}")

if __name__ == '__main__':
    with open(sys.argv[2], 'w', encoding='utf-8') as fh, contextlib.redirect_stdout(fh):
        main(sys.argv[1], sys.argv[3] if len(sys.argv) > 3 else None)
