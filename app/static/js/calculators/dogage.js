  (function () {
    const yearsInput = document.getElementById('years');
    const monthsHidden = document.getElementById('months');
    const monthsUi = document.getElementById('months-ui');
    const sizeSelect = document.getElementById('size');
    const breedPreset = document.getElementById('breed-preset');
    const sizeButtons = Array.from(document.querySelectorAll('[data-size-btn]'));
    const sizeCards = Array.from(document.querySelectorAll('[data-size-card]'));

    const humanYearsEl = document.getElementById('live-human-years');
    const dogAgeTextEl = document.getElementById('live-dog-age-text');
    const sizeLabelEl = document.getElementById('live-size-label');

    const sizeRates = {
      small: { rate: 4.0, label: 'Small (< 20 lbs)' },
      medium: { rate: 5.0, label: 'Medium (21–50 lbs)' },
      large: { rate: 6.0, label: 'Large (51–90 lbs)' },
      giant: { rate: 7.5, label: 'Giant (> 90 lbs)' }
    };

    function computeHumanYears(totalYears, sizeKey) {
      if (totalYears <= 0) return 0;
      if (totalYears <= 1) return Math.round(totalYears * 15);
      if (totalYears <= 2) return Math.round(15 + (totalYears - 1) * 9);
      const cfg = sizeRates[sizeKey] || sizeRates.small;
      return Math.round(24 + (totalYears - 2) * cfg.rate);
    }

    function syncVisualState() {
      const yrs = Math.max(0, Math.min(25, parseInt(yearsInput.value || '0', 10) || 0));
      const mos = Math.max(0, Math.min(11, parseInt((monthsUi ? monthsUi.value : monthsHidden.value) || '0', 10) || 0));
      const sz = sizeSelect.value || 'small';
      const totalYears = Number((yrs + mos / 12).toFixed(1));

      if (monthsHidden) monthsHidden.value = String(mos);
      if (monthsUi) monthsUi.value = String(mos);

      sizeButtons.forEach(btn => {
        const active = btn.getAttribute('data-size-btn') === sz;
        btn.classList.toggle('border-[#19C48A]', active);
        btn.classList.toggle('bg-[#ECFDF5]', active);
        btn.classList.toggle('text-[#059669]', active);
        btn.classList.toggle('border-[#E5E7EB]', !active);
        btn.classList.toggle('bg-white', !active);
        btn.classList.toggle('text-[#4B5563]', !active);
      });

      sizeCards.forEach(card => {
        const active = card.getAttribute('data-size-card') === sz;
        card.classList.toggle('border-[#19C48A]', active);
        card.classList.toggle('bg-[#ECFDF5]/60', active);
        card.classList.toggle('border-[#F1F5F9]', !active);
        card.classList.toggle('bg-[#FAFBFD]', !active);
      });

      if (humanYearsEl) {
        humanYearsEl.textContent = String(computeHumanYears(totalYears, sz));
      }
      if (dogAgeTextEl) {
        dogAgeTextEl.textContent = String(totalYears);
      }
      if (sizeLabelEl && sizeRates[sz]) {
        sizeLabelEl.textContent = sizeRates[sz].label;
      }

      ['small', 'medium', 'large', 'giant'].forEach(key => {
        const el = document.getElementById(`equiv-${key}`);
        if (el) {
          el.textContent = `${computeHumanYears(totalYears, key)}y`;
        }
      });
    }

    sizeButtons.forEach(btn => {
      btn.addEventListener('click', () => {
        sizeSelect.value = btn.getAttribute('data-size-btn');
        if (breedPreset) breedPreset.value = '';
        syncVisualState();
      });
    });

    if (breedPreset) {
      breedPreset.addEventListener('change', () => {
        if (breedPreset.value) {
          sizeSelect.value = breedPreset.value;
          syncVisualState();
        }
      });
    }

    if (yearsInput) yearsInput.addEventListener('input', syncVisualState);
    if (monthsUi) monthsUi.addEventListener('change', syncVisualState);

    syncVisualState();
  })();