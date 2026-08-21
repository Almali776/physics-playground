/**
 * Wires up any demo page.
 *
 * This file is generic. It reads the demo's declaration out of the page, builds
 * the panel, opens the socket, and hands each frame to the demo's own drawing
 * module - which is the only demo-specific JavaScript in the project.
 *
 * A drawing module exports:
 *
 *     export function createRenderer({ canvas, extra, spec }) {
 *       return {
 *         onFrame(data, meta) {},   // one snapshot from the server
 *         onResize() {},            // optional
 *       };
 *     }
 */

import { DemoSocket } from './socket.js';
import { buildControls, buildReadouts } from './controls.js';

const spec = JSON.parse(document.getElementById('demo-spec').textContent);
const canvas = document.getElementById('stage');
const extra = document.getElementById('demo-extra');
const statusElement = document.getElementById('connection-status');
const pauseButton = document.getElementById('btn-pause');
const resetButton = document.getElementById('btn-reset');

const setStatus = (state) => {
  statusElement.dataset.state = state;
  statusElement.textContent = { connecting: 'connecting…', live: 'live', lost: 'reconnecting…' }[state] ?? state;
};

/** Match the canvas backing store to its displayed size and pixel density. */
function fitCanvas(renderer) {
  const ratio = window.devicePixelRatio || 1;
  const width = canvas.clientWidth;
  if (!width) return;
  const height = Math.round(width * 0.645);
  canvas.width = Math.round(width * ratio);
  canvas.height = Math.round(height * ratio);
  canvas.style.height = `${height}px`;
  renderer?.onResize?.();
}

let renderer = null;
if (spec.clientModule) {
  const module = await import(spec.clientModule);
  renderer = module.createRenderer({ canvas, extra, spec });
}

const socket = new DemoSocket(spec.slug, setStatus);
const updateReadouts = buildReadouts(document.getElementById('readout-panel'), spec.readouts);
const panel = buildControls(
  document.getElementById('control-panel'),
  spec.controls,
  (key, value) => socket.sendControls({ [key]: value }),
);

// Frames arrive faster than the screen refreshes under load; keep only the most
// recent one and draw it on the next animation frame. Drawing is then never a
// reason for the socket to fall behind.
let latest = null;
let scheduled = false;

socket.addEventListener('frame', (event) => {
  latest = event.detail;
  if (scheduled) return;
  scheduled = true;
  requestAnimationFrame(() => {
    scheduled = false;
    const frame = latest;
    if (!frame) return;
    updateReadouts(frame.data.readouts);
    renderer?.onFrame(frame.data, { time: frame.time });
  });
});

pauseButton.addEventListener('click', () => {
  const paused = pauseButton.getAttribute('aria-pressed') === 'true';
  socket.command(paused ? 'resume' : 'pause');
});

socket.addEventListener('status', (event) => {
  const paused = Boolean(event.detail.paused);
  pauseButton.setAttribute('aria-pressed', String(paused));
  pauseButton.textContent = paused ? 'Resume' : 'Pause';
});

resetButton.addEventListener('click', () => {
  panel.reset();
  socket.sendControls(panel.values());
  socket.command('reset');
});

window.addEventListener('resize', () => fitCanvas(renderer));
fitCanvas(renderer);
setStatus('connecting');
