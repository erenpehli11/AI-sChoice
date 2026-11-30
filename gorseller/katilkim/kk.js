// KATİL KİM? · Vaka 1 — örnek kareler (noir)
const INK = '#120f0d', RED = '#d23a2c', GOLD = '#c9a24a', CREAM = '#efe6d2';
const S = (w = 5, c = INK) => `stroke="${c}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round"`;
const DEFS = `<defs>
<linearGradient id="wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1d2533"/><stop offset="1" stop-color="#0d1118"/></linearGradient>
<linearGradient id="floor" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a2618"/><stop offset="1" stop-color="#1a110b"/></linearGradient>
<radialGradient id="lamp" cx=".3" cy=".05" r=".8"><stop offset="0" stop-color="#ffd98a" stop-opacity=".55"/><stop offset=".45" stop-color="#ffb55a" stop-opacity=".12"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
<radialGradient id="spot" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffe2a0" stop-opacity=".45"/><stop offset="1" stop-color="#ffe2a0" stop-opacity="0"/></radialGradient>
<radialGradient id="vig" cx=".5" cy=".5" r=".75"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".75"/></radialGradient>
<radialGradient id="goldG" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#f4dc8e"/><stop offset=".5" stop-color="#c9a24a"/><stop offset="1" stop-color="#7a5a20"/></radialGradient>
<radialGradient id="face" cx=".45" cy=".4" r=".7"><stop offset="0" stop-color="#f6efe0"/><stop offset="1" stop-color="#d9ccb0"/></radialGradient>
<linearGradient id="wood" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7a4a2a"/><stop offset="1" stop-color="#4a2a16"/></linearGradient>
<linearGradient id="glass" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#cfe3ea" stop-opacity=".35"/><stop offset=".5" stop-color="#ffffff" stop-opacity=".15"/><stop offset="1" stop-color="#cfe3ea" stop-opacity=".4"/></linearGradient>
<linearGradient id="tea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c2521c"/><stop offset="1" stop-color="#7a2a0c"/></linearGradient>
<linearGradient id="skinA" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e9bf9a"/><stop offset="1" stop-color="#c99872"/></linearGradient>
<linearGradient id="skinB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d9a57c"/><stop offset="1" stop-color="#b47e58"/></linearGradient>
<linearGradient id="skinC" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e6c0a2"/><stop offset="1" stop-color="#c49a7c"/></linearGradient>
<pattern id="plaid" width="40" height="40" patternUnits="userSpaceOnUse"><rect width="40" height="40" fill="#7a2a24"/><rect x="0" y="14" width="40" height="8" fill="#3b1512" opacity=".7"/><rect x="14" y="0" width="8" height="40" fill="#3b1512" opacity=".7"/><rect x="0" y="30" width="40" height="2" fill="#e2c27a" opacity=".6"/></pattern>
<filter id="blur"><feGaussianBlur stdDeviation="6"/></filter>
<filter id="rough"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="5"/></filter>
<filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="2" stitchTiles="stitch"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .06 0"/></filter>
</defs>`;
const grain = () => `<rect width="1080" height="1920" filter="url(#grain)"/><rect width="1080" height="1920" fill="url(#vig)"/>`;
const T = (x, y, txt, o = {}) => `<text x="${x}" y="${y}" font-family="${o.ff || 'Oswald'}" font-weight="${o.fw || 700}" font-size="${o.fs || 60}" fill="${o.fill || CREAM}" text-anchor="${o.a || 'start'}" ${o.ls ? `letter-spacing="${o.ls}"` : ''} ${o.extra || ''}>${txt}</text>`;
function stamp(x, y, rot, txt, fs = 150) {
  const w = txt.length * fs * .5 + 70;
  return `<g transform="translate(${x} ${y}) rotate(${rot})" filter="url(#rough)"><rect x="${-w / 2}" y="${-fs * .78}" width="${w}" height="${fs * 1.08}" fill="none" stroke="${RED}" stroke-width="12" rx="10"/>${T(0, fs * .14, txt, { fs, fill: RED, a: 'middle', ls: 6 })}</g>`;
}
function sub(txt1, txt2) {
  let s = `<g font-family="Inter" font-weight="700" font-size="50" fill="#fff" text-anchor="middle" stroke="#000" stroke-width="10" paint-order="stroke">`;
  s += `<text x="540" y="${txt2 ? 1660 : 1700}">${txt1}</text>`; if (txt2) s += `<text x="540" y="1730">${txt2}</text>`;
  return s + `</g>`;
}
// ---------------- shop background ----------------
function shop() {
  let s = `<rect width="1080" height="1920" fill="url(#wall)"/>`;
  // shelves
  for (const [y, items] of [[330, 'c c v g c'], [610, 'v c c v c'], [890, 'c v c c v']]) {
    s += `<rect x="40" y="${y}" width="1000" height="22" fill="#2a1b12" ${S(4)}/>`;
    items.split(' ').forEach((k, i) => {
      const x = 120 + i * 200;
      if (k === 'c') s += `<circle cx="${x}" cy="${y - 70}" r="62" fill="#2c3240" ${S(5)}/><circle cx="${x}" cy="${y - 70}" r="46" fill="#4a4f58" opacity=".6"/><path d="M${x} ${y - 70} L${x} ${y - 104} M${x} ${y - 70} L${x + 22} ${y - 62}" ${S(5, '#1a1d22')}/><rect x="${x - 40}" y="${y - 12}" width="80" height="12" fill="#2a1b12"/>`;
      if (k === 'v') s += `<path d="M${x - 30} ${y} C${x - 60} ${y - 60} ${x - 20} ${y - 110} ${x - 18} ${y - 150} L${x + 18} ${y - 150} C${x + 20} ${y - 110} ${x + 60} ${y - 60} ${x + 30} ${y}Z" fill="#3a4250" ${S(5)}/><path d="M${x - 28} ${y - 70} Q${x} ${y - 60} ${x + 28} ${y - 70}" ${S(3, '#6b7480')} fill="none"/>`;
      if (k === 'g') s += `<rect x="${x - 50}" y="${y - 60}" width="100" height="60" fill="#3a2414" ${S(5)}/><path d="M${x} ${y - 60} L${x + 10} ${y - 110} C${x + 30} ${y - 190} ${x + 120} ${y - 200} ${x + 140} ${y - 150} C${x + 90} ${y - 140} ${x + 40} ${y - 110} ${x + 14} ${y - 60}" fill="#8a6a2c" ${S(5)}/>`;
    });
  }
  // floor
  s += `<path d="M0 1130 L1080 1130 L1080 1920 L0 1920Z" fill="url(#floor)"/>`;
  for (let i = -6; i <= 6; i++) s += `<path d="M${540 + i * 70} 1130 L${540 + i * 260} 1920" ${S(3, '#120a05')} opacity=".7"/>`;
  for (const y of [1210, 1320, 1470, 1680]) s += `<path d="M0 ${y} L1080 ${y}" ${S(2, '#120a05')} opacity=".5"/>`;
  s += `<rect x="0" y="1118" width="1080" height="16" fill="#1a110b"/>`;
  s += `<rect width="1080" height="1920" fill="url(#lamp)"/>`;
  return s;
}
function chairOnSide(x, y, r) {
  return `<g transform="translate(${x} ${y}) rotate(${r})">
  <rect x="-170" y="-20" width="340" height="40" rx="8" fill="url(#wood)" ${S(5)}/>
  <rect x="-160" y="-260" width="28" height="240" rx="6" fill="url(#wood)" ${S(5)}/><rect x="132" y="-260" width="28" height="240" rx="6" fill="url(#wood)" ${S(5)}/>
  <rect x="-160" y="20" width="28" height="200" rx="6" fill="url(#wood)" ${S(5)}/><rect x="132" y="20" width="28" height="200" rx="6" fill="url(#wood)" ${S(5)}/>
  <rect x="-150" y="-250" width="300" height="34" rx="6" fill="url(#wood)" ${S(5)}/><rect x="-150" y="-170" width="300" height="24" rx="6" fill="url(#wood)" ${S(4)}/>
  </g>`;
}
function watch(x, y, sc, cracked = true) {
  const hourA = (9 + 47 / 60) * 30 - 90, minA = 47 * 6 - 90;
  const hx = Math.cos(hourA * Math.PI / 180) * 70, hy = Math.sin(hourA * Math.PI / 180) * 70;
  const mx = Math.cos(minA * Math.PI / 180) * 108, my = Math.sin(minA * Math.PI / 180) * 108;
  let s = `<g transform="translate(${x} ${y}) scale(${sc})">`;
  s += `<ellipse cx="10" cy="150" rx="190" ry="34" fill="#000" opacity=".5" filter="url(#blur)"/>`;
  // chain
  s += `<path d="M0 -160 C40 -240 140 -250 210 -220 C280 -190 330 -120 380 -110" fill="none" stroke="${GOLD}" stroke-width="9" stroke-dasharray="14 8" stroke-linecap="round"/>`;
  // open lid (behind, tilted)
  s += `<g transform="translate(-150 -40) rotate(-28)"><ellipse cx="0" cy="0" rx="150" ry="140" fill="url(#goldG)" ${S(6)}/><ellipse cx="0" cy="0" rx="118" ry="108" fill="none" ${S(3, '#7a5a20')}/></g>`;
  // case
  s += `<circle cx="0" cy="0" r="160" fill="url(#goldG)" ${S(7)}/><rect x="-26" y="-196" width="52" height="40" rx="10" fill="url(#goldG)" ${S(6)}/><circle cx="0" cy="-206" r="20" fill="none" stroke="${GOLD}" stroke-width="9"/>`;
  s += `<circle cx="0" cy="0" r="132" fill="${CREAM}" ${S(5)}/>`;
  for (let i = 0; i < 12; i++) { const a = i * 30 * Math.PI / 180; s += `<path d="M${Math.sin(a) * 112} ${-Math.cos(a) * 112} L${Math.sin(a) * 124} ${-Math.cos(a) * 124}" ${S(i % 3 ? 4 : 8)}/>`; }
  s += `<path d="M0 0 L${hx} ${hy}" ${S(10)}/><path d="M0 0 L${mx} ${my}" ${S(6)}/><circle r="10" fill="${INK}"/>`;
  if (cracked) s += `<g ${S(3, '#ffffff')} fill="none" opacity=".85"><path d="M-40 -60 L10 -10 L70 -40 M10 -10 L30 60 L-10 110 M10 -10 L-80 30 L-110 20 M30 60 L90 80"/></g>`;
  s += `<path d="M-90 -90 A128 128 0 0 1 40 -126" fill="none" stroke="#fff" stroke-width="10" opacity=".35" stroke-linecap="round"/>`;
  return s + `</g>`;
}
// ---------------- FRAME 1: hook ----------------
function frame1() {
  let s = DEFS + shop();
  s += chairOnSide(330, 1290, -78);
  // chalk outline corner (shoulder/head only, from right edge)
  s += `<path d="M1090 1350 C980 1340 900 1380 860 1440 C830 1490 850 1550 900 1570 C930 1580 960 1560 990 1580 C1030 1610 1060 1640 1090 1650" fill="none" stroke="#f2efe6" stroke-width="9" stroke-dasharray="40 12" stroke-linecap="round" opacity=".85"/>`;
  s += `<ellipse cx="560" cy="1450" rx="380" ry="190" fill="url(#spot)"/>`;
  s += watch(560, 1440, 1.05);
  s += grain();
  s += T(540, 210, 'VAKA 1 · ANTİKACI', { fs: 40, ff: 'Inter', fw: 700, a: 'middle', ls: 10, fill: GOLD });
  s += stamp(540, 470, -6, 'KATİL KİM?', 160);
  s += T(540, 640, 'SAAT 21:47', { fs: 64, a: 'middle', ls: 8, fill: CREAM });
  s += sub('Saat 21:47. Antikacı Nazım Bey’in', 'saati durdu. Kalbi de.');
  return s;
}
// ---------------- portraits ----------------
function eyes(x, tired = 0, lidCol = '#c99872') {
  let s = '';
  for (const ex of [-38, 38]) {
    s += `<path d="M${ex - 22} 0 Q${ex} -14 ${ex + 22} 0 Q${ex} 12 ${ex - 22} 0Z" fill="#f6f1e6" ${S(3)}/><circle cx="${ex + 2}" cy="0" r="8" fill="#3a2a1e"/><circle cx="${ex + 2}" cy="0" r="3.5" fill="#000"/><circle cx="${ex + 5}" cy="-3" r="2.4" fill="#fff"/>`;
    s += `<path d="M${ex - 24} -2 Q${ex} -16 ${ex + 24} -2" fill="none" ${S(5)}/>`;
    if (tired) s += `<path d="M${ex - 18} 14 Q${ex} 22 ${ex + 18} 14" fill="none" ${S(2.5, '#6a4a36')} opacity=".8"/>`;
  }
  return s;
}
function selin() {
  let s = '';
  s += `<path d="M-150 260 C-160 120 -120 80 -70 70 L70 70 C120 80 160 120 150 260Z" fill="#c8b48e" ${S(5)}/><path d="M-70 70 L-20 190 L-50 260 M70 70 L20 190 L50 260" fill="none" ${S(4, '#7a6a4c')}/><path d="M-30 70 L0 130 L30 70" fill="#2a2a30" ${S(4)}/>`;
  s += `<path d="M-120 -60 C-150 60 -130 170 -100 210 L-60 120 Z M120 -60 C150 60 130 170 100 210 L60 120Z" fill="#1c1410" ${S(5)}/>`;
  s += `<path d="M-30 30 L-30 80 Q0 96 30 80 L30 30Z" fill="url(#skinA)" ${S(4)}/>`;
  s += `<path d="M0 -130 C70 -130 92 -70 90 -10 C88 50 50 90 0 100 C-50 90 -88 50 -90 -10 C-92 -70 -70 -130 0 -130Z" fill="url(#skinA)" ${S(5)}/>`;
  s += `<circle cx="-92" cy="18" r="7" fill="${GOLD}" ${S(2)}/><circle cx="92" cy="18" r="7" fill="${GOLD}" ${S(2)}/>`;
  s += `<path d="M-96 -20 C-110 -120 -40 -160 10 -150 C80 -146 112 -100 98 -20 C80 -70 40 -100 -10 -96 C-50 -94 -80 -70 -96 -20Z" fill="#1c1410" ${S(5)}/>`;
  s += `<path d="M-60 -38 Q-38 -48 -16 -40 M60 -38 Q38 -48 16 -40" fill="none" ${S(6, '#1c1410')}/>`;
  s += `<g transform="translate(0 -10)">${eyes(0)}</g>`;
  s += `<path d="M2 0 C6 24 12 34 6 40 C2 44 -6 42 -10 38" fill="none" ${S(4)}/><path d="M-26 64 Q0 58 26 64 Q0 74 -26 64Z" fill="#9a3a36" ${S(3)}/>`;
  return s;
}
function riza() {
  let s = '';
  s += `<path d="M-150 260 C-160 120 -120 80 -70 70 L70 70 C120 80 160 120 150 260Z" fill="#5c6670" ${S(5)}/>`;
  s += `<path d="M-90 260 L-80 120 L-40 80 M90 260 L80 120 L40 80" fill="none" ${S(10, '#2c2a24')}/><rect x="-80" y="150" width="160" height="110" fill="#8a6a4a" ${S(5)}/>`;
  s += `<path d="M-32 30 L-32 80 Q0 98 32 80 L32 30Z" fill="url(#skinB)" ${S(4)}/>`;
  s += `<ellipse cx="-90" cy="0" rx="14" ry="24" fill="url(#skinB)" ${S(4)}/><ellipse cx="90" cy="0" rx="14" ry="24" fill="url(#skinB)" ${S(4)}/>`;
  s += `<path d="M0 -125 C70 -125 92 -70 90 -10 C88 50 50 92 0 102 C-50 92 -88 50 -90 -10 C-92 -70 -70 -125 0 -125Z" fill="url(#skinB)" ${S(5)}/>`;
  s += `<path d="M-92 -30 C-100 -110 -50 -140 0 -140 C60 -140 100 -110 92 -30 C80 -70 60 -86 0 -88 C-50 -86 -80 -70 -92 -30Z" fill="#221a14" ${S(5)}/>`;
  s += `<path d="M-62 -36 L-16 -32 M62 -36 L16 -32" fill="none" ${S(7, '#221a14')}/>`;
  s += `<g transform="translate(0 -8)">${eyes(0, 1)}</g>`;
  s += `<path d="M2 0 C6 26 14 36 8 42 C2 46 -8 44 -12 40" fill="none" ${S(4)}/><path d="M-24 70 Q0 64 24 72" fill="none" ${S(5)}/>`;
  s += `<path d="M-60 40 l-6 30 M-50 46 l-3 26" fill="none" ${S(2, '#6a4a36')} opacity=".5"/>`;
  return s;
}
function ferhat() {
  let s = '';
  s += `<path d="M-150 260 C-160 120 -120 80 -70 70 L70 70 C120 80 160 120 150 260Z" fill="#3a3f48" ${S(5)}/>`;
  s += `<path d="M-110 90 C-60 130 60 130 110 90 L120 150 C60 190 -60 190 -120 150Z" fill="url(#plaid)" ${S(5)}/><path d="M40 150 L60 260 L100 250 L80 140Z" fill="url(#plaid)" ${S(5)}/>`;
  s += `<path d="M-30 30 L-30 80 Q0 96 30 80 L30 30Z" fill="url(#skinC)" ${S(4)}/>`;
  s += `<ellipse cx="-92" cy="0" rx="14" ry="24" fill="url(#skinC)" ${S(4)}/><ellipse cx="92" cy="0" rx="14" ry="24" fill="url(#skinC)" ${S(4)}/>`;
  s += `<path d="M0 -125 C72 -125 92 -70 90 -10 C88 50 50 92 0 102 C-50 92 -88 50 -90 -10 C-92 -70 -72 -125 0 -125Z" fill="url(#skinC)" ${S(5)}/>`;
  s += `<path d="M-86 10 C-80 80 -40 116 0 120 C40 116 80 80 86 10 C70 50 40 60 0 60 C-40 60 -70 50 -86 10Z" fill="#b9b4aa" ${S(5)}/>`;
  s += `<path d="M-30 58 Q0 50 30 58" fill="none" ${S(5)}/>`;
  s += `<path d="M-92 -40 C-96 -110 -50 -138 0 -136 C50 -138 96 -110 92 -40 C84 -76 60 -92 30 -96 C10 -80 -10 -80 -30 -96 C-60 -92 -84 -76 -92 -40Z" fill="#a9a49a" ${S(5)}/>`;
  s += `<path d="M-62 -42 Q-40 -50 -18 -44 M62 -42 Q40 -50 18 -44" fill="none" ${S(6, '#6a665e')}/>`;
  s += `<g transform="translate(0 -12)">${eyes(0)}</g>`;
  s += `<g fill="none" ${S(5)}><circle cx="-38" cy="-12" r="30"/><circle cx="38" cy="-12" r="30"/><path d="M-8 -14 Q0 -20 8 -14 M-68 -16 L-90 -24 M68 -16 L90 -24"/></g>`;
  s += `<path d="M2 -2 C6 24 14 34 8 40 C2 44 -8 42 -12 38" fill="none" ${S(4)}/>`;
  return s;
}
function dog() {
  return `<g><ellipse cx="0" cy="40" rx="70" ry="46" fill="#f2efe8" ${S(5)}/><circle cx="0" cy="-20" r="46" fill="#f2efe8" ${S(5)}/>
  <path d="M-40 -40 C-70 -40 -70 10 -46 10Z M40 -40 C70 -40 70 10 46 10Z" fill="#e2ddd2" ${S(4)}/>
  <circle cx="-16" cy="-24" r="6" fill="${INK}"/><circle cx="16" cy="-24" r="6" fill="${INK}"/><ellipse cx="0" cy="-6" rx="10" ry="7" fill="${INK}"/><path d="M-10 6 Q0 14 10 6" fill="none" ${S(3)}/></g>`;
}
function card(y, rot, n, name, age, rel, motive, portrait, extra = '') {
  let s = `<g transform="translate(540 ${y}) rotate(${rot})">`;
  s += `<rect x="-470" y="-215" width="940" height="430" rx="12" fill="#000" opacity=".45" transform="translate(10 14)" filter="url(#blur)"/>`;
  s += `<rect x="-470" y="-215" width="940" height="430" rx="12" fill="${CREAM}" ${S(5)}/>`;
  s += `<clipPath id="pc${n}"><rect x="-440" y="-185" width="340" height="370" rx="6"/></clipPath><rect x="-440" y="-185" width="340" height="370" rx="6" fill="#26303e"/>`;
  s += `<g clip-path="url(#pc${n})"><rect x="-440" y="-185" width="340" height="370" fill="url(#spot)" opacity=".6"/><g transform="translate(-270 -20) scale(.95)">${portrait}</g>${extra}</g><rect x="-440" y="-185" width="340" height="370" rx="6" fill="none" ${S(5)}/>`;
  s += `<rect x="-330" y="-232" width="120" height="40" fill="#e8d9a8" opacity=".85" transform="rotate(-6 -270 -212)"/>`;
  s += T(-60, -110, `${n}`, { fs: 90, fill: RED });
  s += T(10, -110, name, { fs: 76, fill: INK });
  s += T(-60, -40, `${age} · ${rel}`, { fs: 36, ff: 'Inter', fw: 600, fill: '#4a4238' });
  s += `<rect x="-60" y="10" width="500" height="4" fill="${INK}" opacity=".2"/>`;
  s += T(-60, 70, 'SEBEP', { fs: 30, ff: 'Inter', fw: 800, fill: RED, ls: 6 });
  motive.forEach((m, i) => s += T(-60, 122 + i * 46, m, { fs: 38, ff: 'Inter', fw: 700, fill: INK }));
  return s + `</g>`;
}
// ---------------- FRAME 2: suspects ----------------
function frame2() {
  let s = DEFS + `<rect width="1080" height="1920" fill="#0e1117"/>`;
  s += `<rect width="1080" height="1920" fill="url(#lamp)" opacity=".5"/>`;
  s += T(540, 190, 'ŞÜPHELİLER', { fs: 96, a: 'middle', ls: 14, fill: CREAM });
  s += `<rect x="390" y="218" width="300" height="8" fill="${RED}"/>`;
  s += card(500, -2, 1, 'SELİN', '29', 'Yeğeni', ['Tek mirasçısı.'], selin());
  s += card(950, 1.5, 2, 'RIZA', '22', 'Çırağı', ['O sabah işten', 'kovuldu.'], riza());
  s += card(1400, -1.5, 3, 'DR. FERHAT', '58', 'Komşusu, koleksiyoncu', ['Cep saatini almak', 'istiyordu. Satmadı.'], ferhat(), `<g transform="translate(-160 130) scale(.62)">${dog()}</g>`);
  s += grain();
  s += sub('Üç kişi. Üçünün de bir sebebi var.');
  return s;
}
// ---------------- FRAME 3: clue 1 ----------------
function teaGlass(x, y, fill, spoon) {
  let s = `<g transform="translate(${x} ${y})">`;
  s += `<ellipse cx="0" cy="210" rx="120" ry="26" fill="#d8d2c4" ${S(5)}/><ellipse cx="0" cy="206" rx="80" ry="15" fill="#b8b2a4"/>`;
  const body = `M-70 -150 C-80 -70 -36 -20 -36 40 C-36 110 -78 150 -66 196 L66 196 C78 150 36 110 36 40 C36 -20 80 -70 70 -150Z`;
  if (fill > 0) { const ty = 196 - 346 * fill; s += `<clipPath id="g${x}"><path d="${body}"/></clipPath><rect x="-90" y="${ty}" width="180" height="${210 - ty}" fill="url(#tea)" clip-path="url(#g${x})"/><ellipse cx="0" cy="${ty}" rx="${ty < 40 ? 50 : 40}" ry="6" fill="#e0773a" opacity=".7"/>`; }
  if (spoon) { s += `<path d="M30 180 L90 -230" ${S(12, '#9aa0a6')}/><path d="M30 180 L90 -230" ${S(5, '#d6dbe0')}/>`; for (let i = 0; i < 14; i++) s += `<rect x="${-40 + (i * 37) % 80}" y="${172 + (i * 13) % 20}" width="9" height="9" fill="#fff" transform="rotate(${i * 23} ${-36 + (i * 37) % 80} ${176 + (i * 13) % 20})" ${S(1.5, '#8a8478')}/>`; }
  s += `<path d="${body}" fill="url(#glass)" ${S(6)}/><path d="M-50 -130 C-58 -80 -24 -30 -22 30" fill="none" stroke="#fff" stroke-width="6" opacity=".5" stroke-linecap="round"/>`;
  return s + `</g>`;
}
function frame3() {
  let s = DEFS + `<rect width="1080" height="1920" fill="#14100c"/>`;
  s += `<rect x="0" y="0" width="1080" height="1060" fill="url(#wall)"/><rect x="0" y="1040" width="1080" height="880" fill="url(#wood)"/>`;
  for (let i = 0; i < 9; i++) s += `<path d="M0 ${1080 + i * 95} C300 ${1070 + i * 95} 700 ${1100 + i * 95} 1080 ${1085 + i * 95}" fill="none" ${S(3, '#3a2010')} opacity=".6"/>`;
  s += `<rect x="0" y="1030" width="1080" height="24" fill="#2a170c"/>`;
  s += `<rect width="1080" height="1920" fill="url(#lamp)"/>`;
  s += `<ellipse cx="540" cy="1400" rx="520" ry="300" fill="url(#spot)"/>`;
  s += teaGlass(330, 1180, 0, false);
  s += teaGlass(720, 1180, .5, true);
  // labels
  s += T(330, 1500, 'NAZIM BEY', { fs: 36, ff: 'Inter', fw: 800, a: 'middle', ls: 4, fill: CREAM });
  s += T(720, 1500, 'MİSAFİR', { fs: 36, ff: 'Inter', fw: 800, a: 'middle', ls: 4, fill: CREAM });
  // inset: stool with dog hair
  s += `<g transform="translate(790 560)"><circle r="230" fill="#0b0d12" ${S(8, CREAM)}/><clipPath id="ins"><circle r="222"/></clipPath><g clip-path="url(#ins)">`;
  s += `<rect x="-240" y="-240" width="480" height="480" fill="#5a2a22"/><ellipse cx="0" cy="0" rx="210" ry="180" fill="#7a3a2c" ${S(6)}/><ellipse cx="0" cy="-10" rx="170" ry="140" fill="#8a4434"/>`;
  for (let i = 0; i < 26; i++) { const a = i * 2.39, r = 30 + (i * 37) % 120, x = Math.cos(a) * r, y = Math.sin(a) * r * .8; s += `<path d="M${x} ${y} q${10 + i % 5 * 4} ${-6 + i % 3 * 6} ${20 + i % 4 * 6} ${2 - i % 2 * 8}" fill="none" stroke="#f4f1ea" stroke-width="3.5" stroke-linecap="round"/>`; }
  s += `</g></g>`;
  s += `<path d="M640 760 L520 1010" ${S(4, CREAM)} stroke-dasharray="14 10"/>`;
  s += T(790, 860, 'MİSAFİR TABURESİ', { fs: 30, ff: 'Inter', fw: 800, a: 'middle', ls: 4, fill: CREAM });
  // banner
  s += `<rect x="0" y="120" width="1080" height="110" fill="${RED}"/>` + T(540, 198, 'İPUCU 1 / 3 · OLAY YERİ', { fs: 62, a: 'middle', ls: 6, fill: '#fff' });
  s += grain();
  s += sub('Nazım Bey katilini içeri kendisi almış.', 'Hatta ona çay koymuş.');
  return s;
}
window.FRAMES = [frame1, frame2, frame3];
window.renderK = i => { document.getElementById('svg').innerHTML = FRAMES[i](); };
