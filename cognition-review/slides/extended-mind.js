/* Original SVG illustrations for Clark & Chalmers (1998). */
(() => {
  'use strict';
  const NS = 'http://www.w3.org/2000/svg';
  const ink = '#171715', paper = '#f3f1eb';
  const scenes = new Map();
  function el(parent, tag, attrs = {}, content) {
    const node = document.createElementNS(NS, tag);
    Object.entries(attrs).forEach(([k, v]) => node.setAttribute(k, v));
    if (content !== undefined) node.textContent = content;
    parent.append(node);
    return node;
  }
  const group = (p, x = 0, y = 0, scale = 1, attrs = {}) => el(p, 'g', { transform: `translate(${x} ${y}) scale(${scale})`, ...attrs });
  const path = (p, d, attrs = {}) => el(p, 'path', { d, class: 'em-line', ...attrs });
  const line = (p, x1, y1, x2, y2, attrs = {}) => el(p, 'line', { x1, y1, x2, y2, class: 'em-line', ...attrs });
  const rect = (p, x, y, width, height, attrs = {}) => el(p, 'rect', { x, y, width, height, class: 'em-line', ...attrs });
  const circle = (p, cx, cy, r, attrs = {}) => el(p, 'circle', { cx, cy, r, class: 'em-line', ...attrs });
  const text = (p, x, y, value, cls = 'em-label', anchor = 'middle') => el(p, 'text', { x, y, class: cls, 'text-anchor': anchor }, value);
  const clamp = n => Math.max(0, Math.min(1, n));
  const ease = n => { const p = clamp(n); return p * p * (3 - 2 * p); };
  const opacity = (node, value) => node.setAttribute('opacity', value);
  function arrow(p, d, attrs = {}) { return path(p, d, { 'marker-end': `url(#${(p.ownerSVGElement || p).id}-arrow)`, ...attrs }); }
  function frame(p, x, y, w, h, index) {
    const g = group(p, x, y);
    rect(g, 0, 0, w, h, { stroke: '#b6b2a8', 'stroke-width': 1 });
    path(g, `M0 15V0h15M${w - 15} 0h15v15M0 ${h - 15}v15h15M${w - 15} ${h}h15v-15`, { 'stroke-width': 2 });
    if (index) text(g, 15, 24, index, 'em-small', 'start');
    return g;
  }
  function brain(p, x, y, scale = 1) {
    const g = group(p, x, y, scale, { 'data-brain': '' });
    path(g, 'M-30 15C-45 7-44-10-32-16C-31-34-10-38 0-29C14-42 37-31 34-14C49-6 44 16 30 20C20 33 6 27 0 20C-12 32-28 28-30 15Z', { fill: '#d9d6cd' });
    path(g, 'M0-29V20M-29-15Q-8-19-13 0Q-27-5-28 12M-12 0Q3 0-4 17M13-25Q4-8 22-8Q35-7 27 8M7 11Q19 1 30 20', { 'stroke-width': 1.3 });
    [[-27, -14], [-13, 0], [-4, 17], [13, -25], [22, -8], [7, 11]].forEach(([cx, cy]) => circle(g, cx, cy, 2.4, { fill: ink, stroke: 'none' }));
    return g;
  }
  function head(p, x, y, scale = 1, withBrain = true) {
    const g = group(p, x, y, scale);
    path(g, 'M-38 65L-31 39C-69 18-72-37-40-65C-11-91 42-80 52-45L54-22L70-3L55 2L54 22Q51 37 31 39L31 65', { fill: paper, 'stroke-width': 2.2 });
    path(g, 'M-38 65L-78 85L-92 125H79L67 85L31 65', { fill: '#dfdcd3', 'stroke-width': 2.2 });
    line(g, 38, -22, 46, -22, { 'stroke-width': 2.5 });
    path(g, 'M39 17h14M-38 65Q-4 93 31 65', { 'stroke-width': 1.5 });
    if (withBrain) brain(g, -6, -37, .93);
    return g;
  }
  function notebook(p, x, y, scale = 1, address = '', open = false, label = 'MoMA') {
    const g = group(p, x, y, scale, { 'data-notebook': address || 'closed' });
    if (open) {
      path(g, 'M0-52Q-36-68-77-51V57Q-36 42 0 57Q36 42 77 57V-51Q36-68 0-52Z', { fill: paper, 'stroke-width': 2.3 });
      path(g, 'M0-52V57M-69 65Q-34 50 0 65Q34 50 69 65', { 'stroke-width': 1.4 });
      [-30, -15, 0, 15, 30].forEach(y0 => { line(g, -61, y0, -16, y0, { stroke: '#aaa69c', 'stroke-width': 1 }); });
      text(g, 38, -25, label, 'em-book-small');
      text(g, 38, 9, address.replace(' Street', ''), 'em-book-address');
      line(g, 14, 25, 62, 25, { 'stroke-width': 1 });
    } else {
      rect(g, -47, -64, 94, 128, { fill: ink, rx: 2, 'stroke-width': 2 });
      line(g, -35, -63, -35, 63, { stroke: '#aaa69c', 'stroke-width': 1 });
      line(g, -29, 57, 41, 57, { stroke: paper, 'stroke-width': 2 });
      rect(g, -22, -28, 52, 41, { fill: paper, stroke: 'none' });
      text(g, 4, -5, 'NOTES', 'em-book-small');
    }
    return g;
  }
  function walker(p, x, y, scale = 1) {
    const g = group(p, x, y, scale, { 'data-walker': '' });
    circle(g, 0, -34, 7, { fill: ink, stroke: 'none' });
    path(g, 'M0-24V0M0-16L-12-5M0-16L13-8M0 0L-12 20M0 0L13 20', { 'stroke-width': 5, 'stroke-linecap': 'round' });
    return g;
  }
  function museum(p, x, y, scale = 1, label = 'MoMA') {
    const g = group(p, x, y, scale);
    rect(g, -42, -61, 84, 78, { fill: paper, 'stroke-width': 1.8 });
    rect(g, -31, -48, 62, 28, { fill: ink, stroke: 'none' });
    const sign = text(g, 0, -29, label, 'em-museum');
    if (label.length > 4) { sign.setAttribute('textLength', 54);sign.setAttribute('lengthAdjust', 'spacingAndGlyphs'); }
    [-27, -9, 9, 27].forEach(cx => line(g, cx, -9, cx, 16, { 'stroke-width': 2 }));
    line(g, -49, 20, 49, 20, { 'stroke-width': 2 });
    return g;
  }
  function screen(p, x, y, scale = 1) {
    const g = group(p, x, y, scale);
    rect(g, -52, -39, 104, 75, { fill: paper, 'stroke-width': 2 });
    rect(g, -44, -31, 88, 57, { fill: '#e3e0d7', stroke: '#a9a59a', 'stroke-width': 1 });
    path(g, 'M-8 37v17h-24h64M8 37v17', { 'stroke-width': 2 });
    return g;
  }
  function shape(p, x, y, size = 14) {
    const g = group(p, x, y);
    [[-.5, -1], [-.5, 0], [-.5, 1], [.5, 1]].forEach(([cx, cy]) => rect(g, (cx - .5) * size, (cy - .5) * size, size, size, { fill: ink, stroke: paper, 'stroke-width': 1 }));
    return g;
  }
  function packet(p) { return circle(p, 0, 0, 5, { fill: ink, stroke: paper, 'stroke-width': 1.5, class: 'em-packet' }); }
  function along(dot, route, progress) {
    const pt = route.getPointAtLength(route.getTotalLength() * clamp(progress));
    dot.setAttribute('cx', pt.x);dot.setAttribute('cy', pt.y);
  }
  function drawProgress(route, amount) {
    const length = route.getTotalLength();
    route.setAttribute('stroke-dasharray', length);
    route.setAttribute('stroke-dashoffset', length * (1 - clamp(amount)));
  }
  function defs(svg) {
    const d = el(svg, 'defs');
    const marker = el(d, 'marker', { id: `${svg.id}-arrow`, viewBox: '0 0 10 10', refX: 8, refY: 5, markerWidth: 6, markerHeight: 6, orient: 'auto-start-reverse' });
    path(marker, 'M1 1L9 5L1 9', { fill: 'none', stroke: ink, 'stroke-width': 1.4 });
    const p = el(d, 'pattern', { id: `${svg.id}-grain`, width: 6, height: 6, patternUnits: 'userSpaceOnUse' });
    circle(p, 2, 2, .65, { fill: ink, stroke: 'none', opacity: .23 });
    return d;
  }
  function grain(p, x, y, w, h, svg) { rect(p, x, y, w, h, { fill: `url(#${svg.id}-grain)`, stroke: 'none' }); }

  function intro(svg) {
    grain(svg, 17, 19, 258, 479, svg);
    rect(svg, 19, 20, 254, 478, { rx: 118, fill: 'none', stroke: '#aaa69c', 'stroke-dasharray': '4 7', 'stroke-width': 1 });
    brain(svg, 146, 130, 2.05);
    const monitor = screen(svg, 146, 356, 1.65);
    // A schematic diagram on the CRT echoes the network inside the brain.
    const display = group(monitor, 0, -3);
    [[-24, -14, 0, 0], [0, 0, 23, -15], [0, 0, 22, 17], [-24, -14, -22, 18], [-22, 18, 22, 17]].forEach(coords => line(display, ...coords, { stroke: '#757166', 'stroke-width': 1 }));
    [[-24, -14], [0, 0], [23, -15], [22, 17], [-22, 18]].forEach(([x, y]) => circle(display, x, y, 3.2, { fill: ink, stroke: paper, 'stroke-width': .8 }));
    const out = arrow(svg, 'M93 180C31 215 31 264 65 300', { 'stroke-width': 2.3 });
    const back = arrow(svg, 'M232 300C272 260 266 215 211 180', { 'stroke-width': 2.3 });
    const dots = [packet(svg), packet(svg)];
    return time => {
      const phase = (time % 4000) / 4000;
      along(dots[0], out, phase);along(dots[1], back, phase);
    };
  }

  function parity(svg) {
    const rotators = [];
    ['MENTAL', 'ON SCREEN', 'IMPLANTED'].forEach((label, i) => {
      const panel = frame(svg, i * 386 + 1, 12, 358, 375, `0${i + 1}`);
      text(panel, 179, 55, label);
      grain(panel, 18, 83, 322, 231, svg);
      head(panel, 116, 205, .78, false);
      const monitor = screen(panel, 279, 178, .63);
      if (i !== 1) shape(monitor, 0, -4, 13);
      if (i === 0) {
        const piece = shape(panel, 108, 171, 14);rotators.push({ el: piece, x: 108, y: 171 });
      } else if (i === 1) {
        brain(panel, 110, 176, .6);
        const piece = shape(panel, 279, 175, 9);rotators.push({ el: piece, x: 279, y: 175 });
        arrow(panel, 'M157 215C190 244 232 250 270 225');
        circle(panel, 280, 264, 13, { fill: ink });text(panel, 280, 270, '↻', 'em-white-symbol');
      } else {
        rect(panel, 88, 146, 43, 48, { fill: paper, 'stroke-width': 1.8 });
        const piece = shape(panel, 110, 171, 11);rotators.push({ el: piece, x: 110, y: 171 });
        [-1, 0, 1].forEach(n => { line(panel, 82, 154 + n * 12, 88, 154 + n * 12);line(panel, 131, 154 + n * 12, 138, 154 + n * 12); });
      }
      text(panel, 179, 346, 'ROTATE → COMPARE', 'em-small');
    });
    return time => rotators.forEach(r => r.el.setAttribute('transform', `translate(${r.x} ${r.y}) rotate(${time * .035})`));
  }

  function twinEarth(svg) {
    const cups = [];
    ['EARTH', 'TWIN EARTH'].forEach((label, i) => {
      const panel = frame(svg, i * 580 + 1, 10, 550, 405, `0${i + 1}`);
      text(panel, 275, 44, label);
      const world = group(panel, 108, 171);
      circle(world, 0, 0, 69, { fill: '#e4e1d8', 'stroke-width': 1.6 });
      el(world, 'ellipse', { cx: 0, cy: 0, rx: 28, ry: 69, class: 'em-line', stroke: '#aaa69d', 'stroke-width': 1 });
      path(world, 'M-65-20Q0 5 65-20M-65 20Q0 45 65 20M-69 0H69', { stroke: '#aaa69d', 'stroke-width': 1 });
      rect(world, -47, -24, 94, 48, { fill: paper, stroke: 'none' });
      text(world, 0, 11, i ? 'XYZ' : 'H₂O', 'em-formula');
      text(panel, 108, 277, 'HISTORY', 'em-small');
      arrow(panel, 'M180 171H287', { 'stroke-dasharray': '2 6', stroke: '#858176', 'stroke-width': 1.5 });
      head(panel, 350, 201, .8);
      const cup = group(panel, 433, 220);
      path(cup, 'M-17-15H15V15Q0 24-17 15ZM15-10Q34-11 31 3Q30 13 15 10', { fill: paper, 'stroke-width': 2 });
      line(cup, -13, -6, 10, -6, { stroke: '#8c887e', 'stroke-width': 1 });
      cups.push(cup);
      text(panel, 350, 365, 'SAME MOVEMENT', 'em-small');
    });
    return time => {
      const phase = (time % 6000) / 6000;
      cups.forEach(cup => cup.setAttribute('transform', `translate(${433 - Math.sin(phase * Math.PI * 2) * 6} ${220 - (1 - Math.cos(phase * Math.PI * 2)) * 6}) rotate(${-10 - Math.sin(phase * Math.PI * 2) * 14})`));
    };
  }

  function naked(svg) {
    const panels = [], cores = [];
    ['AT HOME', 'IN TRANSIT', 'ELSEWHERE'].forEach((label, i) => {
      const panel = frame(svg, i * 386 + 1, 12, 358, 375, `0${i + 1}`);
      const scenery = group(panel);
      if (i === 0) {
        [110, 155, 200].forEach(y => { line(scenery, 25, y, 94, y, { stroke: '#a6a195' });for (let j = 0; j < 5; j++) rect(scenery, 28 + 12 * j, y - 32, 9, 31, { stroke: '#aaa69c', 'stroke-width': 1 }); });
        notebook(scenery, 293, 237, .43);
      } else if (i === 1) {
        rect(scenery, 24, 96, 310, 146, { rx: 20, stroke: '#aaa69c', 'stroke-width': 1.3 });
        line(scenery, 179, 97, 179, 239, { stroke: '#aaa69c' });
        path(scenery, 'M32 214L90 175L137 195L204 161L265 202L326 167', { stroke: '#aaa69c', 'stroke-width': 1.2 });
      } else {
        line(scenery, 44, 115, 44, 278, { stroke: '#aaa69c' });
        path(scenery, 'M29 115h30l-6-21H35ZM266 277V163h52v114M277 180h10m10 0h10m-30 26h10m10 0h10', { stroke: '#aaa69c', 'stroke-width': 1.2 });
      }
      const core = group(panel);
      el(core, 'ellipse', { cx: 180, cy: 209, rx: 82, ry: 123, class: 'em-boundary' });
      head(core, 185, 205, .75);
      cores.push(core);panels.push(scenery);
      text(panel, 179, 343, label);
    });
    return time => {
      const active = Math.floor(time / 1900) % 3;
      panels.forEach((p, i) => opacity(p, i === active ? .8 : .27));
      cores.forEach((p, i) => { opacity(p, i === active ? 1 : .48);p.dataset.active = String(i === active); });
    };
  }

  function coupling(svg) {
    const scene = frame(svg, 1, 10, 1130, 405);
    grain(scene, 26, 25, 1078, 354, svg);
    // A train window marks changing surroundings; person and book remain together.
    const landscape = group(scene, 0, 0, 1, { opacity: .33 });
    [0, 1, 2, 3, 4].forEach(i => path(landscape, `M${i * 270 - 170} 285v-75h55v-45h70v120m-106-38h22m33-40h28`, { stroke: '#888477', 'stroke-width': 1.5 }));
    rect(scene, 45, 47, 1040, 277, { rx: 35, fill: 'none', stroke: '#aaa59a', 'stroke-width': 1.2 });
    rect(scene, 240, 28, 658, 348, { rx: 155, fill: paper, stroke: ink, 'stroke-width': 1.5, 'stroke-dasharray': '7 9', 'data-system-boundary': '' });
    head(scene, 418, 200, 1.05);
    notebook(scene, 735, 202, 1.15, '53rd Street', true);
    const out = arrow(scene, 'M483 128C559 78 638 83 684 126', { 'stroke-width': 2.3 });
    const back = arrow(scene, 'M682 276C599 320 539 312 484 268', { 'stroke-width': 2.3 });
    const dots = [packet(scene), packet(scene)];
    return time => {
      const phase = (time % 4800) / 4800;
      along(dots[0], out, phase);along(dots[1], back, phase);
      landscape.setAttribute('transform', `translate(${-phase * 270} 0)`);
    };
  }

  function recall(svg) {
    const models = [];
    ['INGA', 'OTTO'].forEach((name, i) => {
      const panel = frame(svg, i * 580 + 1, 10, 550, 405);
      text(panel, 275, 43, name);
      head(panel, 133, 184, .82, i === 0);
      let route;
      if (i === 0) {
        const thought = group(panel, 134, 94);
        rect(thought, -46, -25, 92, 44, { fill: paper, rx: 15, 'stroke-width': 1.3 });
        text(thought, 0, 4, '53rd', 'em-address');
        line(thought, 0, 20, 0, 45, { 'stroke-dasharray': '2 4', 'stroke-width': 1.3 });
        route = arrow(panel, 'M152 125C204 100 259 117 279 182C294 231 248 248 211 229', { 'stroke-width': 1.7 });
      } else {
        notebook(panel, 357, 176, 1, '53rd Street', true, 'Museum');
        route = arrow(panel, 'M291 172C241 146 219 149 187 168', { 'stroke-width': 1.7 });
      }
      museum(panel, 456, 317, .8, 'Museum');
      path(panel, 'M65 354H447', { stroke: '#aaa69a', 'stroke-width': 1.5 });
      text(panel, 283, 385, '53rd STREET');
      const person = walker(panel, 84, 336, .62);
      models.push({ route, person, dot: packet(panel) });
    });
    return time => {
      const t = time % 7600;
      models.forEach(({ route, person, dot }) => {
        along(dot, route, (t - 300) / 2200);opacity(dot, t < 2700 ? 1 : 0);
        const progress = ease((t - 2300) / 3300);
        person.setAttribute('transform', `translate(${84 + progress * 347} 336) scale(.62)`);
        person.dataset.progress = progress;
      });
    };
  }

  function standing(svg) {
    const panels = [];
    ['STORED', 'CONSULTED', 'USED'].forEach((label, i) => {
      const panel = frame(svg, i * 386 + 1, 10, 358, 282, `0${i + 1}`);
      const emphasis = rect(panel, 1, 1, 356, 280, { fill: '#d8d4ca', stroke: 'none', opacity: 0, 'data-phase-highlight': i });
      panels.push(emphasis);
      text(panel, 179, 46, label);
      if (i < 2) {
        head(panel, 100, 157, .56, false);
        notebook(panel, 258, 164, i ? .72 : .68, i ? '53rd Street' : '', i === 1);
        if (i === 1) arrow(panel, 'M202 147C181 133 166 132 143 142', { 'stroke-width': 1.4 });
      } else {
        museum(panel, 257, 167, .85, 'Museum');
        walker(panel, 99, 193, .85);
        arrow(panel, 'M132 206H210');
      }
    });
    line(svg, 1, 329, 1131, 329, { 'stroke-width': 2 });
    [1, 387, 773, 1131].forEach(x => line(svg, x, 320, x, 338));
    text(svg, 566, 365, 'STANDING BELIEF', 'em-small');
    text(svg, 566, 407, 'MoMA is on 53rd Street.', 'em-belief');
    const cursor = circle(svg, 1, 329, 6, { fill: ink, stroke: paper, 'stroke-width': 2 });
    return time => {
      const t = time % 8400;
      panels.forEach((node, i) => opacity(node, Math.floor(t / 2800) === i ? .7 : 0));
      cursor.setAttribute('cx', 1 + t / 8400 * 1130);
    };
  }

  function twinOtto(svg) {
    const models = [];
    ['OTTO', 'TWIN OTTO'].forEach((name, i) => {
      const panel = frame(svg, i * 580 + 1, 10, 550, 405);
      text(panel, 275, 42, name);
      head(panel, 120, 157, .72);
      notebook(panel, 354, 151, .82, i ? '51st Street' : '53rd Street', true, 'Museum');
      const lookup = arrow(panel, 'M294 147C256 124 214 130 171 145', { 'stroke-width': 1.5 });
      text(panel, 78, 286, '53rd', 'em-small');text(panel, 78, 373, '51st', 'em-small');
      line(panel, 115, 281, 507, 281, { stroke: '#b5b0a5', 'stroke-width': 1.2 });
      line(panel, 115, 369, 507, 369, { stroke: '#b5b0a5', 'stroke-width': 1.2 });
      line(panel, 177, 260, 177, 384, { stroke: '#b5b0a5', 'stroke-width': 1.2 });
      museum(panel, 462, 258, .45, 'Museum');
      // Both maps place MoMA on 53rd; Twin Otto's entry is a mistake.
      rect(panel, 446, 335, 33, 28, { fill: '#dedad0', stroke: '#aaa69b', 'stroke-width': 1 });
      const route = path(panel, `M177 325V${i ? 369 : 281}H437`, { 'stroke-width': 3.3, 'data-destination': i ? '51st' : '53rd' });
      const person = walker(panel, 177, 314, .43);
      models.push({ route, lookup, person, dot: packet(panel) });
    });
    return time => {
      const t = time % 8200;
      models.forEach(({ route, lookup, person, dot }) => {
        along(dot, lookup, t / 1800);opacity(dot, t < 1800 ? 1 : 0);
        const progress = ease((t - 1800) / 3800);
        drawProgress(route, progress);
        const pt = route.getPointAtLength(route.getTotalLength() * progress);
        person.setAttribute('transform', `translate(${pt.x} ${pt.y - 11}) scale(.43)`);
        person.dataset.progress = progress;
      });
    };
  }

  function criteria(svg) {
    const emphasis = [], hands = [];
    ['CONSTANT RELIANCE', 'READY ACCESS', 'AUTOMATIC ENDORSEMENT'].forEach((label, i) => {
      const panel = frame(svg, i * 386 + 1, 12, 358, 375, `0${i + 1}`);
      grain(panel, 18, 70, 322, 218, svg);
      const ring = circle(panel, 179, 177, 85, { fill: paper, 'stroke-width': 1.7 });emphasis.push(ring);
      if (i === 0) {
        circle(panel, 179, 177, 68, { 'stroke-width': 1 });
        [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11].forEach(n => {
          const a = n * Math.PI / 6;
          line(panel, 179 + Math.sin(a) * 59, 177 - Math.cos(a) * 59, 179 + Math.sin(a) * 64, 177 - Math.cos(a) * 64, { 'stroke-width': 1 });
        });
        const hand = path(panel, 'M179 177V132M179 177L200 192', { 'stroke-width': 2 });hands.push(hand);
        notebook(panel, 179, 188, .45);
      } else if (i === 1) {
        notebook(panel, 179, 171, .67, '53rd Street', true);
        arrow(panel, 'M147 253H211', { 'stroke-width': 2 });
      } else {
        notebook(panel, 157, 176, .58);
        circle(panel, 220, 201, 24, { fill: paper, 'stroke-width': 1.5 });
        path(panel, 'M207 200L216 209L234 190', { 'stroke-width': 3 });
      }
      text(panel, 179, 338, label, 'em-criterion');
    });
    return time => {
      const phase = Math.floor(time / 2100) % 3;
      emphasis.forEach((r, i) => r.setAttribute('stroke-width', i === phase ? 3 : 1));
      hands[0].setAttribute('transform', `rotate(${time * .018} 179 177)`);
    };
  }

  const builders = { intro, parity, 'twin-earth': twinEarth, naked, coupling, recall, standing, 'twin-otto': twinOtto, criteria };
  function build() {
    document.querySelectorAll('[data-mind-scene]').forEach(slide => {
      const svg = slide.querySelector('.mind-scene');
      defs(svg);
      scenes.set(slide.dataset.mindScene, builders[slide.dataset.mindScene](svg));
    });
    scenes.forEach(render => render(0));
  }
  function render(slide, elapsed) { scenes.get(slide?.dataset.mindScene)?.(elapsed); }
  window.ExtendedMind = { build, render };
})();
