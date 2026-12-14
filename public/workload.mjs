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

const ZH_ERRORS = new Map([
  ['Cartons must be a whole number from 1 to 1,000,000.', '货物箱数必须为 1 至 1,000,000 的整数。'],
  ['SKUs must be a whole number from 1 to 1,000,000.', 'SKU 种类数必须为 1 至 1,000,000 的整数。'],
  ['Crew must be a whole number from 1 to 1,000,000.', '作业人数必须为 1 至 1,000,000 的整数。'],
  ['SKU count cannot exceed carton count.', 'SKU 种类数不得超过货物箱数。'],
  ['Handling must be standard or special.', '请选择普通或特殊搬运。'],
  ['Maximum crew must be 1–64.', '比较人数上限必须为 1 至 64 的整数。'],
  ['Target must be 0.5–168 hours in half-hour steps.', '目标时长必须为 0.5 至 168 小时，以半小时为单位。']
]);
export function workloadCopy(lang = 'en') {
  const zh = lang === 'zh-CN';
  return {
    result: v => zh ? '预计总工时：' + v.workerHours + ' | 每人计划工时：' + v.plannedHours + ' | 取整后总工时：' + v.billableHours : 'Estimated worker-hours: ' + v.workerHours + ' | Planned hours per worker: ' + v.plannedHours + ' | Rounded total worker-hours: ' + v.billableHours,
    comparison: crew => crew === null ? (zh ? '所比较的人员配置均无法满足示例目标时长。' : 'No tested crew meets the illustrative time target.') : (zh ? '满足目标时长且取整后总工时最少的方案：' + crew + ' 人。总工时相同时优先选择人数较少的方案。' : 'Lowest rounded labour hours among options meeting the target: ' + crew + ' crew member(s). Ties favor the smaller crew.'),
    status: meets => zh ? (meets ? '满足目标' : '超过目标时长') : (meets ? 'Meets target' : 'Exceeds target'),
    error: e => zh ? (ZH_ERRORS.get(e.message) || '无法计算，请检查输入。') : e.message,
    unavailable: zh ? '暂时无法比较，请检查输入。' : 'Comparison unavailable. Review the inputs.'
  };
}

if (typeof document !== 'undefined') {
  const copy = workloadCopy(document.documentElement.lang);
  const form = document.querySelector('#workload-form');
  const result = document.querySelector('#workload-result');
  const comparison = document.querySelector('#crew-comparison');
  const tbody = document.querySelector('#crew-rows');
  function render() {
    tbody.replaceChildren();
    comparison.textContent = '';
    try {
      const v = workload(form.elements.cartons.value, form.elements.skus.value, form.elements.crew.value, form.elements.special.checked);
      result.textContent = copy.result(v);
    } catch (error) {
      result.textContent = copy.error(error);
      comparison.textContent = copy.unavailable;
      return;
    }
    try {
      const plan = compareCrews(form.elements.cartons.value, form.elements.skus.value, form.elements.maximum.value, form.elements.target.value, form.elements.special.checked);
      comparison.textContent = copy.comparison(plan.recommendedCrew);
      for (const row of plan.rows) {
        const tr = document.createElement('tr');
        for (const value of [row.crew, row.plannedHours, row.billableHours, copy.status(row.meetsTarget)]) {
          const cell = document.createElement('td'); cell.textContent = value; tr.append(cell);
        }
        tbody.append(tr);
      }
    } catch (error) { comparison.textContent = copy.error(error); }
  }
  form.addEventListener('input', render);
  form.addEventListener('submit', event => { event.preventDefault(); render(); });
  render();
}
