/**
 * Builds the control panel and the readout table from a demo's declaration.
 *
 * Every demo in this repository gets its knobs for free: whatever it lists in
 * `controls` and `readouts` on the Python side is what appears here. No demo
 * ever writes panel markup.
 */

const formatNumber = (value, digits) =>
  Number(value).toLocaleString(undefined, {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  });

/** Round a slider value the way its step implies, so 0.30000000004 never shows. */
function stepDigits(step) {
  const text = String(step);
  const dot = text.indexOf('.');
  return dot === -1 ? 0 : text.length - dot - 1;
}

function buildSlider(control, onChange) {
  const digits = stepDigits(control.step);
  const input = Object.assign(document.createElement('input'), {
    type: 'range',
    min: control.min,
    max: control.max,
    step: control.step,
    value: control.default,
    id: `control-${control.key}`,
  });

  const value = document.createElement('span');
  value.className = 'control__value';
  const show = () => {
    value.textContent = `${formatNumber(input.value, digits)}${control.unit ? ' ' + control.unit : ''}`;
  };
  show();

  input.addEventListener('input', () => {
    show();
    onChange(control.key, Number(input.value));
  });

  return { input, value, reset: () => { input.value = control.default; show(); } };
}

function buildToggle(control, onChange) {
  const input = Object.assign(document.createElement('input'), {
    type: 'checkbox',
    checked: Boolean(control.default),
    id: `control-${control.key}`,
  });
  input.addEventListener('change', () => onChange(control.key, input.checked));
  return { input, value: null, reset: () => { input.checked = Boolean(control.default); } };
}

function buildSelect(control, onChange) {
  const input = document.createElement('select');
  input.id = `control-${control.key}`;
  for (const option of control.options) {
    const element = document.createElement('option');
    element.value = option.value;
    element.textContent = option.label;
    element.selected = option.value === control.default;
    input.append(element);
  }
  input.addEventListener('change', () => onChange(control.key, input.value));
  return { input, value: null, reset: () => { input.value = control.default; } };
}

const BUILDERS = { slider: buildSlider, toggle: buildToggle, select: buildSelect };

/**
 * Render the control panel.
 * @returns {{reset: () => void, values: () => Object}}
 */
export function buildControls(container, controls, onChange) {
  container.replaceChildren();
  const current = {};
  const widgets = [];

  const handle = (key, value) => {
    current[key] = value;
    onChange(key, value);
  };

  // Group order follows first appearance in the Python declaration.
  const groups = new Map();
  for (const control of controls) {
    if (!groups.has(control.group)) groups.set(control.group, []);
    groups.get(control.group).push(control);
    current[control.key] = control.default;
  }

  for (const [name, members] of groups) {
    const section = document.createElement('section');
    section.className = 'control-group';

    const title = document.createElement('h2');
    title.className = 'control-group__title';
    title.textContent = name;
    section.append(title);

    for (const control of members) {
      const build = BUILDERS[control.kind] ?? buildSlider;
      const widget = build(control, handle);
      widgets.push(widget);

      const wrapper = document.createElement('div');
      wrapper.className = `control control--${control.kind}`;

      const head = document.createElement('div');
      head.className = 'control__head';

      const label = document.createElement('label');
      label.className = 'control__label';
      label.htmlFor = `control-${control.key}`;
      label.textContent = control.label;

      if (control.kind === 'toggle') {
        head.append(widget.input, label);
      } else {
        head.append(label);
        if (widget.value) head.append(widget.value);
      }
      wrapper.append(head);
      if (control.kind !== 'toggle') wrapper.append(widget.input);

      if (control.help) {
        const help = document.createElement('p');
        help.className = 'control__help';
        // textContent, not innerHTML: help strings contain things like <v^2>.
        help.textContent = control.help;
        wrapper.append(help);
      }
      section.append(wrapper);
    }
    container.append(section);
  }

  return {
    values: () => ({ ...current }),
    reset: () => {
      widgets.forEach((widget) => widget.reset());
      for (const control of controls) current[control.key] = control.default;
    },
  };
}

/**
 * Render the readout table.
 * @returns {(values: Object) => void} update function, called once per frame
 */
export function buildReadouts(container, readouts) {
  container.replaceChildren();

  const kinds = new Set(readouts.map((r) => r.origin));
  if (kinds.has('measured') && kinds.has('predicted')) {
    const legend = document.createElement('p');
    legend.className = 'legend';
    legend.innerHTML =
      '<span class="is-measured">measured</span><span class="is-predicted">predicted</span>';
    container.append(legend);
  }

  const cells = new Map();
  for (const readout of readouts) {
    const row = document.createElement('div');
    row.className = `readout readout--${readout.origin}`;
    if (readout.help) row.title = readout.help;

    const label = document.createElement('span');
    label.className = 'readout__label';
    label.textContent = readout.label;

    const value = document.createElement('span');
    value.className = 'readout__value';
    value.textContent = '—';

    row.append(label, value);
    container.append(row);
    cells.set(readout.key, { value, readout });
  }

  return (values) => {
    for (const [key, { value, readout }] of cells) {
      const raw = values?.[key];
      if (raw === undefined || raw === null) continue;
      const unit = readout.unit
        ? `<span class="readout__unit">${readout.unit}</span>`
        : '';
      value.innerHTML = `${formatNumber(raw, readout.digits)}${unit}`;
    }
  };
}
