
  (function () {
    const tocLinks = Array.from(document.querySelectorAll('[data-article-toc]'));
    const sections = tocLinks
      .map(link => document.querySelector(link.getAttribute('href')))
      .filter(Boolean);

    function setActiveLink(id) {
      tocLinks.forEach(link => {
        const active = link.getAttribute('href') === `#${id}`;
        link.classList.toggle('border-[#0B1120]', active);
        link.classList.toggle('text-[#0B1120]', active);
        link.classList.toggle('font-bold', active);
        link.classList.toggle('border-transparent', !active);
        link.classList.toggle('text-[#6B7280]', !active);
      });
    }

    if ('IntersectionObserver' in window && sections.length) {
      const observer = new IntersectionObserver(
        entries => {
          const visible = entries
            .filter(entry => entry.isIntersecting)
            .sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
          if (visible.length) {
            setActiveLink(visible[0].target.id);
          }
        },
        { rootMargin: '-18% 0px -65% 0px', threshold: 0 }
      );
      sections.forEach(sec => observer.observe(sec));
    }
  })();