// Walks the rendered poster and returns SVG markup with live <text>, boxes as <rect>/<line>.
(rootSel) => {
  const root = document.querySelector(rootSel);
  const R = root.getBoundingClientRect();
  const ox = R.left, oy = R.top;
  const out = [];
  const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  const num = (v) => Math.round(v * 100) / 100;
  const color = (c) => {
    const m = c.match(/rgba?\(([^)]+)\)/);
    if (!m) return null;
    const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number);
    const a = p.length > 3 ? p[3] : 1;
    if (a === 0) return null;
    const hex = '#' + p.slice(0, 3).map((v) => Math.round(v).toString(16).padStart(2, '0')).join('');
    return a < 1 ? `${hex}" fill-opacity="${a}` : hex;
  };
  const strokeColor = (c) => { const v = color(c); return v ? v.replace('fill-opacity', 'stroke-opacity') : null; };
  const family = (cs) => {
    const f = cs.fontFamily.split(',')[0].trim().replace(/["']/g, '');
    if (/^KaTeX_/.test(f)) return `'${f}', serif`;
    return /Mono|monospace/i.test(f) ? "'IBM Plex Mono', monospace" : "'IBM Plex Sans', sans-serif";
  };
  // baseline position as a fraction of the glyph box height, measured per font
  const ratioCache = {};
  const baseRatio = (cs) => {
    const key = cs.fontFamily + '|' + cs.fontWeight + '|' + cs.fontStyle;
    if (key in ratioCache) return ratioCache[key];
    const s = document.createElement('span');
    s.style.cssText = `position:absolute;left:0;top:0;white-space:nowrap;line-height:normal;font-size:100px;font-family:${cs.fontFamily};font-weight:${cs.fontWeight};font-style:${cs.fontStyle}`;
    s.textContent = 'x';
    const probe = document.createElement('span');
    probe.style.cssText = 'display:inline-block;width:0;height:0;vertical-align:baseline';
    s.appendChild(probe);
    document.body.appendChild(s);
    const rg = document.createRange(); rg.selectNodeContents(s.firstChild);
    const rr = rg.getBoundingClientRect();
    const v = (probe.getBoundingClientRect().bottom - rr.top) / rr.height;
    s.remove();
    return (ratioCache[key] = v);
  };
  const dash = (style, w) => style === 'dashed' ? ` stroke-dasharray="${num(w * 3)} ${num(w * 3)}"` : style === 'dotted' ? ` stroke-dasharray="${num(w)} ${num(w)}"` : '';

  function box(el, cs, r) {
    const x = r.left - ox, y = r.top - oy, w = r.width, h = r.height;
    if (w <= 0 || h <= 0) return;
    const rad = Math.min(parseFloat(cs.borderTopLeftRadius) || 0, w / 2, h / 2);
    const bg = color(cs.backgroundColor);
    if (bg) out.push(`<rect x="${num(x)}" y="${num(y)}" width="${num(w)}" height="${num(h)}"${rad ? ` rx="${num(rad)}"` : ''} fill="${bg}"/>`);
    const sides = ['Top', 'Right', 'Bottom', 'Left'].map((s) => ({
      s, w: parseFloat(cs[`border${s}Width`]) || 0, st: cs[`border${s}Style`], c: cs[`border${s}Color`] }));
    const vis = sides.filter((b) => b.w > 0 && b.st !== 'none' && strokeColor(b.c));
    if (!vis.length) return;
    const same = vis.length === 4 && vis.every((b) => b.w === vis[0].w && b.st === vis[0].st && b.c === vis[0].c);
    if (same) {
      const bw = vis[0].w;
      out.push(`<rect x="${num(x + bw / 2)}" y="${num(y + bw / 2)}" width="${num(w - bw)}" height="${num(h - bw)}"${rad ? ` rx="${num(Math.max(rad - bw / 2, 0))}"` : ''} fill="none" stroke="${strokeColor(vis[0].c)}" stroke-width="${num(bw)}"${dash(vis[0].st, bw)}/>`);
      return;
    }
    for (const b of vis) {
      const k = b.w / 2;
      const L = { Top: [x, y + k, x + w, y + k], Bottom: [x, y + h - k, x + w, y + h - k],
                  Left: [x + k, y, x + k, y + h], Right: [x + w - k, y, x + w - k, y + h] }[b.s];
      out.push(`<line x1="${num(L[0])}" y1="${num(L[1])}" x2="${num(L[2])}" y2="${num(L[3])}" stroke="${strokeColor(b.c)}" stroke-width="${num(b.w)}"${dash(b.st, b.w)}/>`);
    }
  }

  function text(node, cs) {
    const s = node.data;
    if (!s.trim()) {
      // a lone space between inline elements still matters only for spacing, which positions already carry
      return;
    }
    const upper = cs.textTransform === 'uppercase';
    const fs = parseFloat(cs.fontSize);
    const range = document.createRange();
    const runs = [];
    let run = null;
    const chars = Array.from(s);
    let off = 0;
    for (const ch of chars) {
      const len = ch.length;
      range.setStart(node, off); range.setEnd(node, off + len);
      off += len;
      if (/\p{M}/u.test(ch)) { if (run) run.t += ch; continue; }
      const rects = range.getClientRects();
      if (!rects.length) continue;
      const rc = rects[rects.length - 1];
      if (rc.width === 0) continue;
      const c = upper ? ch.toUpperCase() : ch;
      if (run && Math.abs(rc.top - run.top) < 1 && rc.left >= run.right - 1.5) {
        run.t += c; run.right = rc.right;
      } else {
        if (/[ \t\n\r]/.test(ch)) { run = null; continue; }
        run = { t: c, left: rc.left, top: rc.top, h: rc.height, right: rc.right };
        runs.push(run);
      }
    }
    const fill = color(cs.color) || '#000000';
    const ls = cs.letterSpacing !== 'normal' && parseFloat(cs.letterSpacing) ? ` letter-spacing="${num(parseFloat(cs.letterSpacing))}"` : '';
    const wt = cs.fontWeight !== '400' ? ` font-weight="${cs.fontWeight}"` : '';
    const st = cs.fontStyle === 'italic' ? ' font-style="italic"' : '';
    for (const r of runs) {
      const t = r.t.replace(/[ \t\n\r]+$/, '');
      if (!t.trim()) continue;
      const x = r.left;
      const base = r.top + r.h * baseRatio(cs);
      out.push(`<text x="${num(x - ox)}" y="${num(base - oy)}" font-family="${family(cs)}" font-size="${num(fs)}"${wt}${st}${ls} fill="${fill}" xml:space="preserve">${esc(t.replace(/ /g, ' '))}</text>`);
    }
  }

  function marker(li, cs) {
    const r = li.getClientRects()[0] || li.getBoundingClientRect();
    const fs = parseFloat(cs.fontSize);
    const lh = parseFloat(cs.lineHeight) || fs * 1.4;
    const base = r.top + (lh - fs * 1.3) / 2 + fs * 1.025 - oy;
    const fill = color(cs.color) || '#000000';
    if (li.parentElement.tagName === 'OL') {
      const n = Array.from(li.parentElement.children).indexOf(li) + 1;
      out.push(`<text x="${num(r.left - ox - fs * 0.35)}" y="${num(base)}" text-anchor="end" font-family="${family(cs)}" font-size="${num(fs)}" fill="${fill}">${n}.</text>`);
    } else {
      out.push(`<circle cx="${num(r.left - ox - fs * 0.75)}" cy="${num(base - fs * 0.33)}" r="${num(fs * 0.16)}" fill="${fill}"/>`);
    }
  }

  function walk(el) {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden') return;
    if (el.tagName.toLowerCase() === 'svg') {
      const r = el.getBoundingClientRect();
      const c = el.cloneNode(true);
      c.removeAttribute('style'); c.removeAttribute('role');
      if (!c.getAttribute('fill')) { const fc = color(cs.color); if (fc) c.setAttribute('fill', fc.split('"')[0]); }
      c.setAttribute('x', num(r.left - ox)); c.setAttribute('y', num(r.top - oy));
      c.setAttribute('width', num(r.width)); c.setAttribute('height', num(r.height));
      const bg = color(cs.backgroundColor);
      if (bg) out.push(`<rect x="${num(r.left - ox)}" y="${num(r.top - oy)}" width="${num(r.width)}" height="${num(r.height)}" rx="${num(parseFloat(cs.borderTopLeftRadius) || 0)}" fill="${bg}"/>`);
      let svgText = new XMLSerializer().serializeToString(c).replace(/ xmlns="http:\/\/www.w3.org\/2000\/svg"/, '');
      // clip to the nearest ancestor that hides overflow (KaTeX radicals and arrows)
      let a = el.parentElement, clip = null;
      while (a && a !== root) { const ac = getComputedStyle(a); if (ac.overflow !== 'visible' || ac.overflowX !== 'visible') { clip = a.getBoundingClientRect(); break; } a = a.parentElement; }
      if (clip && (clip.width < r.width - 0.5 || clip.height < r.height - 0.5)) {
        c.setAttribute('x', num(r.left - clip.left)); c.setAttribute('y', num(r.top - clip.top));
        svgText = new XMLSerializer().serializeToString(c).replace(/ xmlns="http:\/\/www.w3.org\/2000\/svg"/, '');
        svgText = `<svg x="${num(clip.left - ox)}" y="${num(clip.top - oy)}" width="${num(clip.width)}" height="${num(clip.height)}" overflow="hidden">${svgText}</svg>`;
      }
      out.push(svgText);
      return;
    }
    const frags = el.getClientRects();
    if (cs.display !== 'inline' && frags.length > 1) { for (const fr of frags) box(el, cs, fr); }
    else box(el, cs, el.getBoundingClientRect());
    if (el.tagName === 'LI') marker(el, cs);
    for (const n of el.childNodes) {
      if (n.nodeType === 3) text(n, cs);
      else if (n.nodeType === 1) walk(n);
    }
  }
  walk(root);
  return { w: R.width, h: R.height, body: out.join('\n') };
}
