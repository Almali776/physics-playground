/**
 * Drawing code for the ideal gas demo.
 *
 * This module receives snapshots and paints them. It contains no physics: every
 * number it draws was computed by src/playground/demos/ideal_gas/simulation.py.
 *
 * Three things are drawn:
 *   1. the box, its piston, and the atoms (coloured by speed);
 *   2. the ideal gas law with the current numbers substituted in;
 *   3. the measured speed distribution against the Maxwell-Boltzmann curve.
 */

/** Widest the container can get, in nm. Fixing the scale means a narrower box
 *  actually looks narrower, instead of being silently rescaled to fit. */
const MAX_WIDTH_NM = 26;
const PADDING = 26;

/** Blue (slow) through to red (fast). Speed arrives pre-normalised to 0..1. */
function speedColour(t) {
  const hue = 215 - 215 * Math.min(Math.max(t, 0), 1);
  return `hsl(${hue} 78% 55%)`;
}

function readTheme() {
  const style = getComputedStyle(document.body);
  return {
    ink: style.getPropertyValue('--ink').trim() || '#16191f',
    faint: style.getPropertyValue('--ink-faint').trim() || '#7b8496',
    line: style.getPropertyValue('--line').trim() || '#dfe3ea',
    surface: style.getPropertyValue('--surface').trim() || '#fff',
    paper: style.getPropertyValue('--paper').trim() || '#f7f8fa',
    measured: style.getPropertyValue('--measured').trim() || '#0f7b6c',
    predicted: style.getPropertyValue('--predicted').trim() || '#8a5cf6',
    accent: style.getPropertyValue('--accent').trim() || '#1f6feb',
  };
}

function buildExtraPanel(extra) {
  extra.innerHTML = `
    <div class="gas-equation" aria-live="off">
      <div class="gas-equation__side gas-equation__side--measured">
        <span class="gas-equation__symbol">P &middot; V</span>
        <span class="gas-equation__value" data-role="pv">—</span>
        <span class="gas-equation__note">measured from wall impacts</span>
      </div>
      <span class="gas-equation__equals">=</span>
      <div class="gas-equation__side gas-equation__side--predicted">
        <span class="gas-equation__symbol">N &middot; k<sub>B</sub> &middot; T</span>
        <span class="gas-equation__value" data-role="nkt">—</span>
        <span class="gas-equation__note">predicted by the ideal gas law</span>
      </div>
      <div class="gas-equation__ratio">
        <span class="gas-equation__ratio-value" data-role="ratio">—</span>
        <span class="gas-equation__note">ratio</span>
      </div>
    </div>
    <figure class="gas-histogram">
      <canvas data-role="histogram" width="900" height="200"></canvas>
      <figcaption>
        Speed distribution: <b class="is-measured">bars</b> are this box right now,
        the <b class="is-predicted">curve</b> is Maxwell&ndash;Boltzmann at the measured
        temperature. Nobody imposed the curve &mdash; collisions produce it.
      </figcaption>
    </figure>
  `;
  return {
    pv: extra.querySelector('[data-role="pv"]'),
    nkt: extra.querySelector('[data-role="nkt"]'),
    ratio: extra.querySelector('[data-role="ratio"]'),
    histogram: extra.querySelector('[data-role="histogram"]'),
  };
}

export function createRenderer({ canvas, extra }) {
  const context = canvas.getContext('2d');
  const panel = buildExtraPanel(extra);
  const histogramContext = panel.histogram.getContext('2d');
  let theme = readTheme();

  window.matchMedia?.('(prefers-color-scheme: dark)')
    ?.addEventListener?.('change', () => { theme = readTheme(); });

  function drawBox(data, ratio) {
    const width = canvas.width / ratio;
    const height = canvas.height / ratio;
    const scale = (width - 2 * PADDING) / MAX_WIDTH_NM;
    const boxWidth = data.box.width * scale;
    const boxHeight = data.box.height * scale;
    const left = PADDING;
    const top = (height - boxHeight) / 2;

    context.setTransform(ratio, 0, 0, ratio, 0, 0);
    context.clearRect(0, 0, width, height);

    // The gas.
    context.fillStyle = theme.paper;
    context.fillRect(left, top, boxWidth, boxHeight);

    // Walls: three fixed, one piston.
    context.lineWidth = 2;
    context.strokeStyle = theme.line;
    context.strokeRect(left, top, boxWidth, boxHeight);

    const pistonX = left + boxWidth;
    context.fillStyle = theme.accent;
    context.fillRect(pistonX - 3, top, 7, boxHeight);
    context.fillRect(pistonX + 4, top + boxHeight / 2 - 14, 26, 28);
    context.beginPath();
    context.moveTo(pistonX + 30, top + boxHeight / 2 - 8);
    context.lineTo(pistonX + 30, top + boxHeight / 2 + 8);
    context.stroke();

    // Atoms.
    const { x, y, speed } = data.particles;
    // Drawn at their true size, so "the atoms take up no room" is something you
    // can see rather than something you are told. The floor only stops the very
    // smallest setting from becoming invisible.
    const radius = Math.max(data.radius * scale, 1.2);
    for (let i = 0; i < x.length; i += 1) {
      context.beginPath();
      context.arc(left + x[i] * scale, top + (data.box.height - y[i]) * scale, radius, 0, Math.PI * 2);
      context.fillStyle = speedColour(speed[i]);
      context.fill();
    }

    // Scale bar, so "nanometre" stays a real distance rather than a word.
    context.strokeStyle = theme.faint;
    context.fillStyle = theme.faint;
    context.lineWidth = 1;
    context.font = '11px ui-monospace, monospace';
    const barY = top + boxHeight + 16;
    context.beginPath();
    context.moveTo(left, barY);
    context.lineTo(left + 5 * scale, barY);
    context.stroke();
    context.fillText('5 nm', left + 5 * scale + 8, barY + 4);
    context.fillText(
      `${data.box.width.toFixed(1)} nm wide`,
      left + boxWidth - 78,
      top - 8,
    );
  }

  function drawHistogram(histogram) {
    const canvasWidth = panel.histogram.width;
    const canvasHeight = panel.histogram.height;
    const bottom = canvasHeight - 26;
    histogramContext.clearRect(0, 0, canvasWidth, canvasHeight);
    if (!histogram.counts.length) return;

    const peak = Math.max(...histogram.counts, ...histogram.theory) || 1;
    const scaleY = (bottom - 12) / peak;
    const barWidth = (canvasWidth - 40) / histogram.counts.length;

    histogramContext.fillStyle = theme.measured;
    histogramContext.globalAlpha = 0.55;
    histogram.counts.forEach((value, index) => {
      const barHeight = value * scaleY;
      histogramContext.fillRect(20 + index * barWidth, bottom - barHeight, barWidth - 1.5, barHeight);
    });
    histogramContext.globalAlpha = 1;

    histogramContext.strokeStyle = theme.predicted;
    histogramContext.lineWidth = 2;
    histogramContext.beginPath();
    histogram.theory.forEach((value, index) => {
      const px = 20 + (index + 0.5) * barWidth;
      const py = bottom - value * scaleY;
      if (index === 0) histogramContext.moveTo(px, py);
      else histogramContext.lineTo(px, py);
    });
    histogramContext.stroke();

    // Axis: a few speed labels in m/s.
    histogramContext.strokeStyle = theme.line;
    histogramContext.lineWidth = 1;
    histogramContext.beginPath();
    histogramContext.moveTo(20, bottom);
    histogramContext.lineTo(canvasWidth - 20, bottom);
    histogramContext.stroke();

    histogramContext.fillStyle = theme.faint;
    histogramContext.font = '12px ui-monospace, monospace';
    const last = histogram.edges.length - 1;
    [0, Math.floor(last / 2), last].forEach((index) => {
      const px = 20 + (index / last) * (canvasWidth - 40);
      histogramContext.fillText(`${Math.round(histogram.edges[index])}`, px - 12, bottom + 16);
    });
    histogramContext.fillText('speed (m/s)', canvasWidth - 100, bottom + 16);
  }

  function updateEquation(equation) {
    const pv = equation.pressureArea;
    const nkt = equation.thermalEnergy;
    panel.pv.textContent = `${pv.toFixed(2)} zJ`;
    panel.nkt.textContent = `${nkt.toFixed(2)} zJ`;
    panel.ratio.textContent = nkt > 0 ? (pv / nkt).toFixed(2) : '—';
  }

  return {
    onFrame(data) {
      const ratio = window.devicePixelRatio || 1;
      drawBox(data, ratio);
      drawHistogram(data.histogram);
      updateEquation(data.equation);
    },
    onResize() {
      /* Nothing cached: the next frame redraws at the new size. */
    },
  };
}
