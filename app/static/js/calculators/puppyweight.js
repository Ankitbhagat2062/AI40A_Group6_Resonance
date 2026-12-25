  (function () {
    const weeksInput = document.getElementById('age_weeks');
    const weightInput = document.getElementById('current_weight_lbs');
    const sizeSelect = document.getElementById('size_class');
    const unitButtons = Array.from(document.querySelectorAll('[data-wt-unit]'));
    const sexButtons = Array.from(document.querySelectorAll('[data-sex-btn]'));
    const copyBtn = document.getElementById('copy-estimate-btn');
    const reminderForm = document.getElementById('growth-reminder-form');

    const adultRangeEl = document.getElementById('pw-adult-range');
    const adultLbsSubEl = document.getElementById('pw-adult-lbs-sub');
    const sizeCatEl = document.getElementById('pw-size-cat');
    const midKgEl = document.getElementById('pw-mid-kg');
    const insightWeeksEl = document.getElementById('pw-insight-weeks');
    const plotDotEl = document.getElementById('pw-plot-dot');

    let activeUnit = 'lbs';

    const sizeConfig = {
      toy: { closure: 40, short: 'Toy Breed', label: 'Toy (< 12 lbs)' },
      small: { closure: 48, short: 'Small Breed', label: 'Small (12–25 lbs)' },
      medium: { closure: 56, short: 'Medium Breed', label: 'Medium (26–55 lbs)' },
      large: { closure: 72, short: 'Large Breed', label: 'Large (56–90 lbs)' },
      giant: { closure: 96, short: 'Giant Breed', label: 'Giant (90+ lbs)' }
    };

    function refreshPuppyPrediction() {
      const wks = Math.max(4, Math.min(52, parseInt(weeksInput.value || '12', 10) || 12));
      const rawVal = Math.max(0.5, parseFloat(weightInput.value || '18.7') || 18.7);
      const lbs = activeUnit === 'kg' ? rawVal / 0.45359237 : rawVal;
      const sz = sizeSelect.value || 'large';
      const cfg = sizeConfig[sz] || sizeConfig.large;

      const frac = Math.min(1, wks / cfg.closure);
      const matPct = Math.max(8, Math.min(100, Math.round(Math.pow(frac, 0.72) * 100)));
      const estLbs = Number((lbs / (matPct / 100)).toFixed(1));
      const lowLbs = Number((estLbs * 0.9).toFixed(1));
      const highLbs = Number((estLbs * 1.1).toFixed(1));
      const estKg = Number((estLbs * 0.45359237).toFixed(1));
      const lowKg = Math.round(lowLbs * 0.45359237);
      const highKg = Math.round(highLbs * 0.45359237);

      if (adultRangeEl) {
        adultRangeEl.innerHTML = `${lowKg}–${highKg}<span class="text-xs font-bold">kg</span>`;
      }
      if (adultLbsSubEl) {
        adultLbsSubEl.textContent = `~${estLbs} lbs (${lowLbs}–${highLbs} lb)`;
      }
      if (sizeCatEl) {
        sizeCatEl.textContent = cfg.short;
      }
      if (midKgEl) {
        midKgEl.textContent = `Midpoint: ${estKg} kg`;
      }
      if (insightWeeksEl) {
        insightWeeksEl.textContent = String(wks);
      }
      if (plotDotEl) {
        const xPos = Math.min(440, Math.max(34, 34 + ((wks / 52) * 280)));
        const yPos = Math.min(170, Math.max(24, 170 - ((matPct / 100) * 135)));
        plotDotEl.setAttribute('cx', xPos.toFixed(1));
        plotDotEl.setAttribute('cy', yPos.toFixed(1));
      }
    }

    unitButtons.forEach(btn => {
      btn.addEventListener('click', () => {
        const nextUnit = btn.getAttribute('data-wt-unit');
        if (nextUnit === activeUnit || !weightInput) return;

        const currentNum = parseFloat(weightInput.value || '0');
        if (!Number.isNaN(currentNum) && currentNum > 0) {
          if (nextUnit === 'kg') {
            weightInput.value = (currentNum * 0.45359237).toFixed(1);
          } else {
            weightInput.value = (currentNum / 0.45359237).toFixed(1);
          }
        }
        activeUnit = nextUnit;

        unitButtons.forEach(b => {
          const isSel = b.getAttribute('data-wt-unit') === activeUnit;
          b.classList.toggle('bg-white', isSel);
          b.classList.toggle('text-[#111827]', isSel);
          b.classList.toggle('shadow-2xs', isSel);
          b.classList.toggle('text-[#6B7280]', !isSel);
        });
        refreshPuppyPrediction();
      });
    });

    sexButtons.forEach(btn => {
      btn.addEventListener('click', () => {
        sexButtons.forEach(b => {
          const sel = b === btn;
          b.classList.toggle('border-[#10B981]', sel);
          b.classList.toggle('bg-[#ECFDF5]', sel);
          b.classList.toggle('text-[#059669]', sel);
          b.classList.toggle('font-bold', sel);
          b.classList.toggle('border-[#E5E7EB]', !sel);
          b.classList.toggle('bg-white', !sel);
          b.classList.toggle('text-[#4B5563]', !sel);
          b.classList.toggle('font-semibold', !sel);
        });
      });
    });

    if (copyBtn && navigator.clipboard) {
      copyBtn.addEventListener('click', () => {
        const text = adultLbsSubEl ? `Estimated Adult Weight: ${adultLbsSubEl.textContent}` : 'Puppy Weight Estimate';
        navigator.clipboard.writeText(text).catch(() => {});
      });
    }

    if (reminderForm) {
      reminderForm.addEventListener('submit', e => {
        e.preventDefault();
        const statusEl = document.getElementById('reminder-status');
        if (statusEl) statusEl.classList.remove('hidden');
      });
    }

    if (weeksInput) weeksInput.addEventListener('input', refreshPuppyPrediction);
    if (weightInput) weightInput.addEventListener('input', refreshPuppyPrediction);
    if (sizeSelect) sizeSelect.addEventListener('change', refreshPuppyPrediction);

    refreshPuppyPrediction();
  })();