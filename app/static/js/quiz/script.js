
  (function () {
    const form = document.getElementById('breed-quiz-form');
    if (!form) return;

    const steps = Array.from(form.querySelectorAll('[data-quiz-step]'));
    const stepLabel = document.getElementById('quiz-step-label');
    const progressPct = document.getElementById('quiz-progress-pct');
    const progressBar = document.getElementById('quiz-progress-bar');
    const totalSteps = steps.length;

    // Start on first unanswered question (or step 0)
    let currentStep = 0;
    const firstUnanswered = steps.findIndex(step => !step.querySelector('input[type="radio"]:checked'));
    if (firstUnanswered > 0) {
      currentStep = firstUnanswered;
    }

    function syncOptionStyles(stepEl) {
      const cards = stepEl.querySelectorAll('[data-option-card]');
      cards.forEach(card => {
        const input = card.querySelector('input[type="radio"]');
        const badge = card.querySelector('[data-check-badge]');
        const iconBox = card.querySelector('[data-icon-badge]');
        const checked = Boolean(input && input.checked);

        card.classList.toggle('border-2', checked);
        card.classList.toggle('border-[#19C48A]', checked);
        card.classList.toggle('shadow-[0_10px_26px_-8px_rgba(25,196,138,0.22)]', checked);

        card.classList.toggle('border', !checked);
        card.classList.toggle('border-[#EEF0F4]', !checked);
        card.classList.toggle('shadow-[0_4px_18px_-6px_rgba(15,23,42,0.05)]', !checked);

        if (badge) {
          badge.classList.toggle('hidden', !checked);
          badge.classList.toggle('flex', checked);
        }

        if (iconBox) {
          iconBox.classList.toggle('bg-[#DDF7EE]', checked);
          iconBox.classList.toggle('text-[#10B981]', checked);
          iconBox.classList.toggle('bg-[#F1F3F6]', !checked);
          iconBox.classList.toggle('text-[#374151]', !checked);
        }
      });
    }

    function updateProgress() {
      const answeredCount = steps.filter(step => Boolean(step.querySelector('input[type="radio"]:checked'))).length;
      const pct = Math.round((answeredCount / totalSteps) * 100);
      const displayStep = Math.min(currentStep + 1, totalSteps);

      if (stepLabel) {
        stepLabel.textContent = `QUESTION ${displayStep} OF ${totalSteps}`;
      }
      if (progressPct) {
        progressPct.textContent = `${pct}% Completed`;
      }
      if (progressBar) {
        progressBar.style.width = `${Math.max(pct, Math.round((1 / totalSteps) * 100))}%`;
      }
    }

    function showStep(index) {
      if (index < 0 || index >= totalSteps) return;
      currentStep = index;

      steps.forEach((stepEl, idx) => {
        stepEl.classList.toggle('hidden', idx !== currentStep);
        syncOptionStyles(stepEl);

        const errEl = stepEl.querySelector('[data-step-error]');
        if (errEl) errEl.classList.add('hidden');

        const dots = stepEl.querySelectorAll('[data-jump-step]');
        dots.forEach((dot, dIdx) => {
          const isCurrent = dIdx === currentStep;
          dot.classList.toggle('w-6', isCurrent);
          dot.classList.toggle('bg-[#19C48A]', isCurrent);
          dot.classList.toggle('w-2', !isCurrent);
          dot.classList.toggle('bg-[#E5E7EB]', !isCurrent);
        });
      });

      updateProgress();
      window.scrollTo({ top: 0, behavior: 'smooth' });
    }

    // Initialize styles & progress
    steps.forEach(syncOptionStyles);
    showStep(currentStep);

    // Handle radio selection changes
    form.addEventListener('change', event => {
      if (event.target && event.target.type === 'radio') {
        const parentStep = event.target.closest('[data-quiz-step]');
        if (parentStep) {
          syncOptionStyles(parentStep);
          const errEl = parentStep.querySelector('[data-step-error]');
          if (errEl) errEl.classList.add('hidden');
        }
        updateProgress();
      }
    });

    // Next / Back / Jump step buttons
    form.addEventListener('click', event => {
      const nextBtn = event.target.closest('[data-next-step]');
      if (nextBtn) {
        const stepEl = nextBtn.closest('[data-quiz-step]');
        const hasSelection = Boolean(stepEl && stepEl.querySelector('input[type="radio"]:checked'));
        if (!hasSelection) {
          const errEl = stepEl && stepEl.querySelector('[data-step-error]');
          if (errEl) errEl.classList.remove('hidden');
          return;
        }
        showStep(currentStep + 1);
        return;
      }

      const prevBtn = event.target.closest('[data-prev-step]');
      if (prevBtn) {
        showStep(currentStep - 1);
        return;
      }

      const jumpBtn = event.target.closest('[data-jump-step]');
      if (jumpBtn) {
        const targetIdx = Number(jumpBtn.getAttribute('data-jump-step'));
        showStep(targetIdx);
      }
    });

    // Ensure if user submits directly, any unanswered question is revealed
    form.addEventListener('submit', event => {
      const firstInvalidIdx = steps.findIndex(step => !step.querySelector('input[type="radio"]:checked'));
      if (firstInvalidIdx !== -1) {
        event.preventDefault();
        showStep(firstInvalidIdx);
        const errEl = steps[firstInvalidIdx].querySelector('[data-step-error]');
        if (errEl) errEl.classList.remove('hidden');
      }
    });
  })();