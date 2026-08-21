/**
 * The equation sheet drawer.
 *
 * Present on every page. The contents are fetched from the server the first
 * time it is opened - already rendered, already ordered, with the sections
 * relevant to this demo marked - so a page that never opens it never pays for
 * it, and no equation is ever duplicated into JavaScript.
 *
 * Keyboard: `e` toggles, `Escape` closes.
 */

const STORAGE_KEY = 'physics-playground:equation-sheet';

const panel = document.getElementById('equation-sheet');
const toggle = document.getElementById('equation-sheet-toggle');

if (panel && toggle) {
  const body = panel.querySelector('[data-role="body"]');
  const filter = panel.querySelector('[data-role="filter"]');
  const closeButton = panel.querySelector('[data-role="close"]');

  let loaded = false;

  /** Remember the drawer state across pages; a student who opened it once is
   *  usually working through a derivation and wants it to stay open. */
  const remember = (open) => {
    try {
      localStorage.setItem(STORAGE_KEY, open ? 'open' : 'closed');
    } catch {
      /* Private browsing, or storage disabled. The drawer still works. */
    }
  };

  const wasOpen = () => {
    try {
      return localStorage.getItem(STORAGE_KEY) === 'open';
    } catch {
      return false;
    }
  };

  async function load() {
    if (loaded) return;
    loaded = true;
    const topics = panel.dataset.topics || '';
    try {
      const response = await fetch(`/api/equations?topics=${encodeURIComponent(topics)}`);
      if (!response.ok) throw new Error(response.statusText);
      body.innerHTML = await response.text();
    } catch (error) {
      loaded = false;
      body.innerHTML = '<p class="sheet__empty">Could not load the equation sheet. ' +
        '<a href="/equations">Open it as a page</a> instead.</p>';
    }
  }

  function setOpen(open, { focus = true } = {}) {
    panel.classList.toggle('is-open', open);
    panel.setAttribute('aria-hidden', String(!open));
    toggle.setAttribute('aria-expanded', String(open));
    remember(open);
    if (open) {
      load();
      if (focus) filter.focus();
    } else if (focus) {
      toggle.focus();
    }
  }

  toggle.addEventListener('click', () => setOpen(!panel.classList.contains('is-open')));
  closeButton.addEventListener('click', () => setOpen(false));

  /** Filter on the text of each entry. Sections and sub-headings that end up
   *  with nothing under them get hidden too, so the panel never shows an empty
   *  heading. */
  filter.addEventListener('input', () => {
    const needle = filter.value.trim().toLowerCase();

    for (const section of body.querySelectorAll('.sheet-section')) {
      let visibleInSection = 0;

      for (const group of section.querySelectorAll('h3')) {
        let visibleInGroup = 0;
        let node = group.nextElementSibling;
        while (node && node.tagName !== 'H3') {
          const items = node.tagName === 'UL' ? [...node.children] : [node];
          for (const item of items) {
            const hit = !needle || item.textContent.toLowerCase().includes(needle);
            item.hidden = !hit;
            if (hit) visibleInGroup += 1;
          }
          node = node.nextElementSibling;
        }
        group.hidden = visibleInGroup === 0;
        visibleInSection += visibleInGroup;
      }

      const titleHit = needle && section.dataset.title.toLowerCase().includes(needle);
      section.hidden = needle !== '' && visibleInSection === 0 && !titleHit;
      if (needle) section.open = true;
    }
  });

  document.addEventListener('keydown', (event) => {
    const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName ?? '');
    if (event.key === 'Escape' && panel.classList.contains('is-open')) {
      setOpen(false);
    } else if (event.key.toLowerCase() === 'e' && !typing && !event.metaKey && !event.ctrlKey) {
      setOpen(!panel.classList.contains('is-open'));
    }
  });

  if (wasOpen()) setOpen(true, { focus: false });
}
