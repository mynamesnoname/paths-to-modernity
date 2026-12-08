/* Pure Monochrome Charcoal & Silver-Gelatin Lantern Plates for Merleau-Ponty's "Cézanne's Doubt" (1945) */
(() => {
  'use strict';
  const NS = 'http://www.w3.org/2000/svg';
  const scenes = new Map();

  const P = {
    paper: '#f3f1eb',
    washLight: '#e4e1d8',
    washMid: '#c8c4b8',
    washDark: '#8b877d',
    charcoal: '#353430',
    ink: '#141412',
    rule: '#ada89c',
  };

  function el(parent, tag, attrs = {}, text) {
    const node = document.createElementNS(NS, tag);
    Object.entries(attrs).forEach(([k, v]) => node.setAttribute(k, String(v)));
    if (text !== undefined) node.textContent = text;
    parent.append(node);
    return node;
  }
  const g = (p, x = 0, y = 0, scale = 1, attrs = {}) =>
    el(p, 'g', { transform: `translate(${x} ${y}) scale(${scale})`, ...attrs });
  const clamp = v => Math.max(0, Math.min(1, v));
  const smooth = v => { const t = clamp(v); return t * t * (3 - 2 * t); };

  function addDefs(svg) {
    const defs = el(svg, 'defs');
    const m = el(defs, 'marker', {
      id: `${svg.id}-arr`, viewBox: '0 0 10 10', refX: 8, refY: 5,
      markerWidth: 5.5, markerHeight: 5.5, orient: 'auto',
    });
    el(m, 'path', { d: 'M1 1.5L8.5 5L1 8.5', fill: 'none', stroke: P.ink, 'stroke-width': 1.5, 'stroke-linecap': 'round' });

    const pat = el(defs, 'pattern', { id: `${svg.id}-hatch`, width: 7, height: 7, patternUnits: 'userSpaceOnUse', patternTransform: 'rotate(28)' });
    el(pat, 'line', { x1: 0, y1: 0, x2: 0, y2: 7, stroke: P.ink, 'stroke-width': 0.8, opacity: 0.16 });
    return defs;
  }

  function plateFrame(p, x, y, w, h, num) {
    const fg = g(p, x, y);
    el(fg, 'rect', { x: 0, y: 0, width: w, height: h, fill: 'rgba(230,226,216,0.36)', stroke: P.rule, 'stroke-width': 1 });
    el(fg, 'path', {
      d: `M0 16V0H16 M${w - 16} 0H${w}V16 M0 ${h - 16}V${h}H16 M${w - 16} ${h}H${w}V${h - 16}`,
      fill: 'none', stroke: P.ink, 'stroke-width': 2,
    });
    if (num) el(fg, 'text', { x: 16, y: 26, class: 'cz-kicker', 'text-anchor': 'start' }, num);
    return fg;
  }

  function modulatedApple(p, x, y, scale = 1) {
    const ag = g(p, x, y, scale);
    const bodyD = 'M0-46 C-24-64 -62-46 -66-14 C-72 28 -40 62 -14 60 Q0 53 15 60 C45 62 72 24 65-15 C59-46 25-64 0-46 Z';
    el(ag, 'path', { d: bodyD, fill: P.washMid, stroke: 'none' });

    const facets = [
      el(ag, 'path', { d: 'M-42-38 Q-12-54 -4-24 L-16 6 L-52 12 Q-68-14 -42-38 Z', fill: P.paper }),
      el(ag, 'path', { d: 'M-26-10 L-3-28 L24-16 L12 18 L-22 21 Z', fill: P.washLight }),
      el(ag, 'path', { d: 'M10-42 Q46-52 60-14 L44 20 L14 2 Z', fill: P.washDark, opacity: 0.58 }),
      el(ag, 'path', { d: 'M-50 14 L-15 6 L14 4 L46 20 Q30 56 12 58 L-8 52 L-30 56 Z', fill: P.charcoal, opacity: 0.44 }),
      el(ag, 'path', { d: 'M-18-36 L4-42 L16-24 L-6-18 Z', fill: '#ffffff', opacity: 0.78 }),
    ];

    const taches = [
      [-36, -18], [-12, -6], [16, -12], [24, 18], [-18, 28],
    ].map(([tx, ty]) => el(ag, 'path', {
      d: `M${tx - 8} ${ty + 6} L${tx + 6} ${ty - 8} M${tx - 2} ${ty + 9} L${tx + 12} ${ty - 5}`,
      fill: 'none', stroke: P.charcoal, 'stroke-width': 1.5, 'stroke-linecap': 'round', opacity: 0.68,
    }));

    const contours = [
      { dx: -4.5, dy: -2, rot: -2.2, w: 1.5, col: P.charcoal },
      { dx: 4.2, dy: 1.5, rot: 2.1, w: 1.3, col: P.ink },
      { dx: -1.8, dy: 3.6, rot: 1.1, w: 1.1, col: P.charcoal },
      { dx: 2.4, dy: -3.2, rot: -1.5, w: 1.0, col: P.ink },
      { dx: 0, dy: 0, rot: 0, w: 1.6, col: P.ink },
    ].map(c => el(ag, 'path', {
      d: bodyD,
      transform: `translate(${c.dx} ${c.dy}) rotate(${c.rot})`,
      fill: 'none', stroke: c.col, 'stroke-width': c.w, opacity: 0.45,
    }));

    el(ag, 'path', { d: 'M0-44 Q-4-61 7-70', fill: 'none', stroke: P.ink, 'stroke-width': 2.2, 'stroke-linecap': 'round' });
    return { ag, facets, taches, contours };
  }

  /* 1. INTRO: ONE HUNDRED WORKING SESSIONS */
  function buildIntro(svg) {
    const root = g(svg);
    el(root, 'rect', { x: 14, y: 14, width: 264, height: 492, fill: `url(#${svg.id}-hatch)`, opacity: 0.42 });

    el(root, 'path', { d: 'M74 484 L128 74 M218 484 L164 74 M146 290 V494', fill: 'none', stroke: '#4d4a43', 'stroke-width': 6.5, 'stroke-linecap': 'round' });
    el(root, 'rect', { x: 28, y: 102, width: 236, height: 284, fill: P.paper, stroke: P.ink, 'stroke-width': 2.2 });
    el(root, 'path', { d: 'M20 390 H272', stroke: P.ink, 'stroke-width': 5.5, 'stroke-linecap': 'round' });

    const canvas = g(root, 28, 102);
    const mountain = el(canvas, 'path', {
      d: 'M14 148 L78 108 L138 66 L168 74 L222 142 Z',
      fill: P.washLight, stroke: P.charcoal, 'stroke-width': 1.4,
    });
    el(canvas, 'path', { d: 'M138 66 L152 145 L222 142 Z', fill: P.washMid, opacity: 0.65 });
    el(canvas, 'line', { x1: 12, y1: 185, x2: 224, y2: 174, stroke: P.ink, 'stroke-width': 1.3 });

    const fruit = modulatedApple(canvas, 96, 222, 0.56);
    el(canvas, 'path', {
      d: 'M152 156 H180 L175 176 Q202 196 196 242 Q178 258 150 244 Q142 200 156 176 Z',
      fill: P.washLight, stroke: P.ink, 'stroke-width': 1.5,
    });

    const marks = [
      'M26 132 L54 118', 'M82 98 L116 78', 'M140 82 L166 94',
      'M34 166 L82 162', 'M122 160 L164 156', 'M42 256 L92 262',
      'M118 264 L182 258', 'M186 122 L214 134',
    ].map(d => el(canvas, 'path', { d, fill: 'none', stroke: P.charcoal, 'stroke-width': 2.4, 'stroke-linecap': 'round', opacity: 0 }));

    el(root, 'rect', { x: 54, y: 26, width: 184, height: 28, fill: P.paper, stroke: P.ink, 'stroke-width': 1.2 });
    const tally = el(root, 'text', { x: 146, y: 45, class: 'cz-kicker', 'text-anchor': 'middle' }, 'SESSION 001 / 100');

    return elapsed => {
      const cycle = (elapsed % 8000) / 8000;
      const session = Math.min(100, Math.max(1, Math.floor(cycle * 115)));
      tally.textContent = `SESSION ${String(session).padStart(3, '0')} / 100`;
      marks.forEach((m, i) => m.setAttribute('opacity', String(smooth((cycle * 1.25) - i * 0.09) * 0.85)));
      fruit.contours.forEach((c, i) => {
        c.setAttribute('opacity', String(0.25 + 0.45 * (0.5 + 0.5 * Math.sin(elapsed * 0.003 + i * 1.3))));
      });
      mountain.setAttribute('opacity', String(0.55 + 0.45 * smooth(cycle * 2)));
    };
  }

  /* 2. LIVED PERSPECTIVE VS CAMERA GEOMETRY */
  function buildPerspective(svg) {
    const root = g(svg);

    const left = plateFrame(root, 4, 8, 542, 420, '01 · GEOMETRIC CAMERA');
    [55, 145, 271, 397, 487].forEach(xBottom => {
      el(left, 'line', { x1: 271, y1: 92, x2: xBottom, y2: 365, stroke: P.rule, 'stroke-width': 0.9, 'stroke-dasharray': '3 4' });
    });
    el(left, 'line', { x1: 38, y1: 154, x2: 504, y2: 154, stroke: P.ink, 'stroke-width': 1.6 });
    el(left, 'text', { x: 496, y: 144, class: 'cz-note', 'text-anchor': 'end' }, 'Continuous ruler line');
    el(left, 'polygon', { points: '78,248 464,248 504,358 38,358', fill: P.washLight, stroke: P.ink, 'stroke-width': 1.4 });
    el(left, 'ellipse', { cx: 271, cy: 298, rx: 126, ry: 22, fill: P.paper, stroke: P.ink, 'stroke-width': 1.6 });

    const wireAppleD = 'M271 206 C250 190 218 206 215 234 C210 270 238 298 260 296 Q271 290 282 296 C306 298 330 267 325 233 C320 206 292 190 271 206 Z';
    el(left, 'path', { d: wireAppleD, fill: P.paper, stroke: P.ink, 'stroke-width': 1.8 });
    el(left, 'path', { d: 'M271 207 Q268 192 277 184', fill: 'none', stroke: P.ink, 'stroke-width': 1.8 });
    el(left, 'text', { x: 271, y: 396, class: 'cz-italic', 'text-anchor': 'middle' }, 'Single wire outline freezes shape; flattens depth.');

    const right = plateFrame(root, 586, 8, 542, 420, '02 · CÉZANNE · LIVED PERCEPTION');
    el(right, 'path', { d: 'M216 246 C222 168 318 168 324 246 Z', fill: P.washMid, opacity: 0.44 });
    const dadoLeft = el(right, 'line', { x1: 36, y1: 144, x2: 222, y2: 148, stroke: P.ink, 'stroke-width': 2 });
    const dadoRight = el(right, 'line', { x1: 320, y1: 164, x2: 506, y2: 160, stroke: P.ink, 'stroke-width': 2 });
    el(right, 'text', { x: 502, y: 144, class: 'cz-note', 'text-anchor': 'end' }, 'Shifted wall border');
    el(right, 'path', { d: 'M62 238 L478 228 L512 362 L30 366 Z', fill: P.washLight, stroke: P.ink, 'stroke-width': 1.5 });

    const saucer = el(right, 'path', {
      d: 'M128 298 C150 266 392 266 414 298 C392 334 150 334 128 298 Z',
      fill: P.paper, stroke: P.ink, 'stroke-width': 1.9,
    });
    el(right, 'ellipse', { cx: 274, cy: 304, rx: 78, ry: 16, fill: P.charcoal, opacity: 0.22 });
    const livedApple = modulatedApple(right, 271, 248, 0.92);
    el(right, 'text', { x: 271, y: 396, class: 'cz-italic', 'text-anchor': 'middle' }, 'Swelling ellipse & vibrating contours birth depth.');

    const gaze = el(right, 'circle', { cx: 271, cy: 248, r: 20, fill: 'none', stroke: P.ink, 'stroke-width': 1.2, 'stroke-dasharray': '4 4' });

    return elapsed => {
      const theta = ((elapsed % 7200) / 7200) * Math.PI * 2;
      gaze.setAttribute('cx', String(271 + Math.cos(theta) * 115));
      gaze.setAttribute('cy', String(264 + Math.sin(theta * 2) * 32));
      const swell = 31 + 9 * Math.sin(theta);
      saucer.setAttribute('d', `M126 298 C142 ${298 - swell} 400 ${298 - swell} 416 298 C400 ${298 + swell * 1.08} 142 ${298 + swell * 1.08} 126 298 Z`);
      dadoLeft.setAttribute('y2', String(147 + Math.sin(theta) * 2.5));
      dadoRight.setAttribute('y1', String(164 - Math.sin(theta) * 2.5));
      livedApple.contours.forEach((c, idx) => {
        c.setAttribute('opacity', String(0.24 + 0.56 * (0.5 + 0.5 * Math.sin(theta * 2 + idx * 1.25))));
      });
    };
  }

  /* 3. GERMINATING WITH THE MOTIF: MONT SAINTE-VICTOIRE */
  function buildMotif(svg) {
    const root = g(svg);
    const frame = plateFrame(root, 26, 8, 1080, 420);

    const stageLabels = [
      el(frame, 'text', { x: 190, y: 32, class: 'cz-kicker', 'text-anchor': 'middle' }, 'I · GEOLOGICAL SKELETON'),
      el(frame, 'text', { x: 540, y: 32, class: 'cz-kicker', 'text-anchor': 'middle' }, 'II · SIMULTANEOUS PATCHES'),
      el(frame, 'text', { x: 890, y: 32, class: 'cz-kicker', 'text-anchor': 'middle' }, 'III · SPONTANEOUS WHOLE'),
    ];
    el(frame, 'line', { x1: 48, y1: 46, x2: 1032, y2: 46, stroke: P.rule, 'stroke-width': 0.9 });

    const stage = g(frame, 0, 8);
    const strataG = g(stage);
    const strataPaths = [
      'M95 286 L310 206 L595 98 L695 116 L955 276',
      'M595 98 L552 272 M695 116 L748 276 M425 162 L482 279',
      'M85 328 Q360 286 640 308 T1005 316',
      'M120 366 L420 340 L770 356 L995 344',
    ].map(d => el(strataG, 'path', { d, fill: 'none', stroke: P.ink, 'stroke-width': 1.8, 'stroke-dasharray': '7 5' }));

    // Engraved parallel hatch clusters (Cézannian constructive taches)
    const patchesG = g(stage);
    const patchSpecs = [
      [210, 104, -18, P.charcoal], [360, 88, -14, P.washDark], [760, 94, 16, P.charcoal], [890, 128, 12, P.washDark],
      [480, 184, -28, P.ink], [565, 146, -24, P.charcoal], [635, 162, 22, P.washDark], [710, 208, 26, P.ink],
      [385, 232, -20, P.charcoal], [530, 226, -12, P.ink], [655, 234, 15, P.charcoal], [810, 242, 20, P.washDark],
      [180, 308, -32, P.ink], [310, 306, 8, P.charcoal], [470, 312, -6, P.washDark],
      [630, 310, 10, P.charcoal], [790, 312, -14, P.ink], [915, 306, -25, P.charcoal],
    ];
    const patchEls = patchSpecs.map(([px, py, rot, col]) => {
      const pg = g(patchesG, px, py, 1, { transform: `translate(${px} ${py}) rotate(${rot})` });
      el(pg, 'rect', { x: -26, y: -10, width: 52, height: 20, fill: P.washLight, stroke: 'none', opacity: 0.7 });
      [-18, -9, 0, 9, 18].forEach(lx => el(pg, 'line', { x1: lx - 4, y1: 9, x2: lx + 4, y2: -9, stroke: col, 'stroke-width': 1.5 }));
      return pg;
    });

    const wholeG = g(stage, 0, 0, 1, { opacity: 0.25 });
    el(wholeG, 'path', { d: 'M95 286 L310 206 L595 98 L695 116 L955 276 Z', fill: P.washLight, stroke: P.ink, 'stroke-width': 2.2 });
    el(wholeG, 'path', { d: 'M595 98 L695 116 L955 276 L552 276 Z', fill: P.charcoal, opacity: 0.26 });
    el(wholeG, 'path', {
      d: 'M360 320 H680 M390 320 Q405 302 420 320 M450 320 Q465 302 480 320 M510 320 Q525 302 540 320 M570 320 Q585 302 600 320',
      fill: 'none', stroke: P.ink, 'stroke-width': 1.6,
    });
    el(wholeG, 'path', {
      d: 'M148 390 C142 294 154 200 162 122 M156 148 C112 156 94 136 134 122 C175 106 228 128 196 150',
      fill: 'none', stroke: P.ink, 'stroke-width': 2.5, 'stroke-linecap': 'round',
    });

    const painter = g(stage, 540, 384);
    el(painter, 'circle', { cx: 0, cy: -16, r: 10, fill: P.ink });
    el(painter, 'path', { d: 'M-22 14 C-18 -4 18 -4 22 14 Z', fill: P.ink });
    const resonance = [0, 1].map(() => el(stage, 'ellipse', {
      cx: 540, cy: 244, rx: 120, ry: 60, fill: 'none', stroke: P.ink, 'stroke-width': 1.1, 'stroke-dasharray': '4 6', opacity: 0,
    }));

    return elapsed => {
      const t = (elapsed % 7200) / 7200;
      const activeIdx = t < 0.28 ? 0 : t < 0.62 ? 1 : 2;
      stageLabels.forEach((lbl, i) => lbl.setAttribute('opacity', i === activeIdx ? '1' : '0.36'));

      const pStrata = smooth(t / 0.18);
      strataPaths.forEach(sp => sp.setAttribute('opacity', String(0.38 + 0.52 * pStrata * (1 - smooth((t - 0.72) / 0.2) * 0.45))));

      const pPatch = smooth((t - 0.14) / 0.30);
      patchEls.forEach((pe, i) => {
        const local = clamp(pPatch * 1.25 - (i % 5) * 0.04);
        pe.setAttribute('opacity', String(0.44 + local * 0.52));
      });

      wholeG.setAttribute('opacity', String(0.48 + 0.52 * smooth((t - 0.44) / 0.24)));

      resonance.forEach((ring, i) => {
        if (activeIdx === 2) {
          const rp = ((elapsed * 0.00055 + i * 0.5) % 1);
          ring.setAttribute('rx', String(140 + rp * 260));
          ring.setAttribute('ry', String(55 + rp * 95));
          ring.setAttribute('opacity', String((1 - rp) * 0.55));
        } else {
          ring.setAttribute('opacity', '0');
        }
      });
    };
  }

  /* 4. CONCEPTION CANNOT PRECEDE EXECUTION */
  function buildExpression(svg) {
    const root = g(svg);

    const leftG = g(root, 156, 240);
    el(leftG, 'path', {
      d: 'M-34 52 L-28 24 C-62 6 -64 -44 -34 -68 C-6 -90 36 -78 44 -46 L46 -26 L60 -10 L46 -4 L45 14 Q42 28 24 30 L24 52 M-34 52 L-68 74 L-76 108 H64 L54 74 L24 52',
      fill: P.washLight, stroke: P.ink, 'stroke-width': 2,
    });
    el(leftG, 'circle', { cx: 30, cy: -28, r: 2.6, fill: P.ink });

    const feverChaos = el(leftG, 'path', {
      d: 'M-42 -118 C-68 -148 -12 -174 8 -140 C32 -178 72 -142 36 -116 C68 -96 18 -76 -4 -102 C-32 -78 -66 -96 -42 -118 Z',
      fill: 'none', stroke: P.ink, 'stroke-width': 1.5, 'stroke-dasharray': '4 4',
    });
    const feverClarity = el(leftG, 'circle', {
      cx: 2, cy: -124, r: 24, fill: P.paper, stroke: P.ink, 'stroke-width': 2, opacity: 0,
    });
    el(leftG, 'text', { x: 0, y: 142, class: 'cz-kicker', 'text-anchor': 'middle' }, '01 · A VAGUE FEVER');
    el(leftG, 'text', { x: 0, y: 164, class: 'cz-note', 'text-anchor': 'middle' }, 'No finished idea before acting');

    const centerFrame = plateFrame(root, 368, 22, 396, 368, '02 · EXECUTION IN MEDIUM');
    const workApple = modulatedApple(centerFrame, 198, 204, 1.12);
    const strokePaths = [
      'M84 152 L148 122', 'M242 126 L312 154', 'M92 276 L168 294', 'M228 292 L308 268',
    ].map(d => el(centerFrame, 'path', { d, fill: 'none', stroke: P.charcoal, 'stroke-width': 2.6, 'stroke-linecap': 'round', opacity: 0 }));

    const actArc = el(root, 'path', {
      d: 'M224 190 C272 150 314 150 360 186',
      fill: 'none', stroke: P.ink, 'stroke-width': 2.2, 'marker-end': `url(#${svg.id}-arr)`,
    });
    el(root, 'text', { x: 292, y: 148, class: 'cz-kicker', 'text-anchor': 'middle' }, 'STRIKE');

    const reboundArc = el(root, 'path', {
      d: 'M360 276 C312 320 270 320 224 280',
      fill: 'none', stroke: P.charcoal, 'stroke-width': 2.2, 'marker-end': `url(#${svg.id}-arr)`,
    });
    el(root, 'text', { x: 292, y: 330, class: 'cz-kicker', 'text-anchor': 'middle' }, 'REVEALS INTENT');

    const rightG = g(root, 982, 240);
    el(rightG, 'path', {
      d: 'M34 52 L28 24 C62 6 64 -44 34 -68 C6 -90 -36 -78 -44 -46 L-46 -26 L-60 -10 L-46 -4 L-45 14 Q-42 28 -24 30 L-24 52 M34 52 L68 74 L76 108 H-64 L-54 74 L-24 52',
      fill: P.washLight, stroke: P.ink, 'stroke-width': 2,
    });
    el(rightG, 'circle', { cx: -30, cy: -28, r: 2.6, fill: P.ink });
    const awakenedEcho = modulatedApple(rightG, -2, -126, 0.38);
    el(rightG, 'text', { x: 0, y: 142, class: 'cz-kicker', 'text-anchor': 'middle' }, '03 · THE FIRST WORD');
    el(rightG, 'text', { x: 0, y: 164, class: 'cz-note', 'text-anchor': 'middle' }, 'Awakens shared recognition');

    const shareArc = el(root, 'path', {
      d: 'M772 218 C826 178 872 178 918 214',
      fill: 'none', stroke: P.ink, 'stroke-width': 2.2, 'marker-end': `url(#${svg.id}-arr)`,
    });

    const runner = el(root, 'circle', { r: 5.5, fill: P.ink });

    return elapsed => {
      const t = (elapsed % 9600) / 9600;
      const jitter = (1 - smooth((t - 0.35) / 0.35)) * 3.5;
      feverChaos.setAttribute('transform', `translate(${Math.sin(elapsed * 0.02) * jitter} ${Math.cos(elapsed * 0.017) * jitter})`);
      feverChaos.setAttribute('opacity', String(1 - smooth((t - 0.42) / 0.3) * 0.65));
      feverClarity.setAttribute('opacity', String(smooth((t - 0.40) / 0.25)));

      const buildAmt = smooth((t - 0.12) / 0.45);
      workApple.facets.forEach((f, i) => f.setAttribute('opacity', String(0.15 + 0.85 * clamp(buildAmt * 1.4 - i * 0.12))));
      strokePaths.forEach((sp, i) => sp.setAttribute('opacity', String(clamp(buildAmt * 1.5 - i * 0.18))));

      awakenedEcho.ag.setAttribute('opacity', String(smooth((t - 0.68) / 0.2)));

      const activeArc = t < 0.33 ? actArc : t < 0.66 ? reboundArc : shareArc;
      const localT = (t % 0.333) / 0.333;
      const pt = activeArc.getPointAtLength(activeArc.getTotalLength() * clamp(localT));
      runner.setAttribute('cx', pt.x);
      runner.setAttribute('cy', pt.y);
    };
  }

  const builders = {
    intro: buildIntro,
    perspective: buildPerspective,
    motif: buildMotif,
    expression: buildExpression,
  };

  function build() {
    document.querySelectorAll('[data-cezanne-scene]').forEach(slide => {
      const svg = slide.querySelector('.cz-scene');
      addDefs(svg);
      const fn = builders[slide.dataset.cezanneScene](svg);
      scenes.set(slide.dataset.cezanneScene, fn);
      fn(0);
    });
  }

  function render(slide, elapsed) {
    scenes.get(slide?.dataset.cezanneScene)?.(elapsed);
  }

  window.CezanneScenes = { build, render };
})();
