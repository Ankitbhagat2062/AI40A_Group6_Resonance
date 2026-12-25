  (function () {
    const weeksInput = document.getElementById('age_weeks');
    const weightInput = document.getElementById('current_weight_lbs');
    const sizeSelect = document.getElementById('size_class');
    const metricToggle = document.getElementById('metric-toggle');
    const unitSuffix = document.getElementById('weight-unit-suffix');

    const statAdultWeight = document.getElementById('stat-adult-weight');
    const statRemainingGain = document.getElementById('stat-remaining-gain');
    const statWeeksLeft = document.getElementById('stat-weeks-left');
    const statSizeCategory = document.getElementById('stat-size-category');
    const statSizeSub = document.getElementById('stat-size-sub');
    const statGrowthPct = document.getElementById('stat-growth-pct');
    const statGrowthBar = document.getElementById('stat-growth-bar');
    const statPhaseName = document.getElementById('stat-phase-name');
    const statAgeWkLabel = document.getElementById('stat-age-wk-label');
    const statClosureWkLabel = document.getElementById('stat-closure-wk-label');

    const sizeMap = {
      toy: { short: 'Toy', label: 'Toy (< 12 lbs)', closure: 40 },
      small: { short: 'Small', label: 'Small (12–25 lbs)', closure: 48 },
      medium: { short: 'Medium', label: 'Medium (26–55 lbs)', closure: 56 },
      large: { short: 'Large', label: 'Large (56–90 lbs)', closure: 72 },
      giant: { short: 'Giant', label: 'Giant (90+ lbs)', closure: 96 }
    };

    function formatWeight(lbs, useKg) {
      if (useKg) {
        return `${(lbs * 0.45359237).toFixed(1)} kg`;
      }
      return `${Number(lbs).toFixed(1)} lbs`;
    }

    function updateGrowthPreview() {
      const wks = Math.max(4, Math.min(104, parseInt(weeksInput.value || '16', 10) || 16));
      const lbs = Math.max(1, Math.min(200, parseFloat(weightInput.value || '24') || 24));
      const szKey = sizeSelect.value || 'large';
      const cfg = sizeMap[szKey] || sizeMap.large;
      const useKg = Boolean(metricToggle && metricToggle.checked);

      const ratio = Math.min(1, wks / cfg.closure);
      const maturity = Math.max(5, Math.min(100, Math.round(Math.pow(ratio, 0.72) * 100)));
      const projectedLbs = lbs / (maturity / 100);
      const remainingLbs = Math.max(0, projectedLbs - lbs);
      const weeksLeft = Math.max(0, cfg.closure - wks);
      const phase = wks < 24 ? 'Puppyhood' : (wks < cfg.closure ? 'Adolescence' : 'Mature Adult');

      if (unitSuffix) unitSuffix.textContent = useKg ? 'kg' : 'lbs';
      if (statAdultWeight) {
        const val = useKg ? (projectedLbs * 0.45359237).toFixed(1) : projectedLbs.toFixed(1);
        const unit = useKg ? 'kg' : 'lbs';
        statAdultWeight.innerHTML = `${val} <span class="text-xs font-semibold text-[#6B7280]">${unit}</span>`;
      }
      if (statRemainingGain) {
        statRemainingGain.textContent = formatWeight(remainingLbs, useKg);
      }
      if (statWeeksLeft) {
        statWeeksLeft.textContent = `${weeksLeft} wks`;
      }
      if (statSizeCategory) statSizeCategory.textContent = cfg.short;
      if (statSizeSub) statSizeSub.textContent = `${cfg.label} · Closure ~wk ${cfg.closure}`;
      if (statGrowthPct) statGrowthPct.textContent = `${maturity}% Grown`;
      if (statGrowthBar) statGrowthBar.style.width = `${maturity}%`;
      if (statPhaseName) statPhaseName.textContent = phase;
      if (statAgeWkLabel) statAgeWkLabel.textContent = String(wks);
      if (statClosureWkLabel) statClosureWkLabel.textContent = String(cfg.closure);
    }

    if (weeksInput) weeksInput.addEventListener('input', updateGrowthPreview);
    if (weightInput) weightInput.addEventListener('input', updateGrowthPreview);
    if (sizeSelect) sizeSelect.addEventListener('change', updateGrowthPreview);
    if (metricToggle) metricToggle.addEventListener('change', updateGrowthPreview);

    updateGrowthPreview();
  })();