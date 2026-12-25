  (function () {
    const dateInput = document.getElementById('breeding_date');
    const sizeSelect = document.getElementById('preg-breed-size');
    const sizeButtons = Array.from(document.querySelectorAll('[data-preg-size]'));

    const dueDateEl = document.getElementById('preg-due-date');
    const daysRemEl = document.getElementById('preg-days-remaining');
    const weekEl = document.getElementById('preg-current-week');
    const elapsedEl = document.getElementById('preg-days-elapsed');
    const trimesterEl = document.getElementById('preg-trimester-badge');
    const windowEl = document.getElementById('preg-window-label');
    const nutritionEl = document.getElementById('preg-nutrition-label');
    const barEl = document.getElementById('preg-progress-bar');

    const sizeOffsets = {
      small: { days: 62, start: 58, end: 67 },
      medium: { days: 63, start: 59, end: 68 },
      large: { days: 63, start: 60, end: 68 },
      giant: { days: 64, start: 60, end: 69 }
    };

    function formatShortDate(d) {
      return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
    }

    function updateForecastLive() {
      if (!dateInput || !dateInput.value) return;
      const parts = dateInput.value.split('-').map(Number);
      if (parts.length !== 3) return;

      const breeding = new Date(parts[0], parts[1] - 1, parts[2]);
      if (Number.isNaN(breeding.getTime())) return;

      const sz = (sizeSelect && sizeSelect.value) || 'small';
      const cfg = sizeOffsets[sz] || sizeOffsets.small;

      const due = new Date(breeding.getFullYear(), breeding.getMonth(), breeding.getDate() + cfg.days);
      const today = new Date();
      const todayMid = new Date(today.getFullYear(), today.getMonth(), today.getDate());

      const msPerDay = 1000 * 60 * 60 * 24;
      const rawElapsed = Math.round((todayMid - breeding) / msPerDay);
      const elapsed = Math.max(0, rawElapsed);
      const remaining = Math.max(0, cfg.days - elapsed);
      const currentWeek = Math.max(1, Math.min(10, Math.floor(elapsed / 7) + 1));
      const pct = Math.max(4, Math.min(100, Math.round((elapsed / cfg.days) * 100)));

      let trimester = 'First Trimester (Weeks 1–3)';
      let nutrition = '1.0x Maintenance';
      if (elapsed >= 42) {
        trimester = 'Third Trimester (Weeks 7–9)';
        nutrition = '1.3x–1.6x Energy';
      } else if (elapsed >= 21) {
        trimester = 'Second Trimester (Weeks 4–6)';
        nutrition = '1.1x–1.3x Energy';
      }

      if (dueDateEl) dueDateEl.textContent = formatShortDate(due);
      if (daysRemEl) daysRemEl.textContent = String(remaining);
      if (weekEl) weekEl.textContent = String(currentWeek);
      if (elapsedEl) elapsedEl.textContent = String(elapsed);
      if (trimesterEl) trimesterEl.textContent = trimester;
      if (windowEl) windowEl.textContent = `Day ${cfg.start} – Day ${cfg.end}`;
      if (nutritionEl) nutritionEl.textContent = nutrition;
      if (barEl) barEl.style.width = `${pct}%`;

      sizeButtons.forEach(btn => {
        const active = btn.getAttribute('data-preg-size') === sz;
        btn.classList.toggle('border-[#19C48A]', active);
        btn.classList.toggle('bg-[#ECFDF5]', active);
        btn.classList.toggle('text-[#059669]', active);
        btn.classList.toggle('border-[#E5E7EB]', !active);
        btn.classList.toggle('bg-white', !active);
        btn.classList.toggle('text-[#6B7280]', !active);
      });
    }

    sizeButtons.forEach(btn => {
      btn.addEventListener('click', () => {
        if (sizeSelect) sizeSelect.value = btn.getAttribute('data-preg-size');
        updateForecastLive();
      });
    });

    if (dateInput) dateInput.addEventListener('change', updateForecastLive);
    updateForecastLive();
  })();