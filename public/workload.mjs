// Educational workload only; not a quote or measured productivity.
// Exact integer arithmetic for the bundled demo policy; see parity test.
export function workload(cartons, skus, crew, special = false) {
  const integer = (value, name) => {
    if (!/^[0-9]{1,7}$/.test(String(value)) || Number(value) < 1 || Number(value) > 1000000) throw new RangeError(name + ' must be a whole number from 1 to 1,000,000.');
    return BigInt(value);
  };
  const c = integer(cartons, 'Cartons'), s = integer(skus, 'SKUs'), n = integer(crew, 'Crew');
  if (s > c) throw new RangeError('SKU count cannot exceed carton count.');
  if (typeof special !== 'boolean') throw new TypeError('Handling must be standard or special.');
  // 0.75 + cartons / 70 * (1 + (skus - 1) / 100) * (1 or 1.25).
  const numerator = 21000n + c * (s + 99n) * (special ? 5n : 4n);
  const denominator = 28000n;
  const milli = (numerator * 1000n + denominator / 2n) / denominator;
  const halfHours = (2n * numerator + denominator * n - 1n) / (denominator * n);
  const fixed = (v, scale, decimals) => String(v / scale) + '.' + String(v % scale).padStart(decimals, '0');
  const halves = v => fixed(v * 5n, 10n, 1);
  return { workerHours: fixed(milli, 1000n, 3), plannedHours: halves(halfHours), billableHours: halves(halfHours * n) };
}
export function compareCrews(cartons, skus, maximum, targetHours, special = false) {
  if (!/^[0-9]{1,2}$/.test(String(maximum)) || Number(maximum) < 1 || Number(maximum) > 64) throw new RangeError('Maximum crew must be 1–64.');
  if (!/^[0-9]{1,3}(?:\.[05])?$/.test(String(targetHours)) || Number(targetHours) < 0.5 || Number(targetHours) > 168) throw new RangeError('Target must be 0.5–168 hours in half-hour steps.');
  const rows = [];
  for (let crew = 1; crew <= Number(maximum); crew++) {
    const result = workload(cartons, skus, crew, special);
    rows.push({crew, plannedHours: result.plannedHours, billableHours: result.billableHours, meetsTarget: Number(result.plannedHours) <= Number(targetHours)});
  }
  const best = rows.filter(row => row.meetsTarget).sort((a,b) => Number(a.billableHours)-Number(b.billableHours) || a.crew-b.crew)[0];
  return {rows, recommendedCrew: best?.crew ?? null};
}

if (typeof document !== 'undefined') {
  const form = document.querySelector('#workload-form');
  const result = document.querySelector('#workload-result');
  const comparison = document.querySelector('#crew-comparison');
  const tbody = document.querySelector('#crew-rows');
  function render() {
    tbody.replaceChildren();
    comparison.textContent = '';
    try {
      const v = workload(form.elements.cartons.value, form.elements.skus.value, form.elements.crew.value, form.elements.special.checked);
      result.textContent = 'Estimated worker-hours: ' + v.workerHours + ' | Planned hours per worker: ' + v.plannedHours + ' | Rounded total worker-hours: ' + v.billableHours;
      const plan = compareCrews(form.elements.cartons.value, form.elements.skus.value, form.elements.maximum.value, form.elements.target.value, form.elements.special.checked);
      comparison.textContent = plan.recommendedCrew === null
        ? 'No tested crew meets the illustrative time target.'
        : 'Lowest rounded labour hours among options meeting the target: ' + plan.recommendedCrew + ' crew member(s). Ties favor the smaller crew.';
      for (const row of plan.rows) {
        const tr = document.createElement('tr');
        for (const value of [row.crew, row.plannedHours, row.billableHours, row.meetsTarget ? 'Meets target' : 'Exceeds target']) {
          const cell = document.createElement('td'); cell.textContent = value; tr.append(cell);
        }
        tbody.append(tr);
      }
    } catch (error) { result.textContent = error.message; comparison.textContent = 'Comparison unavailable. Review the inputs.'; }
  }
  form.addEventListener('input', render);
  form.addEventListener('submit', event => { event.preventDefault(); render(); });
  render();
}
