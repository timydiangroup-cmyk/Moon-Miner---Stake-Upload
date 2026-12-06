// Quick simulation: RTP, hit rate, bonus and max-win rates and book size per mode.
//   node sim12.js [rounds] [mode ...]
require('./mm12-math.js'); const M = globalThis.MoonMiner12;
if (process.env.TUNE) { const t = JSON.parse(process.env.TUNE); for (const k in t) M.TUNE[k] = (typeof t[k] === 'object' && !Array.isArray(t[k])) ? Object.assign(M.TUNE[k], t[k]) : t[k]; }
const N = Number(process.argv[2] || 20000), modes = process.argv.slice(3).length ? process.argv.slice(3) : Object.keys(M.MODES);
for (const mode of modes) {
  const rng = M.seeded(777), cost = M.MODES[mode].cost * 100; let core = 0, tot = 0, hits = 0, bonus = 0, max = 0, bytes = 0, maxB = 0, top = 0, sq = 0;
  const n = M.MODES[mode].buy ? Math.max(2000, N / 10) : N; const t0 = Date.now();
  for (let i = 0; i < n; i++) {
    const b = M.playBook(rng, mode); const p = b.payoutMultiplier; tot += p; sq += (p / cost) ** 2; if (p > 0) hits++;
    if (b.events.some(e => e.type === 'freeSpinStart')) bonus++; if (b.events.some(e => e.type === 'freeSpinStart' && e.kind === 'core')) core++; if (p >= M.MAX_WIN) max++; if (p > top) top = p;
    const L = JSON.stringify(b.events).length; bytes += L; if (L > maxB) maxB = L;
  }
  const rtp = tot / n / cost, sd = Math.sqrt(sq / n - rtp * rtp);
  console.log(`${mode.padEnd(9)} n=${n} RTP ${(rtp * 100).toFixed(2)}%  hit ${(hits / n * 100).toFixed(1)}%  bonus 1/${bonus ? Math.round(n / bonus) : '-'} core 1/${core ? Math.round(n / core) : '-'}  max ${max}  top ${top / 100}x  sd ${sd.toFixed(1)}  avgKB ${(bytes / n / 1024).toFixed(1)} maxKB ${(maxB / 1024).toFixed(0)}  ${((Date.now() - t0) / 1000).toFixed(1)}s`);
}
