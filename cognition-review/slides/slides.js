/* Native HTML / SVG monochrome archival presentation controller. 100% offline. */
(() => {
  'use strict';
  const NS = 'http://www.w3.org/2000/svg';
  const $ = id => document.getElementById(id);
  const slides = [...document.querySelectorAll('.slide')];
  const clock = { elapsed: 0, paused: false };
  let current = 0;
  let lastFrame = performance.now();
  let pairs = [];
  const movingPairs = [];
  const revealBoards = [];
  let coverState = null;
  let introPiece = null;

  function svgEl(tag, attrs = {}, text = '') {
    const el = document.createElementNS(NS, tag);
    Object.entries(attrs).forEach(([key, value]) => el.setAttribute(key, String(value)));
    if (text) el.textContent = text;
    return el;
  }
  function addText(parent, x, y, text, cls, anchor = 'start') {
    const el = svgEl('text', { x, y, class: cls, 'text-anchor': anchor }, text);
    parent.append(el);
    return el;
  }

  const shapes = {
    O: [[-.5, -.5], [.5, -.5], [-.5, .5], [.5, .5]],
    I: [[-1.5, 0], [-.5, 0], [.5, 0], [1.5, 0]],
    Z: [[-1, -.5], [0, -.5], [0, .5], [1, .5]],
    T: [[-1, -.5], [0, -.5], [1, -.5], [0, .5]],
    L: [[-.5, -1], [-.5, 0], [-.5, 1], [.5, 1]],
  };

  function addPiece(parent, kind, x, y, size, angle = 0, mirror = false, cls = 'comparison-piece') {
    const g = svgEl('g', { transform: `translate(${x} ${y}) rotate(${angle})`, 'data-kind': kind });
    shapes[kind].forEach(([cx, cy]) => {
      g.append(svgEl('rect', {
        x: (mirror ? -cx : cx) * size - size / 2,
        y: cy * size - size / 2,
        width: size,
        height: size,
        class: cls,
      }));
    });
    parent.append(g);
    return g;
  }

  document.querySelectorAll('[data-mini-piece]').forEach(container => {
    const svg = svgEl('svg', { viewBox: '0 0 56 44', 'aria-hidden': 'true' });
    addPiece(svg, container.dataset.miniPiece, 28, 22, 10);
    container.append(svg);
  });

  /* Monochrome Silent-Cinema Emblem: Epistemic Rotation -> Multi-Contour Gaze -> Vertical Z-Axis */
  function buildCoverCanvas() {
    const svg = $('cover-canvas');
    if (!svg) return;

    // Outer engraved lantern plate frame
    svg.append(svgEl('rect', {
      x: 14, y: 12, width: 320, height: 492,
      fill: 'rgba(242,239,231,0.025)', stroke: 'rgba(242,239,231,0.28)', 'stroke-width': 1,
    }));
    svg.append(svgEl('path', {
      d: 'M14 30V12H32 M316 12H334V30 M14 486V504H32 M316 504H334V486',
      fill: 'none', stroke: '#f2efe7', 'stroke-width': 2,
    }));

    const grid = svgEl('g', { opacity: '0.11', stroke: '#aba69b', 'stroke-width': '0.8' });
    for (let x = 54; x <= 294; x += 48) grid.append(svgEl('line', { x1: x, x2: x, y1: 28, y2: 488 }));
    for (let y = 56; y <= 464; y += 48) grid.append(svgEl('line', { x1: 30, x2: 318, y1: y, y2: y }));
    svg.append(grid);

    // 1. Upper Register: Epistemic Rotating Tetris Piece
    const tetrisGroup = svgEl('g', { transform: 'translate(174 106)' });
    [[-1, 0], [0, 0], [1, 0], [0, 1]].forEach(([cx, cy], idx) => {
      tetrisGroup.append(svgEl('rect', {
        x: cx * 28 - 13, y: cy * 28 - 13, width: 26, height: 26,
        fill: idx === 3 ? '#f2efe7' : 'rgba(242,239,231,0.14)',
        stroke: '#f2efe7', 'stroke-width': '1.6',
      }));
    });
    svg.append(tetrisGroup);

    // 2. Middle Register: Cézanne's Vibrating Multi-Contour Ring
    const contourGroup = svgEl('g', { transform: 'translate(174 256)' });
    const contours = [
      { dx: -4, dy: -2, r: 52, op: 0.35, w: 1.1 },
      { dx: 4, dy: 2, r: 52, op: 0.45, w: 1.2 },
      { dx: 0, dy: -3, r: 50, op: 0.32, w: 1.0 },
      { dx: 0, dy: 0, r: 52, op: 0.88, w: 1.8 },
    ].map(c => {
      const circle = svgEl('circle', {
        cx: c.dx, cy: c.dy, r: c.r,
        fill: 'none', stroke: '#f2efe7', 'stroke-opacity': c.op, 'stroke-width': c.w,
      });
      contourGroup.append(circle);
      return { el: circle, ...c };
    });
    contourGroup.append(svgEl('circle', { cx: 0, cy: 0, r: 4.5, fill: '#f2efe7' }));
    svg.append(contourGroup);

    // 3. Lower Register: 2D Coupling Plane + Vertical Transcendental Axis
    svg.append(svgEl('polygon', {
      points: '174,386 282,428 174,470 66,428',
      fill: 'rgba(242,239,231,0.07)', stroke: '#aba69b', 'stroke-width': '1.3',
    }));
    svg.append(svgEl('line', {
      x1: 112, y1: 428, x2: 236, y2: 428,
      stroke: 'rgba(242,239,231,0.45)', 'stroke-width': '1', 'stroke-dasharray': '3 4',
    }));
    // Split vertical axis cleanly above and below the middle contour ring
    svg.append(svgEl('line', {
      x1: 174, y1: 152, x2: 174, y2: 194,
      stroke: '#f2efe7', 'stroke-opacity': '0.52', 'stroke-width': '1.4', 'stroke-dasharray': '4 5',
    }));
    svg.append(svgEl('line', {
      x1: 174, y1: 318, x2: 174, y2: 428,
      stroke: '#f2efe7', 'stroke-opacity': '0.52', 'stroke-width': '1.4', 'stroke-dasharray': '4 5',
    }));
    [['I', 106], ['II', 256], ['III', 428]].forEach(([rn, ry]) => {
      const lbl = svgEl('text', {
        x: 34, y: ry + 6, fill: '#f6f3ec', 'font-family': 'Georgia, serif',
        'font-style': 'italic', 'font-size': '17', opacity: '0.94',
      }, rn);
      svg.append(lbl);
    });
    const axisBeacon = svgEl('polygon', {
      points: '174,344 183,356 174,368 165,356',
      fill: '#f2efe7', stroke: '#111110', 'stroke-width': '1.2',
    });
    svg.append(axisBeacon);

    const pulse = svgEl('circle', { cx: 174, cy: 428, r: 3.8, fill: '#f2efe7' });
    svg.append(pulse);

    coverState = { tetrisGroup, contours, axisBeacon, pulse };
  }

  function renderCover(elapsed) {
    if (!coverState) return;
    const step = Math.floor(elapsed / 1500) % 4;
    const sub = (elapsed % 1500) / 1500;
    const smooth = sub < 0.35 ? (sub / 0.35) * (sub / 0.35) * (3 - 2 * (sub / 0.35)) : 1;
    const angle = (step - 1 + smooth) * 90;
    coverState.tetrisGroup.setAttribute('transform', `translate(174 ${104 + Math.sin(elapsed * 0.002) * 4}) rotate(${angle})`);
    coverState.contours.forEach((c, i) => {
      const ox = c.dx + Math.sin(elapsed * 0.0026 + i * 1.5) * 2.2;
      const oy = c.dy + Math.cos(elapsed * 0.0022 + i * 1.3) * 2.0;
      c.el.setAttribute('cx', ox.toFixed(2));
      c.el.setAttribute('cy', oy.toFixed(2));
    });
    const p = (elapsed % 2800) / 2800;
    coverState.pulse.setAttribute('cy', String(426 - p * 104));
    coverState.pulse.setAttribute('opacity', String(Math.sin(p * Math.PI)));
    coverState.axisBeacon.setAttribute('opacity', String(0.65 + 0.35 * Math.sin(elapsed * 0.003)));
  }

  function buildIntroBoard() {
    const svg = $('intro-board');
    if (!svg) return;
    const cell = 20, x0 = 20, y0 = 20;
    for (let x = 0; x <= 10; x++) svg.append(svgEl('line', { x1: x0 + x * cell, x2: x0 + x * cell, y1: y0, y2: y0 + 400, stroke: '#343430', 'stroke-width': .5 }));
    for (let y = 0; y <= 20; y++) svg.append(svgEl('line', { x1: x0, x2: x0 + 200, y1: y0 + y * cell, y2: y0 + y * cell, stroke: '#343430', 'stroke-width': .5 }));
    const heights = [3, 3, 1, 2, 1, 4, 3, 2, 3, 3];
    heights.forEach((h, x) => {
      for (let n = 0; n < h; n++) svg.append(svgEl('rect', { x: x0 + x * cell + 1, y: y0 + (19 - n) * cell + 1, width: 18, height: 18, fill: n % 2 ? '#7d7d73' : '#a8a89c', stroke: '#c0c0b3', 'stroke-width': .5 }));
    });
    [[3, 16], [4, 16], [5, 16], [4, 17]].forEach(([x, y]) => svg.append(svgEl('rect', { x: x0 + x * cell + 2, y: y0 + y * cell + 2, width: 16, height: 16, fill: 'none', stroke: '#8f8f80', 'stroke-dasharray': '2 3' })));
    introPiece = svgEl('g');
    [[-1, 0], [0, 0], [1, 0], [0, 1]].forEach(([cx, cy]) => {
      introPiece.append(svgEl('rect', { x: cx * cell - 9, y: cy * cell - 9, width: 18, height: 18, fill: '#edece1', stroke: '#fff', 'stroke-width': .6 }));
    });
    svg.append(introPiece);
  }

  function renderIntroBoard(elapsed) {
    if (!introPiece) return;
    const cycle = (elapsed % 6400) / 6400;
    const row = 3 + Math.min(13, Math.floor(cycle * 15));
    const rot = cycle < 0.55 ? Math.floor(cycle * 10) * 90 : 0;
    introPiece.setAttribute('transform', `translate(${20 + 4 * 20 + 10} ${20 + row * 20 + 10}) rotate(${rot})`);
  }

  const revealShapes = {
    T: [[-1, -1], [0, -1], [1, -1], [0, 0]],
    I: [[0, -3], [0, -2], [0, -1], [0, 0]],
    Z: [[1, -2], [0, -1], [1, -1], [0, 0]],
    L: [[1, -2], [0, -2], [0, -1], [0, 0]],
  };
  function quarterTurn(cells, rotation) {
    return cells.map(([x, y]) => {
      for (let i = 0; i < rotation % 4; i++) [x, y] = [-y, x];
      return [x, y];
    });
  }
  function revealTimeline(kind, depth) {
    let row = depth - 1, rotation = 0;
    const frames = [{ time: 0, row, rotation, landed: false }];
    for (let time = 500; time <= 16000; time += 500) {
      if (time % 1000 === 0) row++;
      rotation = (rotation + 1) % 4;
      const maxY = Math.max(...quarterTurn(revealShapes[kind], rotation).map(c => c[1]));
      const landed = row + maxY >= 4;
      if (landed) row = 4 - maxY;
      frames.push({ time, row, rotation, landed });
      if (landed) return { frames, duration: time + 350 };
    }
    return { frames, duration: 16350 };
  }
  function addRevealBoard(svg, defs, x, top, kind, column, depth, id) {
    const size = 16, width = 160, height = 80;
    const initialSize = 12, initialX = x + 20, initialTop = top - 32;
    const initial = svgEl('g', { 'data-initial-state': id });
    revealShapes[kind].forEach(([cx, cy]) => {
      const row = depth - 1 + cy;
      initial.append(svgEl('rect', {
        x: initialX + (column + cx) * initialSize, y: initialTop + row * initialSize,
        width: initialSize, height: initialSize,
        class: row >= 0 ? 'initial-cell revealed' : 'initial-cell unrevealed',
      }));
    });
    initial.append(svgEl('line', { x1: initialX, x2: initialX + 120, y1: initialTop, y2: initialTop, class: 'initial-top-edge' }));
    svg.append(initial);
    const clip = svgEl('clipPath', { id: `board-clip-${id}` });
    clip.append(svgEl('rect', { x, y: top, width, height }));
    defs.append(clip);
    svg.append(svgEl('rect', { x, y: top, width, height, class: 'board-edge' }));
    for (let c = 1; c < 10; c++) svg.append(svgEl('line', { x1: x + c * size, x2: x + c * size, y1: top, y2: top + height, class: 'board-grid' }));
    for (let r = 1; r < 5; r++) svg.append(svgEl('line', { x1: x, x2: x + width, y1: top + r * size, y2: top + r * size, class: 'board-grid' }));
    for (let c = 0; c < 5; c++) addText(svg, x + c * size + size / 2, top + height + 15, String(c + 1), 'svg-mono reveal-colnumber', 'middle');
    const visible = svgEl('g', { 'clip-path': `url(#board-clip-${id})` });
    const piece = svgEl('g', { 'data-board': id, 'data-kind': kind });
    for (let n = 0; n < 4; n++) piece.append(svgEl('rect', { width: size, height: size, class: 'piece-cell' }));
    visible.append(piece);
    svg.append(visible);
    const timeline = revealTimeline(kind, depth);
    revealBoards.push({ piece, kind, column, x, top, size, ...timeline });
  }
  function buildRevealDiagram() {
    const svg = $('reveal-diagram');
    if (!svg) return;
    const defs = svgEl('defs');
    svg.append(defs);
    svg.append(svgEl('rect', { x: 1, y: 44, width: 1118, height: 354, class: 'diagram-outer' }));
    svg.append(svgEl('line', { x1: 640, x2: 640, y1: 4, y2: 398, class: 'diagram-outer' }));
    svg.append(svgEl('line', { x1: 1, x2: 1119, y1: 222, y2: 222, class: 'diagram-outer' }));
    addText(svg, 400, 24, 'ONE SQUARE VISIBLE', 'svg-mono reveal-column', 'middle');
    addText(svg, 880, 24, 'TWO SQUARES VISIBLE', 'svg-mono reveal-column', 'middle');
    addText(svg, 17, 74, 'INITIAL CUE', 'svg-mono reveal-colnumber');
    [['Identical in', 123], ['shape and', 146], ['position', 169], ['Identical in', 301], ['shape only', 324]].forEach(([text, y]) => addText(svg, 17, y, text, 'svg-serif reveal-rowlabel'));
    addRevealBoard(svg, defs, 190, 116, 'T', 4, 1, 'a1');
    addRevealBoard(svg, defs, 430, 116, 'I', 4, 1, 'a2');
    addRevealBoard(svg, defs, 670, 116, 'L', 4, 2, 'b1');
    addRevealBoard(svg, defs, 910, 116, 'I', 4, 2, 'b2');
    addRevealBoard(svg, defs, 190, 294, 'Z', 3, 1, 'c1');
    addRevealBoard(svg, defs, 430, 294, 'T', 4, 1, 'c2');
    addRevealBoard(svg, defs, 670, 294, 'L', 3, 2, 'd1');
    addRevealBoard(svg, defs, 910, 294, 'I', 4, 2, 'd2');
  }
  function renderReveal(elapsed) {
    revealBoards.forEach(board => {
      const time = elapsed % board.duration;
      const frame = board.frames.findLast(f => f.time <= time);
      const coords = quarterTurn(revealShapes[board.kind], frame.rotation);
      coords.forEach(([x, y], i) => {
        const rect = board.piece.children[i];
        rect.setAttribute('x', board.x + (board.column + x) * board.size);
        rect.setAttribute('y', board.top + (frame.row + y) * board.size);
      });
    });
  }

  function shuffled(items) {
    for (let i = items.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [items[i], items[j]] = [items[j], items[i]];
    }
    return items;
  }
  function newPairs() {
    const differences = shuffled(Array.from({ length: 16 }, (_, i) => [0, 90, 180][i % 3]));
    const relations = shuffled(Array.from({ length: 16 }, (_, i) => i < 8));
    const kinds = shuffled(Array.from({ length: 16 }, (_, i) => i < 8 ? 'L' : 'Z'));
    pairs = differences.map((delta, i) => ({ kind: kinds[i], delta, initial: 90 * Math.floor(Math.random() * 4), mirror: relations[i] }));
    movingPairs.length = 0;
    ['mental-grid', 'physical-grid'].forEach(id => {
      const svg = $(id);
      if (!svg) return;
      svg.replaceChildren();
      const defs = svgEl('defs');
      [false, true].forEach(inverse => {
        const pattern = svgEl('pattern', { id: `${id}-dots-${inverse}`, width: 5, height: 5, patternUnits: 'userSpaceOnUse' });
        pattern.append(svgEl('circle', { cx: 2.5, cy: 2.5, r: .65, fill: inverse ? '#f3f1eb' : '#141412', opacity: .22 }));
        defs.append(pattern);
      });
      svg.append(defs);
      pairs.forEach((pair, i) => {
        const col = i % 4, row = Math.floor(i / 4);
        const x = col * 138, y = row * 112;
        const inverse = (col + row) % 2 === 1;
        const wrapper = svgEl('g', { class: `pop-cell${inverse ? ' inverse' : ''}` });
        wrapper.append(svgEl('rect', { x, y, width: 138, height: 112, class: 'pop-cell-background' }));
        if (i % 3 !== 1) wrapper.append(svgEl('rect', { x, y, width: 138, height: 112, fill: `url(#${id}-dots-${inverse})` }));
        const left = addPiece(wrapper, pair.kind, x + 36, y + 56, 15.5, pair.initial);
        addPiece(wrapper, pair.kind, x + 102, y + 56, 15.5, pair.initial + pair.delta, pair.mirror);
        wrapper.append(svgEl('rect', { x, y, width: 138, height: 112, class: 'pop-cell-edge' }));
        if (id === 'physical-grid') movingPairs.push({ el: left, x: x + 36, y: y + 56, ...pair });
        svg.append(wrapper);
      });
    });
    resetAnimation();
  }
  function renderComparison(elapsed) {
    const rotation = elapsed * 90 / 1000;
    movingPairs.forEach(pair => {
      const angle = pair.initial + rotation;
      pair.el.setAttribute('transform', `translate(${pair.x} ${pair.y}) rotate(${angle})`);
    });
  }

  function slideHasSvgMotion(slide) {
    if (!slide) return false;
    return Boolean(
      slide.querySelector('#cover-canvas, #intro-board, #reveal-diagram, #physical-grid') ||
      slide.dataset.mindScene ||
      slide.dataset.cezanneScene ||
      slide.dataset.phenomScene
    );
  }

  function updatePlaybackButtons() {
    const revealPause = $('reveal-pause');
    if (revealPause) {
      revealPause.textContent = clock.paused ? 'PLAY' : 'PAUSE';
      revealPause.setAttribute('aria-pressed', String(clock.paused));
    }
    const pbState = document.querySelector('.playback-state');
    if (pbState) pbState.textContent = clock.paused ? 'PAUSED' : 'LOOPING';

    const toggle = $('animation-toggle');
    const animated = slideHasSvgMotion(slides[current]);
    toggle.hidden = !animated;
    toggle.textContent = clock.paused ? '▶' : 'Ⅱ';
    toggle.setAttribute('aria-pressed', String(clock.paused));
    toggle.setAttribute('aria-label', clock.paused ? 'Play animation' : 'Pause animation');
    toggle.title = clock.paused ? 'Play animation (P)' : 'Pause animation (P)';
  }

  function renderActiveModules(slide, elapsed) {
    if (!slide) return;
    if (slide.querySelector('#cover-canvas')) renderCover(elapsed);
    if (slide.querySelector('#intro-board')) renderIntroBoard(elapsed);
    if (slide.querySelector('#reveal-diagram')) renderReveal(elapsed);
    if (slide.querySelector('#physical-grid')) renderComparison(elapsed);
    window.ExtendedMind?.render(slide, elapsed);
    window.CezanneScenes?.render(slide, elapsed);
    window.PhenomScenes?.render(slide, elapsed);
  }

  function resetAnimation() {
    clock.elapsed = 0;
    clock.paused = false;
    lastFrame = performance.now();
    updatePlaybackButtons();
    renderCover(0);
    renderIntroBoard(0);
    renderReveal(0);
    renderComparison(0);
    renderActiveModules(slides[current], 0);
  }

  function togglePause() {
    clock.paused = !clock.paused;
    updatePlaybackButtons();
    lastFrame = performance.now();
  }

  function resize() {
    const scale = Math.min(window.innerWidth / 1280, window.innerHeight / 720);
    $('deck').style.transform = `translate(-50%, -50%) scale(${scale})`;
  }

  function goTo(index, replace = false) {
    current = Math.max(0, Math.min(slides.length - 1, index));
    slides.forEach((slide, i) => {
      slide.classList.toggle('active', i === current);
      slide.setAttribute('aria-hidden', String(i !== current));
      slide.inert = i !== current;
    });
    const isDark = slides[current].dataset.era === 'dark';
    $('deck').classList.toggle('is-dark', isDark);
    $('deck').classList.toggle('is-light', !isDark);
    $('page-number').textContent = `${String(current + 1).padStart(2, '0')} / ${String(slides.length).padStart(2, '0')}`;
    $('progress').style.width = `${(current + 1) / slides.length * 100}%`;
    $('previous').disabled = current === 0;
    $('next').disabled = current === slides.length - 1;
    [...$('slide-dots').children].forEach((dot, i) => dot.setAttribute('aria-current', String(current === i)));
    const noteEl = slides[current].querySelector('.speaker-notes');
    $('notes-content').textContent = noteEl ? noteEl.textContent : '';
    const paper = slides[current].dataset.paper || null;
    $('paper-link').hidden = !paper;
    if (paper) $('paper-link').href = paper;
    document.title = `${current + 1}. ${slides[current].dataset.title} — 缔造现代 · Paths to Modernity`;
    const hash = `#slide=${current + 1}`;
    if (replace) history.replaceState(null, '', hash);
    else if (location.hash !== hash) history.pushState(null, '', hash);
    resetAnimation();
  }

  function fromHash() {
    const n = Number((location.hash.match(/slide=(\d+)/) || [])[1] || 1);
    goTo(n - 1, true);
  }

  function toggleNotes(force) {
    const show = force ?? $('notes-panel').hidden;
    $('notes-panel').hidden = !show;
    $('notes-toggle').setAttribute('aria-expanded', String(show));
  }

  async function toggleFullscreen() {
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else await document.documentElement.requestFullscreen();
    } catch { /* Embedded viewer fallback */ }
  }

  let prevAct = null;
  slides.forEach((slide, i) => {
    const dot = document.createElement('button');
    const act = slide.dataset.act;
    dot.className = `slide-dot${prevAct !== null && act !== prevAct ? ' act-start' : ''}`;
    prevAct = act;
    dot.setAttribute('aria-label', `Slide ${i + 1}: ${slide.dataset.title}`);
    dot.addEventListener('click', () => goTo(i));
    $('slide-dots').append(dot);
  });

  $('previous').addEventListener('click', () => goTo(current - 1));
  $('next').addEventListener('click', () => goTo(current + 1));
  $('notes-toggle').addEventListener('click', () => toggleNotes());
  $('notes-close').addEventListener('click', () => toggleNotes(false));
  $('fullscreen').addEventListener('click', toggleFullscreen);
  $('animation-toggle').addEventListener('click', togglePause);
  $('reveal-pause')?.addEventListener('click', togglePause);
  $('reveal-reset')?.addEventListener('click', resetAnimation);

  document.querySelectorAll('[data-figure]').forEach(button => button.addEventListener('click', () => {
    $('figure-image').src = button.dataset.figure;
    $('figure-image').alt = button.dataset.caption;
    $('figure-caption').textContent = button.dataset.caption;
    $('figure-dialog').showModal();
  }));
  $('figure-close').addEventListener('click', () => $('figure-dialog').close());
  $('figure-dialog').addEventListener('click', event => { if (event.target === $('figure-dialog')) $('figure-dialog').close(); });

  document.addEventListener('keydown', event => {
    if ($('figure-dialog').open || event.ctrlKey || event.metaKey || event.altKey) return;
    if (event.target.matches('button,a,input,textarea') && [' ', 'Enter'].includes(event.key)) return;
    if (['ArrowRight', 'ArrowDown', 'PageDown', ' '].includes(event.key)) { event.preventDefault(); goTo(current + 1); }
    else if (['ArrowLeft', 'ArrowUp', 'PageUp', 'Backspace'].includes(event.key)) { event.preventDefault(); goTo(current - 1); }
    else if (event.key === 'Home') { event.preventDefault(); goTo(0); }
    else if (event.key === 'End') { event.preventDefault(); goTo(slides.length - 1); }
    else if (event.key.toLowerCase() === 'f') toggleFullscreen();
    else if (event.key.toLowerCase() === 'n') toggleNotes();
    else if (event.key.toLowerCase() === 'p' && slideHasSvgMotion(slides[current])) togglePause();
    else if (event.key.toLowerCase() === 'r' && slideHasSvgMotion(slides[current])) resetAnimation();
    else if (event.key.toLowerCase() === 'g' && slides[current].querySelector('#physical-grid')) newPairs();
    else if (event.key === 'Escape') toggleNotes(false);
  });

  window.addEventListener('resize', resize);
  window.addEventListener('popstate', fromHash);
  window.addEventListener('hashchange', fromHash);
  document.addEventListener('visibilitychange', () => { lastFrame = performance.now(); });

  window.addEventListener('beforeprint', () => slides.forEach(slide => renderActiveModules(slide, 4200)));
  window.addEventListener('afterprint', () => renderActiveModules(slides[current], clock.elapsed));

  function tick(now) {
    const delta = now - lastFrame;
    lastFrame = now;
    const active = slides[current];
    if (!document.hidden && !clock.paused && !$('figure-dialog').open && slideHasSvgMotion(active)) {
      clock.elapsed += delta;
    }
    renderActiveModules(active, clock.elapsed);
    requestAnimationFrame(tick);
  }

  window.ExtendedMind?.build();
  window.CezanneScenes?.build();
  window.PhenomScenes?.build();
  buildCoverCanvas();
  buildIntroBoard();
  buildRevealDiagram();
  newPairs();
  updatePlaybackButtons();
  resize();
  fromHash();
  requestAnimationFrame(tick);
})();
