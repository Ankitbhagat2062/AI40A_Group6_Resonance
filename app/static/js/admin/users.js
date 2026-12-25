 (function () {
    const searchInput = document.getElementById('user-search-input');
    const rows = Array.from(document.querySelectorAll('[data-user-row]'));

    if (!searchInput || !rows.length) return;

    searchInput.addEventListener('input', function () {
      const term = this.value.trim().toLowerCase();
      rows.forEach(function (row) {
        const text = row.textContent.toLowerCase();
        row.classList.toggle('hidden', term.length > 0 && !text.includes(term));
      });
    });
  })();