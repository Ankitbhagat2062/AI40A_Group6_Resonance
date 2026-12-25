    // Active TOC highlight while scrolling
    const tocLinks = document.querySelectorAll('[data-toc-link]');
    const sections = Array.from(tocLinks)
      .map(link => document.querySelector(link.getAttribute('href')))
      .filter(Boolean);

    function setActiveToc(id) {
      tocLinks.forEach(link => {
        const isMatch = link.getAttribute('href') === `#${id}`;
        link.classList.toggle('border-[#EA580C]', isMatch);
        link.classList.toggle('text-[#EA580C]', isMatch);
        link.classList.toggle('font-medium', isMatch);
        link.classList.toggle('border-transparent', !isMatch);
        link.classList.toggle('text-[#6B7280]', !isMatch);
      });
    }

    if ('IntersectionObserver' in window && sections.length) {
      const observer = new IntersectionObserver(
        entries => {
          const visible = entries
            .filter(entry => entry.isIntersecting)
            .sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
          if (visible.length) {
            setActiveToc(visible[0].target.id);
          }
        },
        { rootMargin: '-18% 0px -65% 0px', threshold: 0 }
      );
      sections.forEach(sec => observer.observe(sec));
    }

    // Direct PDF download handler
    async function downloadPrivacyPDF() {
      const btn = document.getElementById('download-pdf-btn');
      const originalText = btn.textContent.trim();
      const target = document.getElementById('privacy-pdf-content');

      if (typeof html2pdf === 'function') {
        try {
          btn.textContent = 'Generating PDF...';
          btn.disabled = true;

          const opt = {
            margin: [0.5, 0.5, 0.5, 0.5],
            filename: 'Resonance-Privacy-Policy.pdf',
            image: { type: 'jpeg', quality: 0.96 },
            html2canvas: { scale: 2, useCORS: true, logging: false },
            jsPDF: { unit: 'in', format: 'letter', orientation: 'portrait' },
            pagebreak: { mode: ['avoid-all', 'css', 'legacy'] }
          };

          await html2pdf().set(opt).from(target).save();
          return;
        } catch (err) {
          console.warn('html2pdf fallback to print dialog:', err);
        } finally {
          btn.textContent = originalText;
          btn.disabled = false;
        }
      }

      window.print();
    }

     const menuBtn = document.getElementById('menu-btn');
  const mobileMenu = document.getElementById('mobile-menu');
  const iconOpen = document.getElementById('icon-open');
  const iconClose = document.getElementById('icon-close');

  menuBtn.addEventListener('click', () => {
    const isOpen = mobileMenu.classList.contains('grid-rows-[1fr]');
    mobileMenu.classList.toggle('grid-rows-[1fr]', !isOpen);
    mobileMenu.classList.toggle('grid-rows-[0fr]', isOpen);
    iconOpen.classList.toggle('hidden', !isOpen);
    iconClose.classList.toggle('hidden', isOpen);
    menuBtn.setAttribute('aria-expanded', String(!isOpen));
  });
