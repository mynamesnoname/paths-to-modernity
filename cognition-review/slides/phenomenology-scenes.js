/* Monochrome Archival Lantern Plates for Modernity Crisis, Postmodernity, Late Merleau-Ponty, Husserl & AI Proofs */
(() => {
  'use strict';
  const NS = 'http://www.w3.org/2000/svg';
  const scenes = new Map();

  const M = {
    paper: '#f3f1eb',
    washLight: '#e5e2d8',
    washMid: '#ccc7ba',
    washDark: '#8f8b80',
    charcoal: '#34332f',
    ink: '#141412',
    rule: '#aba699',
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
      markerWidth: 5.5, markerHeight: 5.5, orient: 'auto-start-reverse',
    });
    el(m, 'path', { d: 'M1 1.5L8.5 5L1 8.5', fill: 'none', stroke: M.ink, 'stroke-width': 1.5, 'stroke-linecap': 'round' });

    const grain = el(defs, 'pattern', { id: `${svg.id}-dots`, width: 6, height: 6, patternUnits: 'userSpaceOnUse' });
    el(grain, 'circle', { cx: 2, cy: 2, r: 0.65, fill: M.ink, opacity: 0.2 });

    const hatch = el(defs, 'pattern', { id: `${svg.id}-hatch`, width: 6, height: 6, patternUnits: 'userSpaceOnUse', patternTransform: 'rotate(35)' });
    el(hatch, 'line', { x1: 0, y1: 0, x2: 0, y2: 6, stroke: M.ink, 'stroke-width': 1.1, opacity: 0.28 });
    return defs;
  }

  function plate(p, x, y, w, h, title) {
    const pg = g(p, x, y);
    el(pg, 'rect', { x: 0, y: 0, width: w, height: h, fill: 'rgba(230,226,216,0.34)', stroke: M.rule, 'stroke-width': 1 });
    el(pg, 'path', {
      d: `M0 16V0H16 M${w - 16} 0H${w}V16 M0 ${h - 16}V${h}H16 M${w - 16} ${h}H${w}V${h - 16}`,
      fill: 'none', stroke: M.ink, 'stroke-width': 2,
    });
    if (title) el(pg, 'text', { x: 18, y: 27, class: 'ph-kicker', 'text-anchor': 'start' }, title);
    return pg;
  }

  function along(dot, pathEl, u, visible = true) {
    const pt = pathEl.getPointAtLength(pathEl.getTotalLength() * clamp(u));
    dot.setAttribute('cx', pt.x);
    dot.setAttribute('cy', pt.y);
    dot.setAttribute('opacity', visible ? '1' : '0');
  }

  /* 1. PROLOGUE: INDIVIDUAL CRISIS OF MODERNITY & 1839 CAMERA -> MUSÉE D'ORSAY */
  function buildCrisis(svg) {
    const root = g(svg);

    // Left Plate: Simmel's Objective Culture Flood vs Finite Human Hourglass
    const left = plate(root, 4, 8, 542, 420, '01 · SIMMEL & BENJAMIN · ATTENTION OVERLOAD');
    el(left, 'rect', { x: 24, y: 46, width: 494, height: 320, fill: `url(#${svg.id}-dots)` });

    // Wide chute pouring sheets into narrow hourglass neck
    el(left, 'path', { d: 'M86 64 L246 218 L246 246 L146 346 M456 64 L296 218 L296 246 L396 346', fill: 'none', stroke: M.ink, 'stroke-width': 2 });
    el(left, 'text', { x: 271, y: 62, class: 'ph-kicker', 'text-anchor': 'middle' }, 'EXPONENTIAL MACHINE OUTPUT');

    const sheets = Array.from({ length: 9 }, (_, i) => {
      const sg = g(left);
      el(sg, 'rect', { x: -20, y: -12, width: 40, height: 24, fill: M.paper, stroke: M.ink, 'stroke-width': 1.4 });
      el(sg, 'line', { x1: -12, y1: -4, x2: 12, y2: -4, stroke: M.charcoal, 'stroke-width': 1.2 });
      el(sg, 'line', { x1: -12, y1: 4, x2: 6, y2: 4, stroke: M.charcoal, 'stroke-width': 1.2 });
      return { sg, offset: i / 9, lane: (i % 3) - 1 };
    });

    el(left, 'circle', { cx: 271, cy: 298, r: 22, fill: M.paper, stroke: M.ink, 'stroke-width': 2 });
    el(left, 'circle', { cx: 271, cy: 298, r: 5, fill: M.ink });
    el(left, 'text', { x: 271, y: 344, class: 'ph-kicker', 'text-anchor': 'middle' }, 'FINITE HUMAN GAZE');
    el(left, 'text', { x: 271, y: 396, class: 'ph-italic', 'text-anchor': 'middle' }, 'Process compressed; Erfahrung & judgment lost.');

    // Right Plate: 1839 Daguerreotype Camera Shock -> Musée d'Orsay Modernity
    const right = plate(root, 586, 8, 542, 420, '02 · 1839 CAMERA SHOCK → PATHS TO MODERNITY');
    el(right, 'rect', { x: 24, y: 46, width: 494, height: 320, fill: `url(#${svg.id}-dots)` });

    // Vintage 1839 Bellows Camera on Left of Plate 2
    const cam = g(right, 128, 206);
    el(cam, 'rect', { x: -52, y: -38, width: 48, height: 76, fill: M.ink });
    el(cam, 'polygon', { points: '-4,-32 34,-22 34,22 -4,32', fill: M.washMid, stroke: M.ink, 'stroke-width': 1.8 });
    el(cam, 'rect', { x: 34, y: -16, width: 16, height: 32, fill: M.paper, stroke: M.ink, 'stroke-width': 2 });
    el(cam, 'path', { d: 'M-16 38 L-48 112 M-8 38 L0 116 M4 38 L42 112', stroke: M.ink, 'stroke-width': 2.2 });
    el(right, 'text', { x: 128, y: 344, class: 'ph-kicker', 'text-anchor': 'middle' }, 'FORMALIZABLE COPY');

    // Arrow of Liberation
    const arrowPath = el(right, 'path', { d: 'M196 206 H294', fill: 'none', stroke: M.ink, 'stroke-width': 2, 'marker-end': `url(#${svg.id}-arr)` });
    const spark = el(right, 'circle', { r: 4.5, fill: M.ink });

    // Modern Multi-Contour Living Motif on Right of Plate 2
    const motif = g(right, 404, 202);
    el(motif, 'rect', { x: -72, y: -82, width: 144, height: 164, fill: M.paper, stroke: M.ink, 'stroke-width': 2 });
    const rings = [-5, 0, 5].map((off, idx) => el(motif, 'circle', {
      cx: off, cy: idx * 2 - 6, r: 38,
      fill: idx === 0 ? M.washMid : 'none',
      stroke: M.ink, 'stroke-width': idx === 1 ? 2 : 1.1,
    }));
    el(motif, 'path', { d: 'M-48 48 L48 38', stroke: M.ink, 'stroke-width': 2 });
    el(right, 'text', { x: 404, y: 344, class: 'ph-kicker', 'text-anchor': 'middle' }, '缔造现代 · NEW VISION');
    el(right, 'text', { x: 271, y: 396, class: 'ph-italic', 'text-anchor': 'middle' }, 'Machines take repetition; humans forge new meaning.');

    return elapsed => {
      const base = (elapsed % 4500) / 4500;
      sheets.forEach(s => {
        const p = (base + s.offset) % 1;
        const x = 271 + s.lane * (1 - p * 0.86) * 120;
        const y = 78 + p * 162;
        s.sg.setAttribute('transform', `translate(${x} ${y}) rotate(${Math.sin(p * 8 + s.offset * 6) * 14}) scale(${1 - p * 0.35})`);
        s.sg.setAttribute('opacity', String(p < 0.88 ? 1 : (1 - p) * 8));
      });
      along(spark, arrowPath, (elapsed % 2400) / 2400, true);
      rings.forEach((r, i) => {
        r.setAttribute('transform', `translate(${Math.sin(elapsed * 0.003 + i * 2) * 3} ${Math.cos(elapsed * 0.0025 + i) * 2})`);
      });
    };
  }

  /* 1B. SLIDE 19: 2D COORDINATE PLANE OF AGENT TOOLS & MEMORY */
  function buildPlane2D(svg) {
    const root = g(svg);
    const frame = plate(root, 16, 8, 1100, 420, 'I · THE 2D COUPLED COGNITIVE PLANE · KIRSH & MAGLIO × CLARK & CHALMERS');
    el(frame, 'rect', { x: 26, y: 44, width: 1048, height: 344, fill: `url(#${svg.id}-dots)` });

    const cx = 550, cy = 216;

    // Subtle quadrant grid frames
    el(frame, 'rect', { x: 118, y: 66, width: 864, height: 300, fill: 'rgba(243,241,235,0.56)', stroke: M.rule, 'stroke-width': 1 });

    // Quadrant corner annotations (subtle architectural watermarks)
    el(frame, 'text', { x: 138, y: 90, class: 'ph-note', 'text-anchor': 'start' }, 'Spatial UI · Epistemic Probes');
    el(frame, 'text', { x: 962, y: 90, class: 'ph-note', 'text-anchor': 'end' }, 'CLI / API · World Mutation');
    el(frame, 'text', { x: 138, y: 352, class: 'ph-note', 'text-anchor': 'start' }, 'Mental Rotation · Inner Hypothesis');
    el(frame, 'text', { x: 962, y: 352, class: 'ph-note', 'text-anchor': 'end' }, 'Motor Intent · Direct Execution');

    // Orthogonal X-Axis (Epistemic <-> Pragmatic Action) & Y-Axis (Internal <-> External Core)
    el(frame, 'path', {
      d: `M224 ${cy} H876`,
      fill: 'none', stroke: M.ink, 'stroke-width': 2.5,
      'marker-start': `url(#${svg.id}-arr)`, 'marker-end': `url(#${svg.id}-arr)`,
    });
    el(frame, 'path', {
      d: `M${cx} 330 V102`,
      fill: 'none', stroke: M.ink, 'stroke-width': 2.5,
      'marker-start': `url(#${svg.id}-arr)`, 'marker-end': `url(#${svg.id}-arr)`,
    });

    // Four Axis Pole Cartouches
    // Left Pole: Epistemic Action
    el(frame, 'rect', { x: 38, y: cy - 28, width: 180, height: 56, fill: M.paper, stroke: M.ink, 'stroke-width': 1.8 });
    el(frame, 'text', { x: 128, y: cy - 5, class: 'ph-kicker', 'text-anchor': 'middle' }, 'EPISTEMIC ACTION');
    el(frame, 'text', { x: 128, y: cy + 15, class: 'ph-note', 'text-anchor': 'middle' }, 'Uncover & simplify');

    // Right Pole: Pragmatic Action
    el(frame, 'rect', { x: 882, y: cy - 28, width: 180, height: 56, fill: M.paper, stroke: M.ink, 'stroke-width': 1.8 });
    el(frame, 'text', { x: 972, y: cy - 5, class: 'ph-kicker', 'text-anchor': 'middle' }, 'PRAGMATIC ACTION');
    el(frame, 'text', { x: 972, y: cy + 15, class: 'ph-note', 'text-anchor': 'middle' }, 'Advance physical goal');

    // Top Pole: External Cognitive Core
    el(frame, 'rect', { x: cx - 148, y: 48, width: 296, height: 48, fill: M.paper, stroke: M.ink, 'stroke-width': 1.8 });
    el(frame, 'text', { x: cx, y: 69, class: 'ph-kicker', 'text-anchor': 'middle' }, 'EXTERNAL COGNITIVE CORE');
    el(frame, 'text', { x: cx, y: 86, class: 'ph-note', 'text-anchor': 'middle' }, 'Persistent Store · Standing Records');

    // Bottom Pole: Internal Cognitive Core
    el(frame, 'rect', { x: cx - 148, y: 336, width: 296, height: 48, fill: M.paper, stroke: M.ink, 'stroke-width': 1.8 });
    el(frame, 'text', { x: cx, y: 357, class: 'ph-kicker', 'text-anchor': 'middle' }, 'INTERNAL COGNITIVE CORE');
    el(frame, 'text', { x: cx, y: 374, class: 'ph-note', 'text-anchor': 'middle' }, 'Biological Attention · Live Context');

    // Horizontal Bridge: TOOL USE linking Epistemic <-> Pragmatic Action
    const toolTrack = el(frame, 'path', {
      d: `M246 ${cy} C360 ${cy - 72} 740 ${cy - 72} 854 ${cy}`,
      fill: 'none', stroke: M.charcoal, 'stroke-width': 1.6, 'stroke-dasharray': '6 5',
    });
    const toolTrackReturn = el(frame, 'path', {
      d: `M854 ${cy} C740 ${cy + 72} 360 ${cy + 72} 246 ${cy}`,
      fill: 'none', stroke: M.charcoal, 'stroke-width': 1.6, 'stroke-dasharray': '6 5',
    });

    // Left & Right Tool Use Badges along X-Axis
    el(frame, 'rect', { x: 256, y: cy - 18, width: 196, height: 36, fill: M.ink });
    el(frame, 'text', { x: 354, y: cy + 4, class: 'ph-invert', 'text-anchor': 'middle' }, 'TOOL USE · PROBE');

    el(frame, 'rect', { x: 648, y: cy - 18, width: 196, height: 36, fill: M.ink });
    el(frame, 'text', { x: 746, y: cy + 4, class: 'ph-invert', 'text-anchor': 'middle' }, 'TOOL USE · EXECUTE');

    // Vertical Coupling Loop: MEMORY SAVE & UPDATE sustaining Reliable Coupling
    const memSavePath = el(frame, 'path', {
      d: `M${cx - 42} 330 C${cx - 86} 266 ${cx - 86} 166 ${cx - 42} 102`,
      fill: 'none', stroke: M.ink, 'stroke-width': 1.9,
    });
    const memRecallPath = el(frame, 'path', {
      d: `M${cx + 42} 102 C${cx + 86} 166 ${cx + 86} 266 ${cx + 42} 330`,
      fill: 'none', stroke: M.ink, 'stroke-width': 1.9,
    });

    // Labels for Memory Save/Update (left of Y-axis) & Recall/Association (right of Y-axis)
    el(frame, 'rect', { x: cx - 274, y: 110, width: 198, height: 48, fill: M.paper, stroke: M.rule, 'stroke-width': 1 });
    el(frame, 'text', { x: cx - 175, y: 131, class: 'ph-kicker', 'text-anchor': 'middle' }, 'MEMORY SAVE & UPDATE');
    el(frame, 'text', { x: cx - 175, y: 150, class: 'ph-note', 'text-anchor': 'middle' }, 'Prediction-Error Filter ↑');

    el(frame, 'rect', { x: cx + 76, y: 274, width: 178, height: 48, fill: M.paper, stroke: M.rule, 'stroke-width': 1 });
    el(frame, 'text', { x: cx + 165, y: 295, class: 'ph-kicker', 'text-anchor': 'middle' }, 'RELIABLE COUPLING');
    el(frame, 'text', { x: cx + 165, y: 314, class: 'ph-note', 'text-anchor': 'middle' }, 'Hebbian Recall ↓');

    // Center Coupling Hub at Origin
    const hubRing = el(frame, 'circle', { cx, cy, r: 48, fill: M.paper, stroke: M.ink, 'stroke-width': 2.2 });
    el(frame, 'circle', { cx, cy, r: 42, fill: 'none', stroke: M.charcoal, 'stroke-width': 1, 'stroke-dasharray': '3 3' });
    el(frame, 'text', { x: cx, y: cy - 2, class: 'ph-kicker', 'text-anchor': 'middle' }, 'COUPLED');
    el(frame, 'text', { x: cx, y: cy + 14, class: 'ph-note', 'text-anchor': 'middle' }, 'LOOP');

    // Animated shuttles along X (Tool Use) and Y (Memory Coupling)
    const toolDot1 = el(frame, 'circle', { r: 5.5, fill: M.ink, stroke: M.paper, 'stroke-width': 1.5 });
    const toolDot2 = el(frame, 'circle', { r: 5.5, fill: M.paper, stroke: M.ink, 'stroke-width': 2 });
    const memDotUp = el(frame, 'circle', { r: 5.5, fill: M.ink, stroke: M.paper, 'stroke-width': 1.5 });
    const memDotDown = el(frame, 'circle', { r: 5.5, fill: M.paper, stroke: M.ink, 'stroke-width': 2 });

    return elapsed => {
      const tx = (elapsed % 4800) / 4800;
      const ty = (elapsed % 3800) / 3800;
      along(toolDot1, toolTrack, tx, true);
      along(toolDot2, toolTrackReturn, tx, true);
      along(memDotUp, memSavePath, ty, true);
      along(memDotDown, memRecallPath, ty, true);
      hubRing.setAttribute('r', String(48 + Math.sin(elapsed * 0.003) * 1.5));
    };
  }

  /* 1C. SLIDE 20: THE TWO CRACKS IN THE 2D COUPLING PLANE */
  function buildTwoCracks(svg) {
    const root = g(svg);

    // Left Plate: Crack I — Automatic Endorsement (Twin Otto's 51st Street Trap)
    const left = plate(root, 4, 8, 542, 420, '01 · CRACK I · AUTOMATIC ENDORSEMENT');
    el(left, 'rect', { x: 24, y: 46, width: 494, height: 312, fill: `url(#${svg.id}-dots)` });

    // Fluent AI Scroll on Left
    const doc = g(left, 116, 186);
    el(doc, 'rect', { x: -70, y: -88, width: 140, height: 168, fill: M.paper, stroke: M.ink, 'stroke-width': 2 });
    [-62, -44, -26, 30, 48].forEach((ly, idx) => {
      el(doc, 'line', { x1: -48, y1: ly, x2: idx % 2 ? 34 : 48, y2: ly, stroke: M.charcoal, 'stroke-width': 1.6 });
    });
    // Hidden unverified 51st Street error line
    el(doc, 'rect', { x: -58, y: -11, width: 116, height: 28, fill: M.ink });
    el(doc, 'text', { x: 0, y: 7, class: 'ph-invert', 'text-anchor': 'middle' }, '51ST STREET');
    el(left, 'text', { x: 116, y: 294, class: 'ph-kicker', 'text-anchor': 'middle' }, 'FLUENT AI OUTPUT');

    // Arrow + Reflexive "AGREE" Stamp
    const endorsePath = el(left, 'path', { d: 'M192 186 H334', fill: 'none', stroke: M.ink, 'stroke-width': 2, 'marker-end': `url(#${svg.id}-arr)` });
    const stampG = g(left, 265, 132);
    el(stampG, 'rect', { x: -48, y: -18, width: 96, height: 34, fill: M.paper, stroke: M.ink, 'stroke-width': 2.2 });
    el(stampG, 'text', { x: 0, y: 3, class: 'ph-kicker', 'text-anchor': 'middle' }, 'AGREE ✓');

    // Polluted Standing Store + Jagged Fracture Line
    const store = g(left, 416, 186);
    el(store, 'rect', { x: -72, y: -74, width: 144, height: 148, fill: M.washMid, stroke: M.ink, 'stroke-width': 2.2 });
    el(store, 'path', {
      d: 'M-18 -74 L6 -28 L-14 6 L16 42 L-6 74',
      fill: 'none', stroke: M.ink, 'stroke-width': 2.6,
    });
    el(store, 'rect', { x: -60, y: -15, width: 120, height: 30, fill: M.paper, stroke: M.ink, 'stroke-width': 1.6 });
    el(store, 'text', { x: 0, y: 4, class: 'ph-kicker', 'text-anchor': 'middle' }, 'LOCKED FLAW');
    el(left, 'text', { x: 416, y: 294, class: 'ph-kicker', 'text-anchor': 'middle' }, 'SHARED STATE');

    el(left, 'text', { x: 271, y: 342, class: 'ph-note', 'text-anchor': 'middle' }, 'Twin Otto Trap: an active AI writes on our behalf');
    el(left, 'text', { x: 271, y: 396, class: 'ph-italic', 'text-anchor': 'middle' }, 'Reflexive “Agree” turns coupling into pseudo-consent.');

    // Right Plate: Crack II — Outsourcing Subjectivity ("Speak Human" Model-Hopping -> Das Glatte)
    const right = plate(root, 586, 8, 542, 420, '02 · CRACK II · OUTSOURCING SUBJECTIVITY');
    el(right, 'rect', { x: 24, y: 46, width: 494, height: 312, fill: `url(#${svg.id}-dots)` });

    el(right, 'text', { x: 271, y: 78, class: 'ph-italic', 'text-anchor': 'middle' }, '“Why won’t this model speak human?”');

    // Model-hopping chain: DeepSeek -> Qwen -> ChatGPT -> Claude -> Gemini
    const models = [
      [82, 'DeepSeek'], [177, 'Qwen'], [271, 'ChatGPT'], [365, 'Claude'], [460, 'Gemini'],
    ];
    const modelBoxes = models.map(([mx, name], idx) => {
      if (idx < models.length - 1) {
        el(right, 'line', {
          x1: mx + 36, y1: 122, x2: models[idx + 1][0] - 37, y2: 122,
          stroke: M.ink, 'stroke-width': 1.5, 'marker-end': `url(#${svg.id}-arr)`,
        });
      }
      const mg = g(right, mx, 122);
      const box = el(mg, 'rect', { x: -35, y: -16, width: 70, height: 32, fill: M.paper, stroke: M.ink, 'stroke-width': 1.6 });
      const txt = el(mg, 'text', { x: 0, y: 4, class: 'ph-note', 'text-anchor': 'middle', 'font-weight': '700' }, name);
      return { box, txt };
    });

    // Funneling agency downward into Smooth AI (Das Glatte)
    el(right, 'path', {
      d: 'M118 156 L236 218 M271 156 V214 M424 156 L306 218',
      fill: 'none', stroke: M.charcoal, 'stroke-width': 1.3, 'stroke-dasharray': '4 4',
    });

    // Mirror-Smooth Sphere/Tablet: Das Glatte (Byung-Chul Han)
    const glatte = g(right, 271, 258);
    el(glatte, 'ellipse', { cx: 0, cy: 0, rx: 108, ry: 38, fill: M.ink });
    el(glatte, 'path', { d: 'M-72 -12 Q0 -28 72 -12', fill: 'none', stroke: M.paper, 'stroke-width': 1.6, opacity: 0.75 });
    el(glatte, 'text', { x: 0, y: 5, class: 'ph-invert', 'text-anchor': 'middle' }, 'DAS GLATTE · SMOOTH AI');

    el(right, 'text', { x: 271, y: 342, class: 'ph-note', 'text-anchor': 'middle' }, 'Unmündigkeit & mauvaise foi: waiting for tech to save us');
    el(right, 'text', { x: 271, y: 396, class: 'ph-italic', 'text-anchor': 'middle' }, 'Frictionless comfort colonizes an unguarded mind.');

    const flawPulse = el(left, 'circle', { r: 5, fill: M.ink });

    return elapsed => {
      const p = (elapsed % 3200) / 3200;
      along(flawPulse, endorsePath, p, true);
      const press = Math.sin(p * Math.PI) * 5;
      stampG.setAttribute('transform', `translate(265 ${132 + press})`);

      const activeModel = Math.floor(elapsed / 850) % modelBoxes.length;
      modelBoxes.forEach((m, i) => {
        const on = i === activeModel;
        m.box.setAttribute('fill', on ? M.ink : M.paper);
        m.txt.setAttribute('style', on ? 'fill:#f3f1eb;font-weight:700' : 'fill:#141412;font-weight:700');
      });
    };
  }

  /* 2. ROSEMARY'S BABY THRESHOLD: MODERNITY CRISIS VS POSTMODERNITY */
  function buildRosemary(svg) {
    const root = g(svg);

    // Left Plate: Crisis of Modernity (Pain & Doubt Keep the Subject Alive)
    const left = plate(root, 4, 8, 542, 420, '01 · CRISIS OF MODERNITY · PAIN OF ALIENATION');
    el(left, 'rect', { x: 24, y: 46, width: 494, height: 312, fill: `url(#${svg.id}-dots)` });

    const knifeG = g(left, 271, 204);
    el(knifeG, 'circle', { r: 112, fill: 'none', stroke: M.rule, 'stroke-width': 1, 'stroke-dasharray': '2 7' });
    el(knifeG, 'circle', { r: 92, fill: M.paper, stroke: M.ink, 'stroke-width': 1.5, 'stroke-dasharray': '5 6' });
    // Upright blade of critical doubt
    el(knifeG, 'path', { d: 'M-9 14 L0 -74 L10 14 Z', fill: M.paper, stroke: M.ink, 'stroke-width': 2.4 });
    el(knifeG, 'line', { x1: 0.5, y1: -68, x2: 0.5, y2: 12, stroke: M.charcoal, 'stroke-width': 1 });
    el(knifeG, 'rect', { x: -17, y: 14, width: 35, height: 7, fill: M.ink });
    el(knifeG, 'rect', { x: -6.5, y: 21, width: 14, height: 42, rx: 3, fill: M.ink });
    el(left, 'text', { x: 271, y: 340, class: 'ph-kicker', 'text-anchor': 'middle' }, 'KNIFE OF DOUBT HELD FAST');
    el(left, 'text', { x: 271, y: 396, class: 'ph-italic', 'text-anchor': 'middle' }, 'While estrangement still hurts, the subject lives.');

    // Right Plate: Descent of Postmodernity (Affectionate Surrender at the Black Cradle)
    const right = plate(root, 586, 8, 542, 420, '02 · DESCENT OF POSTMODERNITY · SURRENDER');
    el(right, 'rect', { x: 24, y: 46, width: 494, height: 312, fill: M.washLight, stroke: 'none' });

    // Chorus of smiling/applauding spectators around the cradle ("Aren't you his mother?")
    const chorus = [-156, -96, 96, 156].map((dx, idx) => {
      const cy = idx === 0 || idx === 3 ? 196 : 148;
      const cg = g(right, 271 + dx, cy);
      el(cg, 'circle', { cx: 0, cy: -18, r: 13, fill: M.washMid, stroke: M.ink, 'stroke-width': 1.5 });
      el(cg, 'path', { d: 'M-22 22 C-20 -2 20 -2 22 22 Z', fill: M.washMid, stroke: M.ink, 'stroke-width': 1.5 });
      return cg;
    });
    el(right, 'text', { x: 271, y: 84, class: 'ph-italic', 'text-anchor': 'middle' }, '“Aren’t you its author?”');

    // Dropped blade lying abandoned below
    el(right, 'path', { d: 'M98 326 L154 322 L154 330 Z', fill: M.paper, stroke: M.charcoal, 'stroke-width': 1.3 });
    el(right, 'rect', { x: 74, y: 323, width: 24, height: 6, fill: M.charcoal });

    // Ornate Black Bassinet rocking gently at center
    const cradlePivot = g(right, 271, 286);
    const cradle = g(cradlePivot);
    // Black draped hood & basket (wide hood sheltering both cat-like slit eyes)
    el(cradle, 'path', { d: 'M-70 -36 L-52 16 H52 L70 -36 Z', fill: M.ink, stroke: M.ink, 'stroke-width': 2 });
    el(cradle, 'path', { d: 'M-70 -36 Q-66 -108 24 -98 L22 -36 Z', fill: M.ink, stroke: M.ink, 'stroke-width': 2 });
    // Cat-like vertical-slit eyes glowing softly inside the dark hood!
    [-32, -6].forEach(ex => {
      el(cradle, 'ellipse', { cx: ex, cy: -56, rx: 7.5, ry: 4.6, fill: M.paper });
      el(cradle, 'line', { x1: ex, y1: -60, x2: ex, y2: -52, stroke: M.ink, 'stroke-width': 2.1 });
    });
    // Curved rocker base
    el(cradle, 'path', { d: 'M-66 28 Q0 48 66 28', fill: 'none', stroke: M.ink, 'stroke-width': 3, 'stroke-linecap': 'round' });
    el(cradle, 'line', { x1: -36, y1: 16, x2: -42, y2: 34, stroke: M.ink, 'stroke-width': 2 });
    el(cradle, 'line', { x1: 36, y1: 16, x2: 42, y2: 34, stroke: M.ink, 'stroke-width': 2 });

    el(right, 'text', { x: 271, y: 348, class: 'ph-kicker', 'text-anchor': 'middle' }, 'EMBRACING THE SIMULACRUM');
    el(right, 'text', { x: 271, y: 396, class: 'ph-italic', 'text-anchor': 'middle' }, 'Subjectivity outsourced; alien output loved as one’s own.');

    return elapsed => {
      const tremor = Math.sin(elapsed * 0.014) * 1.6;
      knifeG.setAttribute('transform', `translate(271 ${204 + tremor})`);
      const rock = Math.sin(elapsed * 0.0024) * 5.2;
      cradle.setAttribute('transform', `rotate(${rock})`);
      chorus.forEach((c, i) => {
        c.setAttribute('opacity', String(0.72 + 0.28 * Math.sin(elapsed * 0.003 + i)));
      });
    };
  }

  /* 3A. INTRO PLATE: BEYOND 'CÉZANNE'S DOUBT' (SANDRA ALEXANDER, 2005) */
  function buildBeyondIntro(svg) {
    const root = g(svg);
    el(root, 'rect', { x: 14, y: 14, width: 264, height: 492, fill: `url(#${svg.id}-hatch)`, opacity: 0.36 });

    // Top archival date plaque
    el(root, 'rect', { x: 42, y: 26, width: 208, height: 28, fill: M.paper, stroke: M.ink, 'stroke-width': 1.2 });
    el(root, 'text', { x: 146, y: 44, class: 'ph-kicker', 'text-anchor': 'middle' }, '1945 → 1961 / 1964');

    // Upper register: Embodied Eye (Eye and Mind, 1961)
    const eye = g(root, 146, 114);
    el(eye, 'path', { d: 'M-52 0 Q0 -36 52 0 Q0 36 -52 0 Z', fill: M.paper, stroke: M.ink, 'stroke-width': 2.2 });
    el(eye, 'circle', { cx: 0, cy: 0, r: 14, fill: M.ink });
    el(eye, 'circle', { cx: -4, cy: -4, r: 4, fill: M.paper });

    // Vertical Reversible Chiasm (The Visible and the Invisible, 1964)
    const ribbon = el(root, 'path', {
      d: 'M146 258 C70 198 76 134 146 134 C216 134 222 198 146 258 C70 318 76 384 146 384 C216 384 222 318 146 258 Z',
      fill: 'none', stroke: M.ink, 'stroke-width': 10, opacity: 0.13,
    });
    const loop = el(root, 'path', {
      d: 'M146 150 C92 150 92 222 146 258 C200 294 200 368 146 368 C92 368 92 294 146 258 C200 222 200 150 146 150 Z',
      fill: 'none', stroke: M.ink, 'stroke-width': 2.2,
    });

    // Tracers placed BEFORE center plaque so they pass cleanly behind the label box
    const d1 = el(root, 'circle', { r: 5.5, fill: M.ink, stroke: M.paper, 'stroke-width': 1.5 });
    const d2 = el(root, 'circle', { r: 5.5, fill: M.paper, stroke: M.ink, 'stroke-width': 2 });

    // Center Expressive Canvas Lens ("See according to, or with it")
    el(root, 'rect', { x: 74, y: 234, width: 144, height: 48, fill: M.paper, stroke: M.ink, 'stroke-width': 2 });
    el(root, 'text', { x: 146, y: 255, class: 'ph-kicker', 'text-anchor': 'middle' }, 'CHIASM · FLESH');
    el(root, 'text', { x: 146, y: 271, class: 'ph-note', 'text-anchor': 'middle' }, 'Seeing-with');

    // Lower register: Multi-contour emerging form
    const formG = g(root, 146, 404);
    const rings = [-4, 0, 4].map((dx, i) => el(formG, 'circle', {
      cx: dx, cy: i * 2 - 2, r: 34,
      fill: i === 0 ? M.washMid : 'none',
      stroke: M.ink, 'stroke-width': i === 1 ? 2 : 1.1,
    }));

    el(root, 'text', { x: 146, y: 478, class: 'ph-kicker', 'text-anchor': 'middle' }, 'EYE & MIND · CHIASM');

    return elapsed => {
      const u = (elapsed % 5600) / 5600;
      along(d1, loop, u, true);
      along(d2, loop, (u + 0.5) % 1, true);
      ribbon.setAttribute('stroke-width', String(10 + Math.sin(elapsed * 0.003) * 3));
      rings.forEach((r, i) => {
        r.setAttribute('transform', `translate(${Math.sin(elapsed * 0.0028 + i * 1.7) * 2.5} ${Math.cos(elapsed * 0.0024 + i) * 2})`);
      });
    };
  }

  /* 4B. INTRO PLATE: THE FORGOTTEN PHENOMENOLOGY (ROI BAR, 2020) */
  function buildForgottenIntro(svg) {
    const root = g(svg);
    el(root, 'rect', { x: 14, y: 14, width: 264, height: 492, fill: `url(#${svg.id}-dots)` });

    // Top archival plaque
    el(root, 'rect', { x: 34, y: 26, width: 224, height: 28, fill: M.paper, stroke: M.ink, 'stroke-width': 1.2 });
    el(root, 'text', { x: 146, y: 44, class: 'ph-kicker', 'text-anchor': 'middle' }, 'HUSSERL & MERLEAU-PONTY');

    // Bottom Register: 2D Naturalistic Umwelt Floor
    el(root, 'polygon', {
      points: '146,368 250,410 146,452 42,410',
      fill: M.washMid, stroke: M.ink, 'stroke-width': 1.8,
    });
    el(root, 'line', { x1: 68, y1: 410, x2: 224, y2: 410, stroke: M.charcoal, 'stroke-width': 1.1, 'stroke-dasharray': '3 4' });
    el(root, 'text', { x: 146, y: 482, class: 'ph-kicker', 'text-anchor': 'middle' }, '2D UMWELT → 3D WELT');

    // Vertical Transcendental Spire rising out of 2D Floor
    const spire = el(root, 'path', {
      d: 'M146 410 V172',
      fill: 'none', stroke: M.ink, 'stroke-width': 2.6, 'marker-end': `url(#${svg.id}-arr)`,
    });
    const beacon = el(root, 'circle', { cx: 146, cy: 410, r: 5.5, fill: M.ink, stroke: M.paper, 'stroke-width': 1.6 });

    // Middle Register: Husserlian Epoché Brackets [  ] suspending naive naturalism
    el(root, 'rect', { x: 50, y: 250, width: 192, height: 52, fill: M.paper, stroke: M.rule, 'stroke-width': 1 });
    el(root, 'path', {
      d: 'M64 244 H48 V308 H64 M228 244 H244 V308 H228',
      fill: 'none', stroke: M.ink, 'stroke-width': 2.4,
    });
    el(root, 'text', { x: 146, y: 273, class: 'ph-kicker', 'text-anchor': 'middle' }, 'EPOCHÉ · REDUCTION');
    el(root, 'text', { x: 146, y: 291, class: 'ph-note', 'text-anchor': 'middle' }, 'Suspend naturalism');

    // Upper Register: Spiritual & Cultural World Crystal + Intersubjective Orbit
    const orbit = el(root, 'circle', {
      cx: 146, cy: 128, r: 52,
      fill: 'none', stroke: M.ink, 'stroke-width': 1.3, 'stroke-dasharray': '4 5',
    });
    const crystal = g(root, 146, 128);
    el(crystal, 'polygon', { points: '0,-34 32,0 0,34 -32,0', fill: M.paper, stroke: M.ink, 'stroke-width': 2.2 });
    el(crystal, 'line', { x1: 0, y1: -34, x2: 0, y2: 34, stroke: M.ink, 'stroke-width': 1.2 });
    el(crystal, 'line', { x1: -32, y1: 0, x2: 32, y2: 0, stroke: M.ink, 'stroke-width': 1.2 });

    return elapsed => {
      const u = (elapsed % 4800) / 4800;
      along(beacon, spire, u, true);
      orbit.setAttribute('transform', `rotate(${elapsed * 0.015} 146 128)`);
      const s = 1 + 0.06 * Math.sin(elapsed * 0.003);
      crystal.setAttribute('transform', `translate(146 128) scale(${s})`);
    };
  }

  /* 3. BEYOND CÉZANNE'S DOUBT I: CHIASM & REVERSIBILITY VS THINKING FROM ABOVE */
  function buildChiasm(svg) {
    const root = g(svg);

    // Left Plate: Thinking from Above (Pensée de survol)
    const left = plate(root, 4, 8, 368, 420, '01 · PENSÉE DE SURVOL');
    el(left, 'polygon', { points: '184,68 230,124 138,124', fill: M.paper, stroke: M.ink, 'stroke-width': 2 });
    el(left, 'circle', { cx: 184, cy: 104, r: 9, fill: M.ink });
    [104, 184, 264].forEach(tx => {
      el(left, 'line', { x1: 184, y1: 128, x2: tx, y2: 296, stroke: M.charcoal, 'stroke-width': 1.2, 'stroke-dasharray': '4 5' });
    });
    el(left, 'polygon', { points: '68,296 300,296 328,342 40,342', fill: M.washLight, stroke: M.ink, 'stroke-width': 1.6 });
    el(left, 'line', { x1: 184, y1: 296, x2: 184, y2: 342, stroke: M.ink, 'stroke-width': 1 });
    el(left, 'text', { x: 184, y: 396, class: 'ph-italic', 'text-anchor': 'middle' }, 'Detached view from above');

    // Right Plate: Le Chiasme & La Chair (Reversible Intertwining)
    const right = plate(root, 404, 8, 724, 420, '02 · LE CHIASME & LA CHAIR · REVERSIBLE INTERTWINING');
    el(right, 'rect', { x: 24, y: 46, width: 676, height: 312, fill: `url(#${svg.id}-dots)` });

    // Interlacing Lemniscate (Figure-Eight Chiasm)
    const loopA = el(right, 'path', {
      d: 'M362 204 C262 84 104 104 104 204 C104 304 262 324 362 204 C462 84 620 104 620 204 C620 304 462 324 362 204 Z',
      fill: 'none', stroke: M.ink, 'stroke-width': 14, opacity: 0.14,
    });
    const pathForward = el(right, 'path', {
      d: 'M184 204 C184 114 310 114 362 204 C414 294 540 294 540 204 C540 114 414 114 362 204 C310 294 184 294 184 204 Z',
      fill: 'none', stroke: M.ink, 'stroke-width': 2.4,
    });

    // Left Focus: Embodied Seer; Right Focus: Visible World; Center: Flesh Crossing
    el(right, 'circle', { cx: 184, cy: 204, r: 46, fill: M.paper, stroke: M.ink, 'stroke-width': 2 });
    el(right, 'text', { x: 184, y: 200, class: 'ph-kicker', 'text-anchor': 'middle' }, 'SEER');
    el(right, 'text', { x: 184, y: 218, class: 'ph-note', 'text-anchor': 'middle' }, 'Touching');

    el(right, 'circle', { cx: 540, cy: 204, r: 46, fill: M.paper, stroke: M.ink, 'stroke-width': 2 });
    el(right, 'text', { x: 540, y: 200, class: 'ph-kicker', 'text-anchor': 'middle' }, 'SEEN');
    el(right, 'text', { x: 540, y: 218, class: 'ph-note', 'text-anchor': 'middle' }, 'Touched');

    el(right, 'circle', { cx: 362, cy: 204, r: 35, fill: M.paper, stroke: M.ink, 'stroke-width': 1.2 });
    el(right, 'circle', { cx: 362, cy: 204, r: 31, fill: M.ink });
    el(right, 'text', { x: 362, y: 208, class: 'ph-invert', 'text-anchor': 'middle' }, 'FLESH');

    el(right, 'text', { x: 362, y: 94, class: 'ph-kicker', 'text-anchor': 'middle' }, 'ACTIVE GRASPING (LENDING THE BODY)');
    el(right, 'text', { x: 362, y: 328, class: 'ph-kicker', 'text-anchor': 'middle' }, 'PASSIVE OPENNESS (WORLD THINKS IN ME)');
    el(right, 'text', { x: 362, y: 396, class: 'ph-italic', 'text-anchor': 'middle' }, 'Self and world intertwined in one reversible fabric.');

    const d1 = el(right, 'circle', { r: 6, fill: M.ink, stroke: M.paper, 'stroke-width': 1.5 });
    const d2 = el(right, 'circle', { r: 6, fill: M.paper, stroke: M.ink, 'stroke-width': 2 });

    return elapsed => {
      const u = (elapsed % 6400) / 6400;
      along(d1, pathForward, u, true);
      along(d2, pathForward, (u + 0.5) % 1, true);
      loopA.setAttribute('stroke-width', String(14 + Math.sin(elapsed * 0.003) * 4));
    };
  }

  /* 4. BEYOND CÉZANNE'S DOUBT II: SEEING ACCORDING TO / WITH THE WORK */
  function buildSeeingWith(svg) {
    const root = g(svg);
    const frame = plate(root, 16, 8, 1100, 420, 'EYE AND MIND (1961) · THE WORK AS ORGAN OF VISION');

    // Left: Perceiving Subject Eye
    const eyeG = g(frame, 142, 206);
    el(eyeG, 'path', { d: 'M-44 0 Q0 -32 44 0 Q0 32 -44 0 Z', fill: M.paper, stroke: M.ink, 'stroke-width': 2.2 });
    el(eyeG, 'circle', { cx: 6, cy: 0, r: 12, fill: M.ink });
    el(eyeG, 'circle', { cx: 3, cy: -3, r: 3.5, fill: M.paper });
    el(frame, 'text', { x: 142, y: 268, class: 'ph-kicker', 'text-anchor': 'middle' }, 'THE SEER');

    // Optical Sight Cone passing THROUGH the Artwork Lens onto the World
    const cone = el(frame, 'polygon', {
      points: '186,206 492,94 968,68 968,328 492,318',
      fill: 'rgba(229,226,216,0.52)', stroke: M.charcoal, 'stroke-width': 1.2, 'stroke-dasharray': '5 6',
    });

    // Center: The Expressive Work / External Representation acting as an Optical Prism-Frame
    const lensG = g(frame, 492, 206);
    el(lensG, 'polygon', {
      points: '-24,-118 28,-102 28,118 -24,102',
      fill: M.paper, stroke: M.ink, 'stroke-width': 2.6,
    });
    el(lensG, 'line', { x1: -12, y1: -76, x2: 16, y2: -64, stroke: M.charcoal, 'stroke-width': 1.5 });
    el(lensG, 'circle', { cx: 2, cy: 0, r: 22, fill: 'none', stroke: M.ink, 'stroke-width': 1.8 });
    el(lensG, 'line', { x1: -12, y1: 64, x2: 16, y2: 76, stroke: M.charcoal, 'stroke-width': 1.5 });
    el(frame, 'text', { x: 492, y: 374, class: 'ph-kicker', 'text-anchor': 'middle' }, 'EXPRESSIVE MEDIUM / GRAPH');

    // Right: Raw Tangled Chaos transforming into Luminous Structured Order when seen WITH the work
    const worldX = 836, worldY = 198;
    const rawChaos = g(frame, worldX, worldY);
    [
      'M-112 -88 C-40 -128 60 -28 118 -82',
      'M-124 -18 C-20 58 44 -88 126 16',
      'M-98 72 C-12 -40 52 112 114 56',
      'M-64 -98 L48 96 M76 -92 L-72 86',
    ].map(d => el(rawChaos, 'path', { d, fill: 'none', stroke: M.washDark, 'stroke-width': 1.8, 'stroke-dasharray': '6 5' }));

    const orderedWorld = g(frame, worldX, worldY);
    el(orderedWorld, 'rect', { x: -128, y: -102, width: 256, height: 204, fill: M.paper, stroke: M.ink, 'stroke-width': 2 });
    el(orderedWorld, 'path', { d: 'M-108 38 L-34 -26 L32 -72 L108 34 Z', fill: M.washMid, stroke: M.ink, 'stroke-width': 2 });
    el(orderedWorld, 'circle', { cx: -28, cy: 32, r: 32, fill: M.paper, stroke: M.ink, 'stroke-width': 2 });
    el(orderedWorld, 'circle', { cx: -24, cy: 30, r: 32, fill: 'none', stroke: M.charcoal, 'stroke-width': 1.1 });
    el(orderedWorld, 'line', { x1: -112, y1: 66, x2: 112, y2: 66, stroke: M.ink, 'stroke-width': 1.6 });
    el(frame, 'text', { x: worldX, y: 374, class: 'ph-kicker', 'text-anchor': 'middle' }, 'WORLD REVEALED THROUGH IT');

    return elapsed => {
      const wave = 0.5 + 0.5 * Math.sin((elapsed / 5600) * Math.PI * 2 - Math.PI / 2);
      const focusAmt = smooth(wave);
      cone.setAttribute('opacity', String(0.35 + 0.65 * focusAmt));
      orderedWorld.setAttribute('opacity', String(0.18 + 0.82 * focusAmt));
      rawChaos.setAttribute('opacity', String(1 - 0.75 * focusAmt));
    };
  }

  /* 5. THE FORGOTTEN PHENOMENOLOGY I: 2D UMWELT FLOOR VS 3D WELT VERTICAL AXIS */
  function buildZAxis(svg) {
    const root = g(svg);
    const frame = plate(root, 16, 8, 1100, 420, '');
    el(frame, 'text', { x: 18, y: 29, class: 'ph-kicker ph-plate-hdr', 'text-anchor': 'start' }, 'HUSSERL & MERLEAU-PONTY · BEYOND SENSORIMOTOR ENACTIVISM');

    // Isometric 2D Base Plane (Umwelt: Epistemic/Pragmatic x Internal/Extended)
    const cx = 550, cy = 308;
    el(frame, 'polygon', {
      points: `${cx},${cy - 54} ${cx + 356},${cy} ${cx},${cy + 54} ${cx - 356},${cy}`,
      fill: M.washLight, stroke: M.ink, 'stroke-width': 1.8,
    });
    el(frame, 'line', { x1: cx - 356, y1: cy, x2: cx + 356, y2: cy, stroke: M.charcoal, 'stroke-width': 1.2, 'stroke-dasharray': '4 5' });
    el(frame, 'line', { x1: cx, y1: cy - 54, x2: cx, y2: cy + 54, stroke: M.charcoal, 'stroke-width': 1.2, 'stroke-dasharray': '4 5' });

    // Backing cartouches so axis lines never slice through enlarged text
    el(frame, 'rect', { x: cx - 294, y: cy - 15, width: 138, height: 30, fill: M.paper, stroke: M.rule, 'stroke-width': 1.2 });
    el(frame, 'text', { x: cx - 225, y: cy + 5, class: 'ph-kicker', 'text-anchor': 'middle' }, 'EPISTEMIC');
    el(frame, 'rect', { x: cx + 156, y: cy - 15, width: 142, height: 30, fill: M.paper, stroke: M.rule, 'stroke-width': 1.2 });
    el(frame, 'text', { x: cx + 227, y: cy + 5, class: 'ph-kicker', 'text-anchor': 'middle' }, 'PRAGMATIC');
    el(frame, 'text', { x: cx, y: 398, class: 'ph-note', 'text-anchor': 'middle' }, '2D Naturalistic Floor · Umwelt · Animal Sensorimotor Coupling (Necessary Condition)');

    // Vertical Z-Axis rising into the World of Persons (Welt)
    const zAxis = el(frame, 'path', {
      d: `M${cx} ${cy} V54`,
      fill: 'none', stroke: M.ink, 'stroke-width': 3.2, 'marker-end': `url(#${svg.id}-arr)`,
    });

    const levels = [
      { y: 220, title: 'SINNGEBUNG · CATEGORICAL ESSENCE', side: 'left', note: 'Seeing something AS something' },
      { y: 152, title: 'HANDELN · FREE NORMATIVE ACTION', side: 'right', note: 'Responsibility vs. instinctual Verhalten' },
      { y: 84, title: 'WELT · SPIRITUAL & CULTURAL WORLD', side: 'left', note: 'History · Language · Persons (Sufficient)' },
    ].map(lv => {
      const ring = el(frame, 'ellipse', { cx, cy: lv.y, rx: 48, ry: 14, fill: M.paper, stroke: M.ink, 'stroke-width': 1.8 });
      el(frame, 'circle', { cx, cy: lv.y, r: 5.5, fill: M.ink });
      const tx = lv.side === 'left' ? cx - 74 : cx + 74;
      const anchor = lv.side === 'left' ? 'end' : 'start';
      el(frame, 'line', { x1: lv.side === 'left' ? cx - 48 : cx + 48, y1: lv.y, x2: tx, y2: lv.y, stroke: M.ink, 'stroke-width': 1.3 });
      el(frame, 'text', { x: lv.side === 'left' ? tx - 10 : tx + 10, y: lv.y - 4, class: 'ph-kicker', 'text-anchor': anchor }, lv.title);
      el(frame, 'text', { x: lv.side === 'left' ? tx - 10 : tx + 10, y: lv.y + 19, class: 'ph-note', 'text-anchor': anchor }, lv.note);
      return ring;
    });

    const climber = el(frame, 'circle', { cx, cy, r: 6.5, fill: M.ink, stroke: M.paper, 'stroke-width': 1.8 });

    return elapsed => {
      const u = (elapsed % 5400) / 5400;
      along(climber, zAxis, u, true);
      levels.forEach((ring, i) => {
        const active = Math.abs(u - (0.38 + i * 0.26)) < 0.16;
        ring.setAttribute('stroke-width', active ? '2.8' : '1.6');
      });
    };
  }

  /* 6. THE FORGOTTEN PHENOMENOLOGY II: ABSCHATTUNG, INTERSUBJECTIVITY & WAHRHEIT */
  function buildAbschattung(svg) {
    const root = g(svg);

    // Left Plate: Solitary Perception (Wahrnehmung / Doxa & Perspective Shading)
    const left = plate(root, 4, 8, 542, 420, '');
    el(left, 'text', { x: 18, y: 29, class: 'ph-kicker ph-plate-hdr', 'text-anchor': 'start' }, '01 · SOLITARY PERCEPTION · WAHRNEHMUNG (DOXA)');
    // Polyhedron with lit front and shaded hidden backside (Abschattung)
    const polyL = g(left, 336, 208);
    // Lit front facet
    el(polyL, 'polygon', { points: '-58,-48 12,-72 12,68 -58,42', fill: M.paper, stroke: M.ink, 'stroke-width': 2 });
    // Shaded hidden rear facets!
    el(polyL, 'polygon', { points: '12,-72 82,-38 82,48 12,68', fill: `url(#${svg.id}-hatch)`, stroke: M.ink, 'stroke-width': 2 });
    el(polyL, 'polygon', { points: '12,-72 82,-38 82,48 12,68', fill: M.charcoal, opacity: 0.24 });
    el(left, 'text', { x: 356, y: 108, class: 'ph-kicker', 'text-anchor': 'middle' }, 'ABSCHATTUNG (HIDDEN SIDE)');

    // Lone observer on left
    el(left, 'circle', { cx: 118, cy: 208, r: 25, fill: M.paper, stroke: M.ink, 'stroke-width': 2 });
    el(left, 'circle', { cx: 126, cy: 208, r: 4.5, fill: M.ink });
    el(left, 'line', { x1: 146, y1: 203, x2: 274, y2: 170, stroke: M.ink, 'stroke-width': 1.3, 'stroke-dasharray': '4 4' });
    el(left, 'line', { x1: 146, y1: 213, x2: 274, y2: 246, stroke: M.ink, 'stroke-width': 1.3, 'stroke-dasharray': '4 4' });
    el(left, 'text', { x: 118, y: 262, class: 'ph-kicker', 'text-anchor': 'middle' }, 'SINGLE “I”');
    el(left, 'text', { x: 271, y: 396, class: 'ph-italic', 'text-anchor': 'middle' }, 'One angle hides the rest; solitary opinion errs.');

    // Right Plate: Open Intersubjectivity & Collective Recurrent Verification (Wahrheit)
    const right = plate(root, 586, 8, 542, 420, '');
    el(right, 'text', { x: 18, y: 29, class: 'ph-kicker ph-plate-hdr', 'text-anchor': 'start' }, '02 · OPEN INTERSUBJECTIVITY · WAHRHEIT (TRUTH)');
    const orbit = el(right, 'circle', { cx: 271, cy: 188, r: 108, fill: 'none', stroke: M.ink, 'stroke-width': 1.4, 'stroke-dasharray': '6 6' });

    // Fully illuminated crystal at center
    const polyR = g(right, 271, 188);
    el(polyR, 'polygon', { points: '0,-48 46,0 0,48 -46,0', fill: M.paper, stroke: M.ink, 'stroke-width': 2.4 });
    el(polyR, 'line', { x1: 0, y1: -48, x2: 0, y2: 48, stroke: M.ink, 'stroke-width': 1.3 });
    el(polyR, 'line', { x1: -46, y1: 0, x2: 46, y2: 0, stroke: M.ink, 'stroke-width': 1.3 });

    const subjects = [
      [271, 80, 'I₁'], [379, 188, 'I₂'], [271, 296, 'I₃'], [163, 188, 'I₄'],
    ].map(([sx, sy, tag]) => {
      const sg = g(right, sx, sy);
      const c = el(sg, 'circle', { r: 23, fill: M.paper, stroke: M.ink, 'stroke-width': 2 });
      el(sg, 'text', { x: 0, y: 6, class: 'ph-kicker', 'text-anchor': 'middle' }, tag);
      return c;
    });

    el(right, 'text', { x: 271, y: 356, class: 'ph-kicker', 'text-anchor': 'middle' }, 'MEMORY OF THE COMMUNITY OF THINKERS');
    el(right, 'text', { x: 271, y: 396, class: 'ph-italic', 'text-anchor': 'middle' }, 'Collectively verifiable & recurrently verified.');

    return elapsed => {
      orbit.setAttribute('transform', `rotate(${elapsed * 0.012} 271 188)`);
      const active = Math.floor(elapsed / 1200) % 4;
      subjects.forEach((c, i) => c.setAttribute('stroke-width', i === active ? '3.2' : '1.8'));
    };
  }

  /* 7. AI PROOFS I: CERTIFIED BLACK-BOX WALL VS EXPLANATORY PROOF LENS */
  function buildProofWall(svg) {
    const root = g(svg);

    // Left: Impenetrable 100,000-line Machine Expansion Wall
    const left = plate(root, 4, 8, 542, 420, '01 · BRUTE HIGH-ORDER EXPANSION (PAROLE PARLÉE)');
    const wall = g(left, 168, 56);
    el(wall, 'rect', { x: 0, y: 0, width: 292, height: 286, fill: M.ink });
    for (let r = 0; r < 14; r++) {
      el(wall, 'line', {
        x1: 16, y1: 18 + r * 19, x2: 240 + (r % 3) * 16, y2: 18 + r * 19,
        stroke: M.paper, 'stroke-width': 1.8, opacity: 0.52, 'stroke-dasharray': r % 2 ? '12 4 6 4' : '18 5 8 4',
      });
    }
    el(wall, 'rect', { x: 66, y: 232, width: 160, height: 34, fill: M.paper, stroke: M.ink, 'stroke-width': 2 });
    el(wall, 'text', { x: 146, y: 254, class: 'ph-kicker', 'text-anchor': 'middle' }, 'Q.E.D. · OPAQUE');

    // Tiny human locked outside the wall
    el(left, 'circle', { cx: 94, cy: 292, r: 12, fill: M.ink });
    el(left, 'path', { d: 'M76 342 C78 310 110 310 112 342 Z', fill: M.ink });
    el(left, 'text', { x: 271, y: 396, class: 'ph-italic', 'text-anchor': 'middle' }, 'Certified fact on file — yet impossible to see with.');

    // Right: Open Architectural Arch / Explanatory Proof (Wesenschau)
    const right = plate(root, 586, 8, 542, 420, '02 · EXPLANATORY PROOF · LIVING TRADITION');
    el(right, 'rect', { x: 24, y: 46, width: 494, height: 306, fill: `url(#${svg.id}-dots)` });

    // Classical Transparent Archway opening onto distant horizon
    el(right, 'path', {
      d: 'M156 342 V176 A115 115 0 0 1 386 176 V342',
      fill: M.paper, stroke: M.ink, 'stroke-width': 2.6,
    });
    // Horizon & sun/invariant revealed inside arch
    el(right, 'path', { d: 'M168 278 L242 224 L298 248 L374 202 V340 H168 Z', fill: M.washMid, stroke: M.ink, 'stroke-width': 1.5 });
    const keystone = el(right, 'polygon', { points: '271,122 299,150 271,178 243,150', fill: M.paper, stroke: M.ink, 'stroke-width': 2.2 });
    const rays = [-42, 0, 42].map(dx => el(right, 'line', {
      x1: 271, y1: 150, x2: 271 + dx * 2.2, y2: 332, stroke: M.charcoal, 'stroke-width': 1.2, 'stroke-dasharray': '4 5',
    }));

    el(right, 'text', { x: 271, y: 396, class: 'ph-italic', 'text-anchor': 'middle' }, 'Reveals WHY — an organ through which others now see.');

    return elapsed => {
      const pulse = 1 + 0.08 * Math.sin(elapsed * 0.003);
      keystone.setAttribute('transform', `translate(271 150) scale(${pulse}) translate(-271 -150)`);
      rays.forEach((r, i) => r.setAttribute('opacity', String(0.35 + 0.55 * (0.5 + 0.5 * Math.sin(elapsed * 0.004 + i)))));
    };
  }

  /* 8. AI PROOFS II: BEYOND INTERPOLATION & EXTRAPOLATION — RE-FOUNDING THE SPACE */
  function buildSpaceFold(svg) {
    const root = g(svg);

    // Left: Extending a brute path inside fixed coordinates (Interpolation / Extrapolation)
    const left = plate(root, 4, 8, 542, 420, '01 · FIXED COORDINATES · INTERPOLATION & EXTRAPOLATION');
    for (let i = 0; i <= 8; i++) {
      el(left, 'line', { x1: 58 + i * 53, y1: 68, x2: 58 + i * 53, y2: 336, stroke: M.rule, 'stroke-width': 0.9 });
      el(left, 'line', { x1: 58, y1: 68 + i * 33.5, x2: 482, y2: 68 + i * 33.5, stroke: M.rule, 'stroke-width': 0.9 });
    }
    const longWalk = el(left, 'path', {
      d: 'M84 312 L138 242 L164 282 L218 186 L256 236 L316 142 L362 198 L456 96',
      fill: 'none', stroke: M.ink, 'stroke-width': 2.4,
    });
    el(left, 'circle', { cx: 84, cy: 312, r: 6, fill: M.ink });
    el(left, 'circle', { cx: 456, cy: 96, r: 6, fill: M.ink });
    const walker = el(left, 'circle', { r: 5.5, fill: M.paper, stroke: M.ink, 'stroke-width': 2 });
    el(left, 'text', { x: 271, y: 396, class: 'ph-italic', 'text-anchor': 'middle' }, '3rd order → 30th order: still trapped in the old grid.');

    // Right: Categorical Re-foundation (Galois · Grothendieck · Einstein) — Folding the Space!
    const right = plate(root, 586, 8, 542, 420, '02 · THE FIRST WORD · RE-FOUNDING THE SPACE');
    // Curved manifold folding two distant points together
    el(right, 'path', {
      d: 'M132 308 C88 188 164 82 271 82 C378 82 454 188 410 308',
      fill: M.washLight, stroke: M.ink, 'stroke-width': 2.2,
    });
    el(right, 'path', {
      d: 'M184 286 C158 202 204 128 271 128 C338 128 384 202 358 286',
      fill: M.paper, stroke: M.charcoal, 'stroke-width': 1.3, 'stroke-dasharray': '4 5',
    });

    // Direct Symmetry Bridge across the folded manifold
    const bridge = el(right, 'line', { x1: 196, y1: 248, x2: 346, y2: 248, stroke: M.ink, 'stroke-width': 3.2 });
    el(right, 'circle', { cx: 196, cy: 248, r: 8, fill: M.ink });
    el(right, 'circle', { cx: 346, cy: 248, r: 8, fill: M.ink });
    const leap = el(right, 'circle', { cy: 248, r: 6, fill: M.paper, stroke: M.ink, 'stroke-width': 2.2 });

    el(right, 'rect', { x: 128, y: 208, width: 286, height: 24, fill: M.paper, stroke: M.rule, 'stroke-width': 1 });
    el(right, 'text', { x: 271, y: 224, class: 'ph-kicker', 'text-anchor': 'middle' }, 'NEW INVARIANT · GROUP · SCHEME');
    el(right, 'text', { x: 271, y: 348, class: 'ph-note', 'text-anchor': 'middle' }, 'Galois · Grothendieck · Einstein');
    el(right, 'text', { x: 271, y: 396, class: 'ph-italic', 'text-anchor': 'middle' }, 'Complexity collapses into structural transparency.');

    return elapsed => {
      const u = (elapsed % 5000) / 5000;
      along(walker, longWalk, u, true);
      leap.setAttribute('cx', String(196 + smooth((u * 1.6) % 1) * 150));
      bridge.setAttribute('stroke-width', String(2.8 + Math.sin(elapsed * 0.004) * 0.8));
    };
  }

  /* 9. AI PROOFS III: HUSSERL'S TECHNISIERUNG & CIVILIZATIONAL KNOWLEDGE DEBT */
  function buildTechnisierung(svg) {
    const root = g(svg);
    const frame = plate(root, 16, 8, 1100, 420, 'HUSSERL’S CRISIS (1936) · TECHNISIERUNG & SINNENTLEERUNG');

    // Left Tower: Soaring Stack of Formal Certificates ("Evidence / Knowing THAT")
    el(frame, 'text', { x: 236, y: 68, class: 'ph-kicker', 'text-anchor': 'middle' }, 'FORMAL CERTIFICATES (EVIDENCE)');
    const certs = Array.from({ length: 6 }, (_, i) => {
      const y = 294 - i * 36;
      return el(frame, 'rect', { x: 126, y, width: 220, height: 28, fill: M.ink, stroke: M.paper, 'stroke-width': 1.2 });
    });
    el(frame, 'text', { x: 236, y: 356, class: 'ph-note', 'text-anchor': 'middle' }, '“Knowing THAT” proliferates');

    // Center Chasm: Orthogonal Rupture = Civilizational Knowledge Debt
    el(frame, 'line', { x1: 550, y1: 64, x2: 550, y2: 348, stroke: M.ink, 'stroke-width': 2, 'stroke-dasharray': '7 6' });
    el(frame, 'rect', { x: 432, y: 174, width: 236, height: 64, fill: M.paper, stroke: M.ink, 'stroke-width': 2.2 });
    el(frame, 'text', { x: 550, y: 201, class: 'ph-kicker', 'text-anchor': 'middle' }, 'CIVILIZATIONAL');
    el(frame, 'text', { x: 550, y: 221, class: 'ph-kicker', 'text-anchor': 'middle' }, 'KNOWLEDGE DEBT');

    // Right Hollowed Medallions: Emptying of Intuitive Meaning (Sinnentleerung)
    el(frame, 'text', { x: 864, y: 68, class: 'ph-kicker', 'text-anchor': 'middle' }, 'INTUITIVE UNDERSTANDING (EVIDENZ)');
    const shells = [
      [804, 154], [924, 154], [804, 258], [924, 258],
    ].map(([sx, sy]) => {
      const sg = g(frame, sx, sy);
      el(sg, 'circle', { r: 38, fill: M.paper, stroke: M.ink, 'stroke-width': 1.6, 'stroke-dasharray': '5 4' });
      const essence = g(sg);
      el(essence, 'circle', { r: 31, fill: M.washMid, stroke: M.ink, 'stroke-width': 1.6 });
      el(essence, 'polygon', { points: '0,-18 18,0 0,18 -18,0', fill: M.paper, stroke: M.ink, 'stroke-width': 1.8 });
      el(essence, 'circle', { r: 4, fill: M.ink });
      return essence;
    });
    el(frame, 'text', { x: 864, y: 356, class: 'ph-note', 'text-anchor': 'middle' }, '“Understanding WHY” hollows out');
    el(frame, 'text', { x: 550, y: 396, class: 'ph-italic', 'text-anchor': 'middle' }, 'Evidence without Wesenschau breeds mechanical sleepwalking.');

    return elapsed => {
      const t = (elapsed % 6000) / 6000;
      const count = 1 + Math.floor(t * 6);
      certs.forEach((c, i) => c.setAttribute('opacity', i < count ? '1' : '0.14'));
      const drain = 1 - smooth(t * 1.15) * 0.92;
      shells.forEach(s => s.setAttribute('opacity', String(drain)));
    };
  }

  /* 10. AI PROOFS IV: CALCULATION AS EPISTEMIC PROBE -> VAGUE FEVER -> THE FIRST WORD */
  function buildProbe(svg) {
    const root = g(svg);

    // Panel 1: Machine Calculation Exposing Unexpected Cancellation (Epistemic Probe)
    const p1 = plate(root, 4, 8, 354, 420, '01 · EPISTEMIC PROBE');
    const tangles = Array.from({ length: 8 }, (_, i) => {
      const y0 = 84 + i * 24;
      return el(p1, 'path', {
        d: `M32 ${y0} C110 ${y0 + (i % 2 ? 36 : -36)} 160 ${y0 + (i % 2 ? -28 : 28)} 218 196`,
        fill: 'none', stroke: M.charcoal, 'stroke-width': 1.3,
      });
    });
    const gem = el(p1, 'polygon', { points: '268,162 302,196 268,230 234,196', fill: M.paper, stroke: M.ink, 'stroke-width': 2.6 });
    el(p1, 'circle', { cx: 268, cy: 196, r: 5, fill: M.ink });
    el(p1, 'text', { x: 177, y: 344, class: 'ph-kicker', 'text-anchor': 'middle' }, 'MIRACULOUS CANCELLATION');
    el(p1, 'text', { x: 177, y: 396, class: 'ph-italic', 'text-anchor': 'middle' }, 'Calculation unearths hidden form');

    // Panel 2: Human Vague Fever Awakened
    const p2 = plate(root, 389, 8, 354, 420, '02 · HUMAN VAGUE FEVER');
    el(p2, 'path', {
      d: 'M146 276 L152 248 C118 230 116 180 146 156 C174 134 216 146 224 178 L226 198 L240 214 L226 220 L225 238 Q222 252 204 254 L204 276 M146 276 L112 298 L104 326 H244 L234 298 L204 276',
      fill: M.washLight, stroke: M.ink, 'stroke-width': 2,
    });
    const fever = el(p2, 'path', {
      d: 'M136 108 C112 80 162 56 182 88 C206 52 244 86 210 110 C240 128 192 146 172 122 C144 144 114 128 136 108 Z',
      fill: 'none', stroke: M.ink, 'stroke-width': 1.6, 'stroke-dasharray': '4 4',
    });
    el(p2, 'text', { x: 177, y: 356, class: 'ph-kicker', 'text-anchor': 'middle' }, 'SUSPEND OLD CATEGORIES');
    el(p2, 'text', { x: 177, y: 396, class: 'ph-italic', 'text-anchor': 'middle' }, '“Why did 400 pages cancel?”');

    // Panel 3: The First Word -> New Inheritable Normative Structure
    const p3 = plate(root, 774, 8, 354, 420, '03 · THE FIRST WORD');
    const canon = g(p3, 177, 196);
    el(canon, 'polygon', { points: '0,-78 92,-26 -92,-26', fill: M.washMid, stroke: M.ink, 'stroke-width': 2.2 });
    [-62, 0, 62].forEach(cx => el(canon, 'line', { x1: cx, y1: -26, x2: cx, y2: 72, stroke: M.ink, 'stroke-width': 3 }));
    el(canon, 'rect', { x: -98, y: 72, width: 196, height: 14, fill: M.ink });
    el(canon, 'polygon', { points: '0,-62 16,-46 0,-30 -16,-46', fill: M.paper, stroke: M.ink, 'stroke-width': 1.8 });
    el(p3, 'text', { x: 177, y: 344, class: 'ph-kicker', 'text-anchor': 'middle' }, 'NEW NORMATIVE STRUCTURE');
    el(p3, 'text', { x: 177, y: 396, class: 'ph-italic', 'text-anchor': 'middle' }, 'Computation elevated into thought');

    const b1 = el(root, 'path', { d: 'M358 204 H385', fill: 'none', stroke: M.ink, 'stroke-width': 2, 'marker-end': `url(#${svg.id}-arr)` });
    const b2 = el(root, 'path', { d: 'M743 204 H770', fill: 'none', stroke: M.ink, 'stroke-width': 2, 'marker-end': `url(#${svg.id}-arr)` });

    return elapsed => {
      const t = (elapsed % 7500) / 7500;
      tangles.forEach((tg, i) => tg.setAttribute('opacity', String(0.25 + 0.55 * (1 - smooth((t - i * 0.03) / 0.35)))));
      const gemScale = 0.92 + 0.14 * Math.sin(elapsed * 0.004);
      gem.setAttribute('transform', `translate(268 196) scale(${gemScale}) translate(-268 -196)`);
      fever.setAttribute('transform', `translate(${Math.sin(elapsed * 0.018) * 2.5} ${Math.cos(elapsed * 0.015) * 2.5})`);
      canon.setAttribute('opacity', String(0.58 + 0.42 * smooth((t - 0.50) / 0.25)));
      b1.setAttribute('opacity', '0.85');
      b2.setAttribute('opacity', '0.85');
    };
  }

  const builders = {
    crisis: buildCrisis,
    'plane-2d': buildPlane2D,
    'two-cracks': buildTwoCracks,
    rosemary: buildRosemary,
    'beyond-intro': buildBeyondIntro,
    chiasm: buildChiasm,
    'seeing-with': buildSeeingWith,
    'forgotten-intro': buildForgottenIntro,
    'z-axis': buildZAxis,
    abschattung: buildAbschattung,
    'proof-wall': buildProofWall,
    'space-fold': buildSpaceFold,
    technisierung: buildTechnisierung,
    probe: buildProbe,
  };

  function build() {
    document.querySelectorAll('[data-phenom-scene]').forEach(slide => {
      const svg = slide.querySelector('.ph-scene');
      addDefs(svg);
      const fn = builders[slide.dataset.phenomScene](svg);
      scenes.set(slide.dataset.phenomScene, fn);
      fn(0);
    });
  }

  function render(slide, elapsed) {
    scenes.get(slide?.dataset.phenomScene)?.(elapsed);
  }

  window.PhenomScenes = { build, render };
})();
