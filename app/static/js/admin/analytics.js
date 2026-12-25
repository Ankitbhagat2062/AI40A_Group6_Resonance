 (function () {
     const analyticsData = JSON.parse(document.getElementById('analytics-data').textContent);
     const calcData = analyticsData.calc_analytics;
    new Chart(document.getElementById('calcChart'), {
      type: 'bar',
      data: {
        labels: calcData.map(d => d.name),
        datasets: [
          { label: 'Total Runs', data: calcData.map(d => d.runs), backgroundColor: '#10B981' },
          { label: 'Unique Users', data: calcData.map(d => d.unique_users), backgroundColor: '#0B1120' }
        ]
      },
      options: { responsive: true, maintainAspectRatio: false }
    });

    const blogCatData = analyticsData.blog_category_stats;
    new Chart(document.getElementById('blogCatChart'), {
      type: 'doughnut',
      data: {
        labels: blogCatData.map(d => d.category + ' (' + d.pct + '%)'),
        datasets: [{
          data: blogCatData.map(d => d.reads),
          backgroundColor: ['#10B981', '#059669', '#34D399', '#0B1120', '#6B7280']
        }]
      },
      options: { responsive: true, maintainAspectRatio: false }
    });

    const breedData = analyticsData.breed_avg_stats;
    new Chart(document.getElementById('quizScoreChart'), {
      type: 'bar',
      data: {
        labels: breedData.map(d => d.breed),
        datasets: [
          { label: 'Avg Match Score (%)', data: breedData.map(d => d.avg_score), backgroundColor: '#10B981' },
          { label: 'Attempts', data: breedData.map(d => d.attempts), backgroundColor: '#6B7280' }
        ]
      },
      options: { responsive: true, maintainAspectRatio: false }
    });
  })();