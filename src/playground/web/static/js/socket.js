/**
 * Thin WebSocket client for a live demo.
 *
 * Speaks the protocol documented in playground/web/stream.py and knows nothing
 * about physics: it hands whole frames to whoever asked for them.
 */

export class DemoSocket extends EventTarget {
  /**
   * @param {string} slug            demo slug, e.g. "ideal-gas"
   * @param {(state: string) => void} onState  connection state callback
   */
  constructor(slug, onState = () => {}) {
    super();
    this.slug = slug;
    this.onState = onState;
    this.socket = null;
    this.retryDelay = 500;
    this.closedByUs = false;
    this.pendingControls = {};
    this.connect();
    // A reload of the server (uvicorn --reload) drops the socket; reconnecting
    // means an edit to the physics shows up without touching the browser.
    window.addEventListener('beforeunload', () => this.close());
  }

  get url() {
    const scheme = window.location.protocol === 'https:' ? 'wss' : 'ws';
    return `${scheme}://${window.location.host}/ws/demos/${this.slug}`;
  }

  connect() {
    this.onState('connecting');
    const socket = new WebSocket(this.url);
    this.socket = socket;

    socket.addEventListener('open', () => {
      this.retryDelay = 500;
      this.onState('live');
      // Replay whatever the student changed while we were away.
      if (Object.keys(this.pendingControls).length > 0) {
        this.sendControls(this.pendingControls);
      }
    });

    socket.addEventListener('message', (event) => {
      const message = JSON.parse(event.data);
      this.dispatchEvent(new CustomEvent(message.type, { detail: message }));
    });

    socket.addEventListener('close', () => {
      if (this.closedByUs) return;
      this.onState('lost');
      setTimeout(() => this.connect(), this.retryDelay);
      this.retryDelay = Math.min(this.retryDelay * 2, 5000);
    });
  }

  send(message) {
    if (this.socket && this.socket.readyState === WebSocket.OPEN) {
      this.socket.send(JSON.stringify(message));
      return true;
    }
    return false;
  }

  sendControls(values) {
    Object.assign(this.pendingControls, values);
    this.send({ type: 'controls', values });
  }

  command(name) {
    this.send({ type: 'command', name });
  }

  close() {
    this.closedByUs = true;
    if (this.socket) this.socket.close();
  }
}
