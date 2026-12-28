// Grafiche stile GeoGlobeTales disegnate sopra la mappa di mapcast.
// Gli elementi sono dichiarati nello storyboard (vedi STILE.md); i tempi sono secondi del video intero.
window.G = (() => {
  const clamp01 = (v) => Math.max(0, Math.min(1, v));
  const eo = (t) => 1 - (1 - t) ** 3;
  const back = (t) => 1 + 2.4 * (t - 1) ** 3 + 1.4 * (t - 1) ** 2;
  const C = { dark: '#1d1d1d', red: '#C62828', blue: '#2F6FDB', green: '#2FA65A', orange: '#E8833A', yellow: '#FFD23F' };
  const col = (c) => C[c] || c || C.dark;

  // visibilità con entrata e uscita
  function vis(g, e) {
    if (e.nofade) return e.t1 == null || g < e.t1 ? 1 : 0; // pezzi di un movimento: niente dissolvenza
    const a = clamp01((g - e.t) / 0.28);
    const b = e.t1 == null ? 1 : e.hold ? (g < e.t1 ? 1 : 0) : clamp01((e.t1 - g) / 0.22); // hold: continua nella parte dopo, niente uscita
    return Math.min(a, b);
  }

  function box(ctx, text, x, y, p, { color = 'dark', size = 60 } = {}) {
    const s = back(p);
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.globalAlpha = clamp01(p * 2);
    ctx.font = `800 ${size}px Montserrat`;
    const w = ctx.measureText(text).width + size * 0.5, h = size * 1.18;
    ctx.fillStyle = col(color); ctx.strokeStyle = '#fff'; ctx.lineWidth = size * 0.07;
    ctx.beginPath(); ctx.roundRect(-w / 2, -h / 2, w, h, size * 0.16); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(text, 0, size * 0.04);
    ctx.restore();
  }
  function title(ctx, text, x, y, p, { size = 120, color = '#fff' } = {}) {
    ctx.save(); ctx.globalAlpha = clamp01(p); ctx.font = `800 ${size}px Montserrat`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.shadowColor = 'rgba(0,0,0,0.55)'; ctx.shadowBlur = 24; ctx.shadowOffsetY = 6; ctx.fillStyle = color;
    const s = 0.85 + 0.15 * back(clamp01(p)); ctx.translate(x, y); ctx.scale(s, s); ctx.fillText(text, 0, 0); ctx.restore();
  }
  function name(ctx, text, x, y, p, { size = 46, font = 'Montserrat', weight = 800, italic = false, color = '#fff' } = {}) {
    ctx.save(); ctx.globalAlpha = p; ctx.font = `${italic ? 'italic ' : ''}${weight} ${size}px ${font}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.shadowColor = 'rgba(0,0,0,0.85)'; ctx.shadowBlur = 10; ctx.fillStyle = color; ctx.fillText(text, x, y + (1 - eo(p)) * 18); ctx.restore();
  }
  function pin(ctx, x, y, p, g, e) {
    const r = e.r || 30, s = back(p) * r, icon = e.icon || 'dot', color = col(e.color || 'red');
    ctx.save();
    if (e.pulse) for (let i = 0; i < 2; i++) {
      const q = (((g - e.t) * 0.8 + i * 0.5) % 1);
      ctx.globalAlpha = (1 - q) * 0.8 * p; ctx.strokeStyle = C.yellow; ctx.lineWidth = 4;
      ctx.beginPath(); ctx.arc(x, y, s * (1.2 + q * 2.2), 0, Math.PI * 2); ctx.stroke();
    }
    ctx.globalAlpha = clamp01(p * 2);
    ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(x, y, s * 1.08, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = color; ctx.beginPath(); ctx.arc(x, y, s, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#fff';
    if (icon === 'volcano') {
      ctx.beginPath(); ctx.moveTo(x - s * 0.62, y + s * 0.45); ctx.lineTo(x - s * 0.18, y - s * 0.28); ctx.lineTo(x + s * 0.18, y - s * 0.28); ctx.lineTo(x + s * 0.62, y + s * 0.45); ctx.closePath(); ctx.fill();
      ctx.fillStyle = C.yellow; ctx.beginPath(); ctx.moveTo(x, y - s * 0.72); ctx.quadraticCurveTo(x + s * 0.2, y - s * 0.45, x, y - s * 0.32); ctx.quadraticCurveTo(x - s * 0.2, y - s * 0.45, x, y - s * 0.72); ctx.fill();
    } else if (icon === 'city') {
      ctx.fillRect(x - s * 0.5, y - s * 0.1, s * 0.3, s * 0.55); ctx.fillRect(x - s * 0.15, y - s * 0.5, s * 0.3, s * 0.95); ctx.fillRect(x + s * 0.2, y - s * 0.25, s * 0.3, s * 0.7);
    } else if (icon === 'mountain') {
      ctx.beginPath(); ctx.moveTo(x - s * 0.65, y + s * 0.45); ctx.lineTo(x - s * 0.1, y - s * 0.45); ctx.lineTo(x + s * 0.2, y); ctx.lineTo(x + s * 0.35, y - s * 0.2); ctx.lineTo(x + s * 0.65, y + s * 0.45); ctx.closePath(); ctx.fill();
    } else { ctx.beginPath(); ctx.arc(x, y, s * 0.35, 0, Math.PI * 2); ctx.fill(); }
    ctx.restore();
  }
  function line(ctx, a, b, q, { color = C.yellow, width = 6, dash = [18, 12] } = {}) {
    const x = a[0] + (b[0] - a[0]) * q, y = a[1] + (b[1] - a[1]) * q;
    ctx.save(); ctx.strokeStyle = color; ctx.lineWidth = width; ctx.lineCap = 'round'; ctx.setLineDash(dash);
    ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 8;
    ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(x, y); ctx.stroke(); ctx.restore();
  }
  function ellipseKm(ctx, c, k, e, q, p) {
    ctx.save(); ctx.translate(c[0], c[1]); ctx.rotate(((e.rot || 0) * Math.PI) / 180);
    const rx = (e.wid_km / 2) * k, ry = (e.len_km / 2) * k;
    ctx.globalAlpha = q * p; ctx.fillStyle = 'rgba(255,210,63,0.28)'; ctx.beginPath(); ctx.ellipse(0, 0, rx, ry, 0, 0, Math.PI * 2); ctx.fill();
    ctx.globalAlpha = p; ctx.strokeStyle = C.yellow; ctx.lineWidth = 6; ctx.shadowColor = 'rgba(0,0,0,0.6)'; ctx.shadowBlur = 8;
    ctx.beginPath(); ctx.ellipse(0, 0, rx, ry, 0, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * q); ctx.stroke(); ctx.restore();
  }
  function lens(ctx, x, y, r, label, p, g, side) {
    const q = eo(p);
    ctx.save(); ctx.globalAlpha = p;
    ctx.fillStyle = 'rgba(255,255,255,0.10)'; ctx.beginPath(); ctx.arc(x, y, r * q, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = '#fff'; ctx.lineWidth = 4; ctx.setLineDash([12, 10]); ctx.lineDashOffset = -g * 20;
    ctx.beginPath(); ctx.arc(x, y, r * q, 0, Math.PI * 2); ctx.stroke(); ctx.setLineDash([]);
    if (label) {
      const lx = x + side * (r + 40), ly = y - r - 30;
      ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(lx - side * 10, ly + 30); ctx.quadraticCurveTo(x + side * r * 0.95, y - r * 0.9, x + side * r * 0.62, y - r * 0.62); ctx.stroke();
      ctx.font = 'italic 700 56px Montserrat'; ctx.textAlign = side > 0 ? 'left' : 'right'; ctx.textBaseline = 'middle';
      ctx.shadowColor = 'rgba(0,0,0,0.7)'; ctx.shadowBlur = 12; ctx.fillStyle = '#fff'; ctx.fillText(label, lx, ly);
    }
    ctx.restore();
  }
  function flag(ctx, img, x, y, w, rot, p) {
    if (!img) return;
    const s = back(p), h = w * (img.height / img.width);
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); ctx.globalAlpha = clamp01(p * 2);
    ctx.shadowColor = 'rgba(0,0,0,0.5)'; ctx.shadowBlur = 14; ctx.shadowOffsetY = 6;
    ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.roundRect(-w / 2 - 8, -h / 2 - 8, w + 16, h + 16, 10); ctx.fill(); ctx.shadowColor = 'transparent';
    ctx.drawImage(img, -w / 2, -h / 2, w, h); ctx.restore();
  }
  function sonar(ctx, x, y, g, t0, p, maxR = 330) {
    ctx.save();
    for (let i = 0; i < 3; i++) {
      const q = (((g - t0) * 0.7 + i / 3) % 1);
      ctx.globalAlpha = (1 - q) * 0.9 * p; ctx.strokeStyle = '#7FD8FF'; ctx.lineWidth = 5;
      ctx.beginPath(); ctx.arc(x, y, 30 + q * maxR, 0, Math.PI * 2); ctx.stroke();
    }
    ctx.restore();
  }

  // Disegna tutti gli elementi attivi al secondo g del video.
  function draw(els, g, env) {
    const { ctx, at, kmPx, W, H, flat } = env;
    const pos = (e, key = 'at') => {
      if (e.xy && key === 'at') return [e.xy[0], e.xy[1]];
      const v = e[key]; if (!v) return null;
      if (!flat && !e.xy) return null; // sul globo solo elementi a coordinate schermo
      const p = at(v); return [p[0] + (key === 'at' ? e.dx || 0 : 0), p[1] + (key === 'at' ? e.dy || 0 : 0)];
    };
    for (const e of els) {
      if (g < e.t || (e.t1 != null && g > e.t1 + 0.25)) continue;
      const p = vis(g, e); if (p <= 0) continue;
      const P = pos(e);
      switch (e.k) {
        case 'title': title(ctx, e.text, (e.xy || [W / 2, 0])[0], e.y ?? (e.xy ? e.xy[1] : 400), p, { size: e.size || 120, color: e.color }); break;
        case 'box': if (P) box(ctx, e.text, P[0], P[1], p, { color: e.color, size: e.size || 60 }); break;
        case 'name': if (P) name(ctx, e.text, P[0], P[1], p, { size: e.size || 46, italic: e.italic, font: e.font || 'Montserrat', color: e.color }); break;
        case 'pin': if (P) pin(ctx, P[0], P[1], p, g, e); break;
        case 'lens': if (P) lens(ctx, P[0], P[1], e.r || 95, e.label, p, g, e.side || 1); break;
        case 'flag': if (P) flag(ctx, (window.FLAGS || {})[e.code], P[0], P[1], e.w || 120, e.rot ?? -0.18, p); break;
        case 'sonar': if (P) sonar(ctx, P[0], P[1], g, e.t, p, e.r || 330); break;
        case 'dim': ctx.save(); ctx.globalAlpha = (e.a ?? 0.5) * p; ctx.fillStyle = '#04101e'; ctx.fillRect(0, 0, W, H); ctx.restore(); break;
        case 'line': {
          const A = pos(e, 'from'), B = pos(e, 'to'); if (!A || !B) break;
          const q = eo(clamp01((g - e.t) / (e.dur || 0.7))); ctx.save(); ctx.globalAlpha = p; line(ctx, A, B, q); ctx.restore();
          if (e.label && g >= (e.label_t ?? e.t + 0.1)) box(ctx, e.label, (A[0] + B[0]) / 2 + (e.ldx || 0), (A[1] + B[1]) / 2 + (e.ldy || 0), Math.min(p, clamp01((g - (e.label_t ?? e.t + 0.1)) / 0.28)), { size: e.size || 48 });
          break;
        }
        case 'path': { // fiume o percorso vero: pts [[lon,lat],...] disegnato man mano in dur secondi
          if (!flat || !e.pts) break;
          if (e.nofade) e.dur = 1e-6, e.t -= e.t0 ? 0 : (e.t0 = 1e-3); const q = eo(clamp01((g - e.t) / (e.dur || 2.5))); const P2 = e.pts.map(v => at(v));
          let L = 0; const seg = []; for (let i = 1; i < P2.length; i++) { const d = Math.hypot(P2[i][0] - P2[i - 1][0], P2[i][1] - P2[i - 1][1]); seg.push(d); L += d; }
          let rest = L * q; ctx.save(); ctx.globalAlpha = p; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
          for (const [w, col, bl] of [[(e.width || 9) + 6, 'rgba(0,20,40,0.55)', 10], [e.width || 9, e.color || '#4fd2ff', 0]]) {
            ctx.strokeStyle = col; ctx.lineWidth = w; ctx.shadowColor = 'rgba(0,0,0,0.5)'; ctx.shadowBlur = bl;
            ctx.beginPath(); ctx.moveTo(P2[0][0], P2[0][1]); let r = rest;
            for (let i = 1; i < P2.length && r > 0; i++) { const f = Math.min(1, r / (seg[i - 1] || 1)); ctx.lineTo(P2[i - 1][0] + (P2[i][0] - P2[i - 1][0]) * f, P2[i - 1][1] + (P2[i][1] - P2[i - 1][1]) * f); r -= seg[i - 1]; }
            ctx.stroke();
          }
          if (e.fill) { // contorno chiuso (regione, isola): si riempie quando la linea è completa
            ctx.globalAlpha = p * (e.fill_a ?? 0.45) * clamp01((g - e.t) / (e.dur || 2.5) * 1.6 - 0.6); ctx.fillStyle = e.fill;
            ctx.beginPath(); P2.forEach((v, i) => (i ? ctx.lineTo(v[0], v[1]) : ctx.moveTo(v[0], v[1]))); ctx.closePath(); ctx.fill();
          }
          ctx.restore(); break;
        }
        case 'ellipse': if (P && flat) ellipseKm(ctx, P, kmPx((e.at || [0, 0])[1]), e, eo(clamp01((g - e.t) / (e.dur || 1.4))), p); break;
        case 'ink': { // testo su mappa antica
          ctx.save(); ctx.globalAlpha = p; ctx.font = `${e.weight || 700} ${e.size || 64}px "Times New Roman", serif`; ctx.textAlign = 'center'; ctx.fillStyle = e.color || '#2b2218';
          const [x, y] = P || [W / 2, 400]; String(e.text).split('\n').forEach((l, i) => ctx.fillText(l, x, y + i * (e.size || 64) * 1.1)); ctx.restore(); break;
        }
        case 'glow': if (P) { ctx.save(); ctx.globalAlpha = p; ctx.shadowColor = 'rgba(255,140,40,0.9)'; ctx.shadowBlur = 30; ctx.fillStyle = '#ffb347'; ctx.beginPath(); ctx.arc(P[0], P[1], 14 + Math.sin(g * 6) * 3, 0, Math.PI * 2); ctx.fill(); ctx.restore(); } break;
      }
    }
  }
  return { draw, clamp01, eo, back };
})();
