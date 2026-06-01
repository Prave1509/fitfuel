/* ═══════════════════════════════════════════════
   FitFuel — Main JavaScript
═══════════════════════════════════════════════ */

document.addEventListener('DOMContentLoaded', function () {

  // ── Auto-dismiss alerts ────────────────────────
  document.querySelectorAll('.alert').forEach(function (alert) {
    setTimeout(function () {
      const bsAlert = new bootstrap.Alert(alert);
      bsAlert.close();
    }, 4000);
  });

  // ── Cooking option selector ────────────────────
  document.querySelectorAll('.cooking-btn').forEach(function (btn) {
    btn.addEventListener('click', function () {
      document.querySelectorAll('.cooking-btn').forEach(b => b.classList.remove('selected'));
      this.classList.add('selected');
      const val = this.dataset.value;
      const input = document.getElementById('cooking_option_input');
      if (input) input.value = val;
    });
  });

  // ── Live price/protein calculator ─────────────
  const grams_input = document.getElementById('quantity_grams');
  const price_display = document.getElementById('live_price');
  const protein_display = document.getElementById('live_protein');

  if (grams_input && price_display) {
    const price_per_100 = parseFloat(grams_input.dataset.price100 || 0);
    const protein_per_100 = parseFloat(grams_input.dataset.protein100 || 0);

    function updateCalc() {
      const g = parseInt(grams_input.value) || 100;
      const price = ((price_per_100 / 100) * g).toFixed(2);
      const protein = ((protein_per_100 / 100) * g).toFixed(1);
      if (price_display) price_display.textContent = '₹' + price;
      if (protein_display) protein_display.textContent = protein + 'g protein';
    }

    grams_input.addEventListener('input', updateCalc);
    updateCalc();
  }

  // ── Quantity +/- buttons ───────────────────────
  document.querySelectorAll('.qty-btn').forEach(function (btn) {
    btn.addEventListener('click', function () {
      const target = document.getElementById(this.dataset.target);
      if (!target) return;
      const step = parseInt(this.dataset.step) || 50;
      const min = parseInt(target.min) || 50;
      const max = parseInt(target.max) || 500;
      let val = parseInt(target.value) || 100;
      if (this.dataset.action === 'plus') val = Math.min(max, val + step);
      if (this.dataset.action === 'minus') val = Math.max(min, val - step);
      target.value = val;
      target.dispatchEvent(new Event('input'));
    });
  });

  // ── Image preview on upload ────────────────────
  const imageInput = document.getElementById('id_image');
  if (imageInput) {
    imageInput.addEventListener('change', function () {
      const preview = document.getElementById('image_preview');
      if (preview && this.files[0]) {
        preview.src = URL.createObjectURL(this.files[0]);
        preview.style.display = 'block';
      }
    });
  }

  // ── Dynamic cooking option rows ────────────────
  const addOptionBtn = document.getElementById('add_cooking_option');
  const optionsContainer = document.getElementById('cooking_options_container');

  if (addOptionBtn && optionsContainer) {
    addOptionBtn.addEventListener('click', function () {
      const row = document.createElement('div');
      row.className = 'd-flex gap-2 mb-2 cooking-option-row';
      row.innerHTML = `
        <input type="text" name="cooking_options[]" class="form-control" placeholder="e.g. Boiled, Grilled...">
        <button type="button" class="btn btn-outline-danger btn-sm remove-option">
          <i class="fas fa-times"></i>
        </button>`;
      optionsContainer.appendChild(row);

      row.querySelector('.remove-option').addEventListener('click', function () {
        row.remove();
      });
    });

    // remove existing option rows
    document.querySelectorAll('.remove-option').forEach(btn => {
      btn.addEventListener('click', function () {
        this.closest('.cooking-option-row').remove();
      });
    });
  }

  // ── Earnings chart (if on earnings page) ──────
  const chartCanvas = document.getElementById('earningsChart');
  if (chartCanvas) {
    const labels = JSON.parse(chartCanvas.dataset.labels || '[]');
    const amounts = JSON.parse(chartCanvas.dataset.amounts || '[]');

    new Chart(chartCanvas, {
      type: 'bar',
      data: {
        labels: labels,
        datasets: [{
          label: 'Earnings (₹)',
          data: amounts,
          backgroundColor: 'rgba(46, 204, 113, 0.5)',
          borderColor: 'rgba(46, 204, 113, 1)',
          borderWidth: 2,
          borderRadius: 8,
        }]
      },
      options: {
        responsive: true,
        plugins: {
          legend: { display: false },
          tooltip: { callbacks: { label: ctx => '₹' + ctx.raw } }
        },
        scales: {
          x: { ticks: { color: '#8B949E' }, grid: { color: 'rgba(255,255,255,0.05)' } },
          y: {
            ticks: { color: '#8B949E', callback: v => '₹' + v },
            grid: { color: 'rgba(255,255,255,0.05)' },
            beginAtZero: true,
          }
        }
      }
    });
  }

});
