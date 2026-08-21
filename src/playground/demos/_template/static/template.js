/**
 * Drawing code for the template demo.
 *
 * Rename this file to match your demo's slug (`<slug>.js`) and it will be
 * loaded automatically. Its only job is to paint the snapshots the server
 * sends: no physics belongs here.
 */

export function createRenderer({ canvas }) {
  const context = canvas.getContext('2d');
  const ink = getComputedStyle(document.body).getPropertyValue('--accent').trim() || '#1f6feb';

  return {
    /**
     * @param {Object} data  whatever your simulation's snapshot() returned
     */
    onFrame(data) {
      const ratio = window.devicePixelRatio || 1;
      const width = canvas.width / ratio;
      const height = canvas.height / ratio;

      context.setTransform(ratio, 0, 0, ratio, 0, 0);
      context.clearRect(0, 0, width, height);

      const centre = width / 2;
      const x = centre + data.position * (width / 6);
      const y = height / 2;

      context.strokeStyle = ink;
      context.lineWidth = 2;
      context.beginPath();
      context.moveTo(centre - width / 3, y);
      context.lineTo(x, y);
      context.stroke();

      context.fillStyle = ink;
      context.beginPath();
      context.arc(x, y, 22, 0, Math.PI * 2);
      context.fill();
    },

    onResize() {},
  };
}
