  function openResultGate() {
    const gate = document.getElementById('result-access-panel');
    if (gate) {
      gate.classList.remove('hidden');
      gate.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }

  function toggleEmailForm() {
    const gate = document.getElementById('result-access-panel');
    const formWrap = document.getElementById('email-report-form-wrapper');
    if (gate) gate.classList.remove('hidden');
    if (formWrap) {
      formWrap.classList.remove('hidden');
      formWrap.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
  }

  function revealResultsOnPage() {
    const resultsSection = document.getElementById('full-results-section');
    if (resultsSection) {
      resultsSection.classList.remove('hidden');
      resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }