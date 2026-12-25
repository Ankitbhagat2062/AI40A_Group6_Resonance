  (function () {
    const form = document.getElementById('dog-name-form');
    const genderSelect = document.getElementById('gender');
    const styleSelect = document.getElementById('style');
    const coatSelect = document.getElementById('coat');
    const genderButtons = Array.from(document.querySelectorAll('[data-gender-btn]'));
    const styleButtons = Array.from(document.querySelectorAll('[data-style-btn]'));
    const quickCatButtons = Array.from(document.querySelectorAll('[data-quick-cat]'));
    const generateMoreBtn = document.getElementById('generate-more-btn');

    const extraPool = [
      { name: 'Milo', style: 'playful', gender: 'male', meaning: 'Merciful & lively · upbeat, friendly, and quick to learn.' },
      { name: 'Luna', style: 'nordic', gender: 'female', meaning: 'Moonlight · calm, luminous, and memorable.' },
      { name: 'Barnaby', style: 'classic', gender: 'male', meaning: 'Son of consolation · warm, sturdy, and dependable.' },
      { name: 'Clover', style: 'nature', gender: 'female', meaning: 'Lucky meadow leaf · sweet, gentle, and spirited.' },
      { name: 'Fable', style: 'literary', gender: 'unisex', meaning: 'Story & lore · imaginative and expressive.' },
      { name: 'Soren', style: 'nordic', gender: 'male', meaning: 'Stern yet gentle · composed and clear to call.' },
      { name: 'Hazel', style: 'nature', gender: 'female', meaning: 'Hazel shrub · warm-toned and grounded.' },
      { name: 'Scout', style: 'playful', gender: 'unisex', meaning: 'Trail explorer · curious and adventure-ready.' }
    ];

    function syncControls() {
      const gVal = (genderSelect && genderSelect.value) || 'all';
      const sVal = (styleSelect && styleSelect.value) || 'all';

      genderButtons.forEach(btn => {
        const active = btn.getAttribute('data-gender-btn') === gVal;
        btn.classList.toggle('bg-white', active);
        btn.classList.toggle('text-[#111827]', active);
        btn.classList.toggle('font-bold', active);
        btn.classList.toggle('shadow-2xs', active);
        btn.classList.toggle('text-[#6B7280]', !active);
        btn.classList.toggle('font-semibold', !active);
      });

      styleButtons.forEach(btn => {
        const active = btn.getAttribute('data-style-btn') === sVal;
        btn.classList.toggle('ring-2', active);
        btn.classList.toggle('ring-[#10B981]/30', active);
      });
    }

    genderButtons.forEach(btn => {
      btn.addEventListener('click', () => {
        if (genderSelect) genderSelect.value = btn.getAttribute('data-gender-btn');
        syncControls();
      });
    });

    styleButtons.forEach(btn => {
      btn.addEventListener('click', () => {
        if (styleSelect) styleSelect.value = btn.getAttribute('data-style-btn');
        syncControls();
      });
    });

    quickCatButtons.forEach(btn => {
      btn.addEventListener('click', () => {
        const parts = (btn.getAttribute('data-quick-cat') || 'all|all').split('|');
        if (styleSelect) styleSelect.value = parts[0] || 'all';
        if (genderSelect) genderSelect.value = parts[1] || 'all';
        syncControls();
        if (form) form.submit();
      });
    });

    document.addEventListener('click', event => {
      const favBtn = event.target.closest('[data-fav-btn]');
      if (favBtn) {
        favBtn.classList.toggle('text-[#EC4899]');
        favBtn.classList.toggle('text-[#CBD5E1]');
      }
    });

    if (generateMoreBtn) {
      let extraIdx = 0;
      generateMoreBtn.addEventListener('click', () => {
        const grid = document.getElementById('names-grid');
        const countLabel = document.getElementById('generated-count-label');
        if (!grid) return;

        for (let i = 0; i < 4; i++) {
          const entry = extraPool[extraIdx % extraPool.length];
          extraIdx += 1;

          const card = document.createElement('article');
          card.className = 'bg-white rounded-2xl border border-[#EEF0F4] p-4 sm:p-5 shadow-[0_6px_20px_-8px_rgba(15,23,42,0.05)] flex flex-col justify-between min-h-[124px]';
          card.innerHTML = `
            <div>
              <div class="flex items-center justify-between gap-2">
                <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-[#DCFCE7] text-[#15803D]">
                  ${entry.style.charAt(0).toUpperCase() + entry.style.slice(1)}
                </span>
                <button type="button" data-fav-btn aria-label="Save ${entry.name} to favorites" class="text-[#CBD5E1] hover:text-[#EC4899] transition-colors cursor-pointer">
                  <svg class="w-4 h-4 fill-current" viewBox="0 0 20 20">
                    <path fill-rule="evenodd" d="M3.172 5.172a4 4 0 015.656 0L10 6.343l1.172-1.171a4 4 0 115.656 5.656L10 17.657l-6.828-6.829a4 4 0 010-5.656z" clip-rule="evenodd" />
                  </svg>
                </button>
              </div>
              <h3 class="mt-2.5 text-base font-extrabold text-[#0B1120]">${entry.name}</h3>
            </div>
            <div class="mt-2">
              <p class="text-[11px] text-[#9CA3AF] font-medium">${entry.gender.charAt(0).toUpperCase() + entry.gender.slice(1)} &bull; ${coatSelect && coatSelect.value !== 'any' ? coatSelect.value : 'Any Coat'}</p>
              <p class="mt-1 text-[11px] leading-snug text-[#6B7280]">${entry.meaning}</p>
            </div>
          `;
          grid.appendChild(card);
        }

        if (countLabel) {
          const totalCards = grid.querySelectorAll('[data-name-card], article').length;
          countLabel.textContent = `${totalCards} results`;
        }
      });
    }

    syncControls();
  })();