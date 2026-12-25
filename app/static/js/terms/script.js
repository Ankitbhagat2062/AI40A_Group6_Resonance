//  Smooth Scroll & Scroll-Spy Highlight Script
  document.documentElement.style.scrollBehavior = 'smooth';

  const termsTocLinks = document.querySelectorAll('[data-terms-toc]');
  const termsSections = Array.from(termsTocLinks)
    .map(link => document.querySelector(link.getAttribute('href')))
    .filter(Boolean);

  function updateActiveTermsToc(id) {
    termsTocLinks.forEach(link => {
      const active = link.getAttribute('href') === `#${id}`;
      link.classList.toggle('border-[#10B981]', active);
      link.classList.toggle('text-[#10B981]', active);
      link.classList.toggle('font-semibold', active);
      link.classList.toggle('border-transparent', !active);
      link.classList.toggle('text-[#6B7280]', !active);
    });
  }

  if ('IntersectionObserver' in window && termsSections.length) {
    const termsObserver = new IntersectionObserver(
      entries => {
        const visible = entries
          .filter(entry => entry.isIntersecting)
          .sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
        if (visible.length) {
          updateActiveTermsToc(visible[0].target.id);
        }
      },
      { rootMargin: '-18% 0px -65% 0px', threshold: 0 }
    );
    termsSections.forEach(section => termsObserver.observe(section));
  }