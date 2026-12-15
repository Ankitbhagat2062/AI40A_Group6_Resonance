  (function () {
    const filterButtons = Array.from(document.querySelectorAll('.blog-filter-btn'));
    const searchInput = document.getElementById('blog-search-input');
    const cards = Array.from(document.querySelectorAll('[data-article-card]'));
    const noMsg = document.getElementById('no-articles-msg');
    const loadMoreBtn = document.getElementById('load-more-articles-btn');

    let activeCategory = 'all';
    let showAllCards = cards.length <= 4;

    function applyFilters() {
      const term = (searchInput && searchInput.value ? searchInput.value : '').trim().toLowerCase();
      let matchingCards = [];

      cards.forEach(card => {
        const cat = card.getAttribute('data-article-category') || '';
        const haystack = card.getAttribute('data-article-title') || '';
        const categoryOk = activeCategory === 'all' || cat === activeCategory;
        const searchOk = !term || haystack.includes(term);

        if (categoryOk && searchOk) {
          matchingCards.push(card);
        } else {
          card.classList.add('hidden');
        }
      });

      matchingCards.forEach((card, idx) => {
        const withinLimit = showAllCards || term.length > 0 || activeCategory !== 'all' || idx < 4;
        card.classList.toggle('hidden', !withinLimit);
      });

      if (noMsg) {
        noMsg.classList.toggle('hidden', matchingCards.length > 0);
      }

      if (loadMoreBtn) {
        const hasHiddenMatches = matchingCards.length > 4 && !showAllCards && !term && activeCategory === 'all';
        loadMoreBtn.classList.toggle('hidden', !hasHiddenMatches);
      }
    }

    filterButtons.forEach(btn => {
      btn.addEventListener('click', () => {
        activeCategory = btn.getAttribute('data-blog-filter') || 'all';
        filterButtons.forEach(b => {
          const selected = b === btn;
          b.classList.toggle('bg-[#0B1120]', selected);
          b.classList.toggle('text-white', selected);
          b.classList.toggle('font-bold', selected);
          b.classList.toggle('bg-white', !selected);
          b.classList.toggle('text-[#4B5563]', !selected);
          b.classList.toggle('border', !selected);
          b.classList.toggle('border-[#E5E7EB]', !selected);
          b.classList.toggle('font-semibold', !selected);
        });
        applyFilters();
      });
    });

    if (searchInput) {
      searchInput.addEventListener('input', applyFilters);
    }

    if (loadMoreBtn) {
      loadMoreBtn.addEventListener('click', () => {
        showAllCards = true;
        applyFilters();
      });
    }

    applyFilters();
  })();