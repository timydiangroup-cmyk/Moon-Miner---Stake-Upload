# Compresses math-build/books_<mode>.jsonl to ../math/books_<mode>.jsonl.zst, copies lookup tables and index.json,
# and verifies each mode the way Stake Engine checks it: one CSV row per round, same payouts in the same order,
# no round over 1 MiB, every file named in index.json present.
#   python -I pack_math.py <V11 folder> [mode ...]
import sys, os, json, shutil, csv
import compression.zstd as zstd
V = sys.argv[1]; only = sys.argv[2:]
B, OUT = os.path.join(V, 'math-build'), os.path.join(V, 'math-upload')
os.makedirs(OUT, exist_ok=True)
idx = json.load(open(os.path.join(B, 'index.json')))
for m in idx['modes']:
    if only and m['name'] not in only: continue
    src = os.path.join(B, m['events'][:-4]); dst = os.path.join(OUT, m['events'])
    pays, maxline, n = [], 0, 0
    with open(src, 'rb') as fi, zstd.open(dst, "wb", level=6) as fo:
        for line in fi:
            if not line.strip(): continue
            maxline = max(maxline, len(line)); n += 1
            pays.append(json.loads(line)['payoutMultiplier'])
            fo.write(line)
    shutil.copy(os.path.join(B, m['weights']), os.path.join(OUT, m['weights']))
    rows = [list(map(int, r)) for r in csv.reader(open(os.path.join(OUT, m['weights'])))]
    bad = sum(1 for r, p in zip(rows, pays) if r[2] != p)
    # read the compressed file back to prove it decodes
    with zstd.open(dst, 'rb') as f: back = sum(1 for l in f if l.strip())
    print(json.dumps({'mode': m['name'], 'rounds': n, 'rows': len(rows), 'readBack': back, 'payoutMismatches': bad,
                      'maxRoundBytes': maxline, 'under1MiB': maxline < 1 << 20, 'zstMB': round(os.path.getsize(dst) / 2**20, 1)}), flush=True)
shutil.copy(os.path.join(B, 'index.json'), os.path.join(OUT, 'index.json'))
missing = [f for m in idx['modes'] for f in (m['events'], m['weights']) if not os.path.exists(os.path.join(OUT, f))]
print('index.json modes', [m['name'] for m in idx['modes']], 'missing files:', missing)
