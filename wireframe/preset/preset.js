(function () {
  'use strict';

  var pageMeta = {
    'screen-login': { context: 'Akses aplikasi', url: 'sikap-hsu.go.id/login', role: 'Operator SKPD', unit: 'Dinas Pendidikan · data simulasi' },
    'screen-dashboard': { context: 'Ruang kerja SIKAP HSU', url: 'sikap-hsu.go.id/dashboard', role: 'Verifikator BKAD', unit: 'BKAD Kab. HSU · data simulasi' },
    'screen-master': { context: 'Master data', url: 'sikap-hsu.go.id/master', role: 'Admin BKAD', unit: 'BKAD Kab. HSU · data simulasi' },
    'screen-input': { context: 'Transaksi · usulan SHS', url: 'sikap-hsu.go.id/usulan/baru', role: 'Operator SKPD', unit: 'Dinas Pendidikan · data simulasi' },
    'screen-report': { context: 'Laporan & sistem', url: 'sikap-hsu.go.id/laporan', role: 'Kepala Bidang Anggaran', unit: 'BKAD Kab. HSU · data simulasi' }
  };

  var screens = ['screen-login', 'screen-dashboard', 'screen-master', 'screen-input', 'screen-report'];
  var reports = {
    rekap: {
      title: 'REKAPITULASI USULAN SHS',
      code: 'LAP-02',
      description: 'Rekap usulan lintas SKPD beserta status verifikasi.',
      columns: ['Tanggal', 'SKPD', 'Nama barang/jasa', 'Harga', 'Status'],
      rows: [
        ['18 Nov 2026', 'Dinas Pendidikan', 'Laptop kerja 14 inci', 'Rp 12.500.000', 'Diajukan'],
        ['18 Nov 2026', 'Dinas Kesehatan', 'Alat pengukur tekanan darah', 'Rp 2.850.000', 'Duplikat'],
        ['17 Nov 2026', 'Sekretariat Daerah', 'Kursi kerja ergonomis', 'Rp 1.950.000', 'Terverifikasi']
      ],
      statusIndex: 4
    },
    kapitalisasi: {
      title: 'KODE AKUN & NILAI KAPITALISASI',
      code: 'LAP-01',
      description: 'Referensi kode akun, batas nilai, dan rekening belanja.',
      columns: ['Kode akun', 'Uraian', 'Kelompok', 'Nilai minimum', 'Nilai maksimum'],
      rows: [
        ['1.3.2.01', 'Peralatan dan Mesin', 'Aset Tetap', 'Rp 0', 'Rp 10.000.000'],
        ['1.3.2.02', 'Mesin dan Peralatan', 'Aset Tetap', 'Rp 10.000.001', 'Rp 50.000.000'],
        ['1.3.3.01', 'Gedung dan Bangunan', 'Aset Tetap', 'Rp 50.000.001', 'Tanpa batas']
      ]
    }
  };

  var currentScreen = 'screen-login';
  var currentReport = 'rekap';
  var toastTimer = null;

  function $(selector, root) {
    return (root || document).querySelector(selector);
  }

  function $$(selector, root) {
    return Array.prototype.slice.call((root || document).querySelectorAll(selector));
  }

  function showToast(message) {
    var toast = $('#toast');
    toast.textContent = message + ': aksi prototipe.';
    toast.classList.add('show');
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(function () {
      toast.classList.remove('show');
    }, 2400);
  }

  function escapeHtml(value) {
    return String(value)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#039;');
  }

  function statusMarkup(value) {
    var normalized = String(value).toLowerCase();
    var className = 'status';
    if (normalized.indexOf('setuju') !== -1 || normalized.indexOf('terverifikasi') !== -1) {
      className += ' ok';
    } else if (normalized.indexOf('revisi') !== -1 || normalized.indexOf('diajukan') !== -1) {
      className += ' warn';
    } else if (normalized.indexOf('ditolak') !== -1 || normalized.indexOf('duplikat') !== -1) {
      className += ' bad';
    }
    return '<span class="' + className + '">' + escapeHtml(value) + '</span>';
  }

  function renderReport(reportKey) {
    var report = reports[reportKey] || reports.rekap;
    currentReport = reports[reportKey] ? reportKey : 'rekap';
    $('#preset-report-title').textContent = report.title;
    $('#preset-report-description').textContent = report.description;
    $('#preset-report-code').textContent = report.code;
    $('#preset-report-summary').textContent = 'Semua data';
    $('#preset-report-select').value = currentReport;

    var headers = report.columns.map(function (column) {
      return '<th scope="col">' + escapeHtml(column) + '</th>';
    }).join('');
    var body = report.rows.map(function (row) {
      return '<tr>' + row.map(function (cell, index) {
        if (typeof report.statusIndex === 'number' && index === report.statusIndex) {
          return '<td>' + statusMarkup(cell) + '</td>';
        }
        return '<td>' + escapeHtml(cell) + '</td>';
      }).join('') + '</tr>';
    }).join('');
    $('#preset-report-table').innerHTML = '<table><thead><tr>' + headers + '</tr></thead><tbody>' + body + '</tbody></table>';
  }

  function setActiveNav(screen) {
    $$('.nav-item[data-screen]').forEach(function (item) {
      var active = item.getAttribute('data-screen') === screen;
      item.classList.toggle('active', active);
      if (active) {
        item.setAttribute('aria-current', 'page');
      } else {
        item.removeAttribute('aria-current');
      }
    });
  }

  function updateBrowser(screen, reportKey) {
    var meta = pageMeta[screen] || pageMeta['screen-dashboard'];
    var url = meta.url;
    if (screen === 'screen-report') {
      url += '?report=' + encodeURIComponent(reportKey || currentReport);
    }
    $('#browser-url').textContent = url;
    $('#topbar-context').textContent = meta.context;
    $('#topbar-user').textContent = meta.role;
    $('#user-role').textContent = meta.role;
    $('#user-unit').textContent = meta.unit;
    document.title = 'SIKAP HSU: ' + meta.context;
  }

  function closeMobileNav() {
    var nav = $('#primary-nav');
    var toggle = $('#nav-toggle');
    if (nav) {
      nav.classList.remove('open');
    }
    if (toggle) {
      toggle.setAttribute('aria-expanded', 'false');
    }
  }

  function showScreen(screen, reportKey) {
    if (screens.indexOf(screen) === -1) {
      screen = 'screen-dashboard';
    }
    currentScreen = screen;
    var isLogin = screen === 'screen-login';
    $('#screen-login').classList.toggle('active', isLogin);
    $('#screen-app').classList.toggle('active', !isLogin);
    $$('.view').forEach(function (view) {
      view.classList.toggle('active', view.id === screen);
    });
    if (screen === 'screen-report') {
      renderReport(reportKey || currentReport);
    }
    setActiveNav(isLogin ? '' : screen);
    updateBrowser(screen, reportKey || currentReport);
    closeMobileNav();
  }

  document.addEventListener('click', function (event) {
    var navToggle = event.target.closest('#nav-toggle');
    if (navToggle) {
      var nav = $('#primary-nav');
      var isOpen = !nav.classList.contains('open');
      nav.classList.toggle('open', isOpen);
      navToggle.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
      return;
    }

    var navigation = event.target.closest('[data-screen]');
    if (navigation) {
      event.preventDefault();
      showScreen(navigation.getAttribute('data-screen'));
      return;
    }

    var action = event.target.closest('[data-action]');
    if (action) {
      event.preventDefault();
      showToast(action.getAttribute('data-action'));
    }
  });

  document.addEventListener('keydown', function (event) {
    if (event.key !== 'Escape') {
      return;
    }
    var nav = $('#primary-nav');
    if (nav && nav.classList.contains('open')) {
      closeMobileNav();
      var toggle = $('#nav-toggle');
      if (toggle) {
        toggle.focus();
      }
    }
  });

  $('#login-form').addEventListener('submit', function (event) {
    event.preventDefault();
    var selectedRole = $('#login-role') ? $('#login-role').value : '';
    if (selectedRole) {
      pageMeta['screen-dashboard'].role = selectedRole;
    }
    showScreen('screen-dashboard');
    showToast('Login simulasi berhasil');
  });

  $('#preset-input-form').addEventListener('submit', function (event) {
    event.preventDefault();
    showToast('Usulan dikirim sebagai data simulasi');
  });

  $('#preset-input-form').addEventListener('reset', function () {
    window.setTimeout(function () {
      showToast('Form dikembalikan ke data awal');
    }, 0);
  });

  $('#preset-report-select').addEventListener('change', function (event) {
    renderReport(event.target.value);
    updateBrowser('screen-report', event.target.value);
  });

  var params = new URLSearchParams(window.location.search);
  showScreen(params.get('screen') || 'screen-login', params.get('report') || 'rekap');
})();
