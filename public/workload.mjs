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
if (typeof document !== 'undefined') {
  const form = document.querySelector('#workload-form');
  const result = document.querySelector('#workload-result');
  function render() {
    try {
      const v = workload(form.elements.cartons.value, form.elements.skus.value, form.elements.crew.value, form.elements.special.checked);
      result.textContent = 'Estimated worker-hours: ' + v.workerHours + ' | Planned hours per worker: ' + v.plannedHours + ' | Rounded total worker-hours: ' + v.billableHours;
    } catch (error) { result.textContent = error.message; }
  }
  form.addEventListener('input', render);
  form.addEventListener('submit', event => { event.preventDefault(); render(); });
  render();
}
