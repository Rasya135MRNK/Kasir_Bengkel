const API_BASE = '/api';

const STATUS_META = {
  menunggu_konfirmasi: { label: 'Menunggu Konfirmasi', badge: 'bg-amber-100 text-amber-800 ring-amber-200', dot: 'bg-amber-500', step: 1 },
  pemeriksaan:         { label: 'Pemeriksaan',         badge: 'bg-sky-100 text-sky-800 ring-sky-200',       dot: 'bg-sky-500',   step: 2 },
  menunggu_persetujuan:{ label: 'Menunggu Persetujuan',badge: 'bg-orange-100 text-orange-800 ring-orange-200', dot: 'bg-orange-500', step: 3 },
  dalam_perbaikan:     { label: 'Dalam Perbaikan',     badge: 'bg-indigo-100 text-indigo-800 ring-indigo-200', dot: 'bg-indigo-500', step: 4 },
  selesai:             { label: 'Selesai',             badge: 'bg-emerald-100 text-emerald-800 ring-emerald-200', dot: 'bg-emerald-500', step: 5 },
  diambil:             { label: 'Diambil',             badge: 'bg-green-100 text-green-800 ring-green-200',  dot: 'bg-green-600', step: 6 },
  dibatalkan:          { label: 'Dibatalkan',          badge: 'bg-rose-100 text-rose-800 ring-rose-200',    dot: 'bg-rose-500',  step: 0 },
};

const STATUS_FLOW = ['menunggu_konfirmasi','pemeriksaan','menunggu_persetujuan','dalam_perbaikan','selesai','diambil'];

function statusLabel(s) { return (STATUS_META[s] && STATUS_META[s].label) || (s || '-').replace(/_/g, ' '); }
function statusBadge(s) { return (STATUS_META[s] && STATUS_META[s].badge) || 'bg-slate-100 text-slate-700 ring-slate-200'; }
function statusDot(s) { return (STATUS_META[s] && STATUS_META[s].dot) || 'bg-slate-400'; }

function escapeHTML(value) {
  return String(value ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function formatDate(iso) {
  if (!iso) return '-';
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return escapeHTML(iso);
  return d.toLocaleString('id-ID', { dateStyle: 'medium', timeStyle: 'short' });
}

async function apiFetch(path, options = {}) {
  const res = await fetch(API_BASE + path, {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
  });
  let data = null;
  const ct = res.headers.get('content-type') || '';
  if (ct.includes('application/json')) {
    data = await res.json().catch(() => null);
  } else {
    const text = await res.text().catch(() => '');
    data = text ? { detail: text } : null;
  }
  if (!res.ok) {
    const detail = (data && (data.detail || data.message)) || `Permintaan gagal (${res.status})`;
    const err = new Error(detail);
    err.status = res.status;
    err.data = data;
    throw err;
  }
  return data;
}

function renderLoading(target, message = 'Memuat data...') {
  const el = typeof target === 'string' ? document.getElementById(target) : target;
  if (!el) return;
  el.innerHTML = `
    <div class="flex items-center gap-3 text-slate-500 py-6 justify-center">
      <svg class="animate-spin h-5 w-5 text-blue-600" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" aria-hidden="true">
        <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
        <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v4a4 4 0 00-4 4H4z"></path>
      </svg>
      <span>${escapeHTML(message)}</span>
    </div>`;
}

function renderError(target, message, retryFnName) {
  const el = typeof target === 'string' ? document.getElementById(target) : target;
  if (!el) return;
  const retry = retryFnName
    ? `<button onclick="${escapeHTML(retryFnName)}()" class="mt-3 inline-flex items-center px-3 py-1.5 rounded-lg bg-rose-600 text-white text-sm hover:bg-rose-700">Coba lagi</button>`
    : '';
  el.innerHTML = `
    <div class="rounded-xl border border-rose-200 bg-rose-50 p-4 text-rose-800">
      <p class="font-medium">Terjadi kesalahan</p>
      <p class="text-sm mt-1">${escapeHTML(message || 'Tidak dapat memuat data.')}</p>
      ${retry}
    </div>`;
}

function renderEmpty(target, message = 'Belum ada data.') {
  const el = typeof target === 'string' ? document.getElementById(target) : target;
  if (!el) return;
  el.innerHTML = `
    <div class="rounded-xl border border-dashed border-slate-300 bg-slate-50 p-8 text-center text-slate-500">
      <p>${escapeHTML(message)}</p>
    </div>`;
}

function badgeHTML(status) {
  return `<span class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold ring-1 ring-inset ${statusBadge(status)}">
    <span class="h-1.5 w-1.5 rounded-full ${statusDot(status)}"></span>${escapeHTML(statusLabel(status))}
  </span>`;
}

function bindMobileNav() {
  const btn = document.getElementById('mobile-menu-btn');
  const menu = document.getElementById('mobile-menu');
  if (!btn || !menu) return;
  btn.addEventListener('click', () => {
    const open = menu.classList.toggle('hidden') === false;
    btn.setAttribute('aria-expanded', String(open));
    const iconOpen = btn.querySelector('[data-icon="open"]');
    const iconClose = btn.querySelector('[data-icon="close"]');
    if (iconOpen && iconClose) { iconOpen.classList.toggle('hidden', open); iconClose.classList.toggle('hidden', !open); }
  });
}

function setActiveNav() {
  const path = (location.pathname.split('/').pop() || 'index.html').toLowerCase();
  document.querySelectorAll('[data-nav]').forEach(a => {
    const href = (a.getAttribute('href') || '').toLowerCase();
    if (href === path || (path === '' && href === 'index.html')) {
      a.classList.add('text-blue-700', 'bg-blue-50');
      a.classList.remove('text-slate-700');
      a.setAttribute('aria-current', 'page');
    }
  });
}

document.addEventListener('DOMContentLoaded', () => {
  bindMobileNav();
  setActiveNav();
});

