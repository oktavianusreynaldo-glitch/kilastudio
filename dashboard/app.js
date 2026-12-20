/* Kila Auto Studio — Cloudflare Pages Dashboard Logic */

const STORAGE_GAS_URL = 'kila_studio_gas_url';
const STORAGE_SECRET = 'kila_studio_secret';

const state = {
  mode: 'demo', // 'demo' | 'live'
  drops: [],
  settings: {},
  trendSummary: '',
  filterDate: 'ALL',
  filterRisk: 'ALL',
  filterStatus: 'ALL',
  activeDrop: null,
  activeKitTab: 'seo',
  pendingStatus: 'NEW',
};

/* ---------- Demo SVG Artworks (for instant preview before GAS is connected) ---------- */
function makeDemoSvg(bg, accent, title, sub, tag) {
  const svg = `
  <svg xmlns="http://www.w3.org/2000/svg" width="800" height="800" viewBox="0 0 800 800">
    <defs>
      <radialGradient id="g" cx="50%" cy="40%" r="65%">
        <stop offset="0%" stop-color="${accent}" stop-opacity="0.22"/>
        <stop offset="100%" stop-color="${bg}" stop-opacity="1"/>
      </radialGradient>
    </defs>
    <rect width="800" height="800" fill="url(#g)"/>
    <path d="M295 110 L355 135 L400 142 L445 135 L505 110 L605 152 L725 270 L665 380 L590 338 L595 705 L205 705 L210 338 L135 380 L75 270 L195 152 Z"
          fill="${bg === '#18181b' ? '#101014' : '#f4f4f2'}" stroke="${accent}" stroke-width="3" stroke-opacity="0.35"/>
    <circle cx="400" cy="375" r="115" fill="none" stroke="${accent}" stroke-width="10"/>
    <polygon points="400,275 475,375 400,475 325,375" fill="${accent}" fill-opacity="0.88"/>
    <rect x="265" y="510" width="270" height="44" rx="10" fill="${accent}"/>
    <text x="400" y="539" font-family="Arial,sans-serif" font-weight="800" font-size="22" fill="#09090b" text-anchor="middle">${title}</text>
    <text x="400" y="64" font-family="Arial,sans-serif" font-weight="700" font-size="18" fill="#a1a1aa" text-anchor="middle">KILA LIFEWEAR • ${tag}</text>
    <text x="400" y="758" font-family="Arial,sans-serif" font-weight="600" font-size="18" fill="#d4d4d8" text-anchor="middle">${sub}</text>
  </svg>`;
  return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
}

const DEMO_DATA = {
  trend_summary:
    'Radar Tren Demo Hari Ini: hype nostalgia game monster pixel 90-an melonjak di pencarian ID/JP, antusiasme konser rock Jakarta memicu tren vintage tour tee, dan kultur kopi malam Jakarta ramai di TikTok.',
  drops: [
    {
      date: '2026-12-20',
      created_wib: '2026-12-20 07:00 WIB',
      drop_id: '20261220-D1-volt-pixel',
      slot: 1,
      category: 'Pop Culture / Gaming / Anime / Film',
      trend_topic: 'Pokemon / Retro Pixel Monster Revival',
      trend_source: 'Google Trends ID & JP',
      why_it_sells: 'Gelombang nostalgia monster retro & kolektor kartu selalu cepat laku di segmen Gen Z & Milenial.',
      design_title: 'VOLT PIXEL LEGEND 96',
      design_style: '90s Vintage Bootleg Arcade Graphic',
      shirt_color: 'black',
      ip_risk_level: 'HATI-HATI IP',
      ip_risk_note: 'Gaya fan-art tribute retro. Untuk Shopee/TikTok Shop, gunakan Judul SEO Aman tanpa menyebut merek resmi secara langsung.',
      image_engine: 'cloudflare-flux (demo)',
      status: 'NEW',
      notes: '',
      copy: {
        seo_title_main: 'Kaos Oversize Volt Pixel Monster Retro 90s Vintage Bootleg Cotton Combed 24s DTF Unisex',
        seo_title_safe: 'Kaos Oversize Retro Arcade Electric Monster 90s Graphic Streetwear Combed 24s DTF',
        marketplace_description:
          '🔥 LIMITED TREND DROP — VOLT PIXEL LEGEND 96\nTerinspirasi nostalgia arcade monster 90-an dengan sentuhan vintage halftone screenprint.\n\nSPESIFIKASI:\n• Bahan: 100% Cotton Combed 24s Heavyweight (tebal & adem)\n• Sablon: High-Density DTF warna tajam, lentur & tahan cuci\n• Cutting: Oversize Unisex (M / L / XL / XXL)',
        captions: {
          instagram: 'Nostalgia arcade 90-an naik lagi minggu ini ⚡ Meet VOLT PIXEL LEGEND 96 — Combed 24s tebal + sablon DTF super crisp. Drop terbatas, klik link bio!',
          tiktok: 'POV: anak 90an & kolektor kartu langsung ngeh sama vibes kaos ini 🔥 Bahan Combed 24s adem gak nerawang. Cek keranjang kuning!',
          threads: 'Tim nostalgia game 90an mana suaranya? Drop kecil dulu untuk VOLT PIXEL 96 — komen MAU buat link Shopee 👇',
        },
        hashtags: '#KilaLifewear #KaosOversize #VintageBootlegTee #RetroGaming #Combed24s #DTFPrint',
        video_script_15s: [
          { time: '0-3s', scene: 'Hook', visual: 'Zoom cepat ke grafis petir retro + teks hook kuning', voiceover: 'Lagi nostalgia monster retro 90-an? Wajib lihat kaos ini!' },
          { time: '3-7s', scene: 'Reveal', visual: 'Full studio flat-lay kaos hitam oversize', voiceover: 'VOLT PIXEL 96, grafis vintage bootleg yang super clean dipakai harian.' },
          { time: '7-11s', scene: 'Detail', visual: 'Close-up tekstur sablon DTF & serat katun 24s', voiceover: 'Bahan Cotton Combed 24s tebal adem, sablon DTF tajam anti pecah.' },
          { time: '11-15s', scene: 'CTA', visual: 'Katalog card + badge limited stock', voiceover: 'Batch pertama terbatas banget, checkout sekarang di keranjang kuning!' },
        ],
        veo_grok_video_prompt:
          'Vertical 9:16 streetwear fashion commercial, slow-motion tracking shot of an Indonesian young adult walking under neon Jakarta evening lights wearing this exact black oversized t-shirt with the centered retro electric pixel graphic unchanged on the chest, 35mm cinematic film grain, crisp fabric movement.',
      },
      assets: {
        catalog_thumb: makeDemoSvg('#18181b', '#facc15', 'VOLT PIXEL 96', 'COMBED 24S • DTF PRINT • DROP #1', 'CATALOG HERO'),
        studio_thumb: makeDemoSvg('#18181b', '#38bdf8', 'VOLT PIXEL 96', 'STUDIO FLAT-LAY MOCKUP', 'STUDIO MOCKUP'),
        artwork_thumb: makeDemoSvg('#09090b', '#facc15', 'VOLT 96 DTF', 'ISOLATED TRANSPARENT PNG', 'DTF ARTWORK'),
        detail_thumb: makeDemoSvg('#18181b', '#f59e0b', 'ZOOM DETAIL', 'HIGH-DENSITY DTF TEXTURE', 'CLOSE-UP'),
        folder_url: '',
        artwork_url: '',
        video_url: '',
      },
    },
    {
      date: '2026-12-20',
      created_wib: '2026-12-20 07:00 WIB',
      drop_id: '20261220-D2-soundwave-jkt',
      slot: 2,
      category: 'Musik / Konser / Band / Event Hiburan',
      trend_topic: 'Jakarta Stadium Rock Concert Fever',
      trend_source: 'Google News Konser ID',
      why_it_sells: 'Euforia penonton konser Jakarta selalu mendorong pencarian outfit vintage band/tour tee.',
      design_title: 'SOUNDWAVE JAKARTA TOUR',
      design_style: 'Distressed 90s Grunge Concert Tour Tee',
      shirt_color: 'black',
      ip_risk_level: 'AMAN',
      ip_risk_note: 'Konsep grunge tour tee tribute original tanpa logo band resmi — aman penuh untuk Shopee Ads & TikTok Shop.',
      image_engine: 'cloudflare-flux (demo)',
      status: 'APPROVED',
      notes: 'Siap naik cetak batch 15 pcs hitam Combed 24s.',
      copy: {
        seo_title_main: 'Kaos Band Konser Jakarta Soundwave Tour Vintage 90s Grunge Oversize Combed 24s DTF',
        seo_title_safe: 'Kaos Graphic Vintage Rock Tour 90s Grunge Streetwear Oversize Cotton Combed 24s',
        marketplace_description:
          '🎸 OUTFIT KONSER WAJIB PUNYA — SOUNDWAVE JAKARTA TOUR\nGaya vintage grunge 90-an yang pas buat nonton konser, gigs, maupun nongkrong harian.\n\nSPESIFIKASI:\n• 100% Cotton Combed 24s adem buat crowd konser\n• Sablon DTF efek distressed vintage anti luntur\n• Potongan Oversize Unisex',
        captions: {
          instagram: 'Lagi cari outfit buat gigs / konser bulan ini? 🎸 SOUNDWAVE JAKARTA TOUR hadir dengan vibe vintage grunge 90s di atas Combed 24s adem. Ready limited!',
          tiktok: 'Outfit check buat nonton konser di Jakarta biar tetep adem tapi standout 🤘 Cek keranjang kuning!',
          threads: 'Kaos konser paling enak emang cutting oversize + bahan adem biar gak gerah di festival. Ini drop baru kita 👇',
        },
        hashtags: '#KilaLifewear #OutfitKonser #VintageBandTee #KaosGrunge #StreetwearIndonesia',
        video_script_15s: [
          { time: '0-3s', scene: 'Hook', visual: 'Cut cepat grafis gitar chrome + teks OUTFIT KONSER', voiceover: 'Bingung pakai baju apa buat konser minggu ini?' },
          { time: '3-7s', scene: 'Reveal', visual: 'Mockup kaos hitam vintage tour tee', voiceover: 'Pakai SOUNDWAVE TOUR TEE ini, vibe grunge 90-annya dapet banget.' },
          { time: '7-11s', scene: 'Detail', visual: 'Zoom tekstur sablon distressed', voiceover: 'Bahan Combed 24s menyerap keringat, sablon DTF awet dipakai lompat-lompat.' },
          { time: '11-15s', scene: 'CTA', visual: 'Katalog + CTA checkout', voiceover: 'Langsung amankan size kamu sebelum kehabisan!' },
        ],
        veo_grok_video_prompt:
          'Vertical 9:16 editorial concert streetwear clip, Indonesian rock fan standing outside a glowing Jakarta stadium at dusk wearing this exact distressed black vintage graphic tour t-shirt unchanged, subtle handheld camera movement, moody purple and amber stage lights.',
      },
      assets: {
        catalog_thumb: makeDemoSvg('#18181b', '#c084fc', 'SOUNDWAVE JKT', 'VINTAGE TOUR TEE • DROP #2', 'CATALOG HERO'),
        studio_thumb: makeDemoSvg('#18181b', '#a855f7', 'SOUNDWAVE JKT', 'STUDIO FLAT-LAY MOCKUP', 'STUDIO MOCKUP'),
        artwork_thumb: makeDemoSvg('#09090b', '#c084fc', 'LIVE JKT DTF', 'ISOLATED TRANSPARENT PNG', 'DTF ARTWORK'),
        detail_thumb: makeDemoSvg('#18181b', '#e879f9', 'ZOOM DETAIL', 'DISTRESSED DTF TEXTURE', 'CLOSE-UP'),
        folder_url: '',
        artwork_url: '',
        video_url: '',
      },
    },
    {
      date: '2026-12-20',
      created_wib: '2026-12-20 07:00 WIB',
      drop_id: '20261220-D3-midnight-brew',
      slot: 3,
      category: 'Streetwear / Lifestyle / Olahraga / Meme Viral',
      trend_topic: 'Midnight Coffee & Urban Warkop Aesthetic',
      trend_source: 'Google Trends Lifestyle ID',
      why_it_sells: 'Kultur ngopi malam sangat relatable untuk pasar Jakarta & Jabodetabek, evergreen & aman HAKI 100%.',
      design_title: 'MIDNIGHT BREW CLUB',
      design_style: 'Japanese Minimalist Streetwear Graphic',
      shirt_color: 'white',
      ip_risk_level: 'AMAN',
      ip_risk_note: '100% original artwork lifestyle streetwear — aman penuh untuk semua marketplace & iklan berbayar.',
      image_engine: 'cloudflare-flux (demo)',
      status: 'NEW',
      notes: '',
      copy: {
        seo_title_main: 'Kaos Putih Oversize Midnight Brew Coffee Club Japanese Streetwear Combed 24s DTF',
        seo_title_safe: 'Kaos Putih Oversize Midnight Brew Coffee Club Japanese Streetwear Combed 24s DTF',
        marketplace_description:
          '☕ UNTUK TIM NGOPI MALAM — MIDNIGHT BREW CLUB\nDesain ilustrasi Japanese streetwear yang clean, effortless, cocok untuk kafe hopping & hangout.\n\nSPESIFIKASI:\n• Cotton Combed 24s putih tebal tidak menerawang\n• Sablon DTF presisi tinggi\n• Oversize Unisex M–XXL',
        captions: {
          instagram: 'Buat yang jam 10 malam masih nyari es kopi susu ☕ MIDNIGHT BREW CLUB — clean Japanese streetwear graphic di atas Combed 24s putih tebal anti nerawang.',
          tiktok: 'Kaos putih gak nerawang + desain anak kopi aesthetic ☕ Cocok banget buat ngafe sore sampai malam!',
          threads: 'Tim kopi susu gula aren atau Americano? Kaos ini resmi jadi seragam nongkrong malam kita ☕👇',
        },
        hashtags: '#KilaLifewear #KaosPutihOversize #CoffeeClub #JapaneseStreetwear #OOTDNgopi',
        video_script_15s: [
          { time: '0-3s', scene: 'Hook', visual: 'Zoom cangkir kopi ilustrasi + teks TIM NGOPI MALAM', voiceover: 'Seragam resmi anak ngopi malam akhirnya rilis!' },
          { time: '3-7s', scene: 'Reveal', visual: 'Mockup kaos putih bersih studio', voiceover: 'MIDNIGHT BREW CLUB, gaya Japanese streetwear yang super clean.' },
          { time: '7-11s', scene: 'Detail', visual: 'Zoom tekstur katun putih tebal & sablon tajam', voiceover: 'Combed 24s putih tebal jadi aman tidak menerawang.' },
          { time: '11-15s', scene: 'CTA', visual: 'Catalog card + checkout CTA', voiceover: 'Klik keranjang kuning sekarang mumpung semua size masih lengkap!' },
        ],
        veo_grok_video_prompt:
          'Vertical 9:16 lifestyle fashion reel, young Indonesian creative sipping iced coffee at an aesthetic minimalist Jakarta coffee shop wearing this exact white oversized graphic t-shirt unchanged, warm natural afternoon sunlight, crisp shallow depth of field.',
      },
      assets: {
        catalog_thumb: makeDemoSvg('#27272a', '#34d399', 'MIDNIGHT BREW', 'JAPANESE STREETWEAR • DROP #3', 'CATALOG HERO'),
        studio_thumb: makeDemoSvg('#27272a', '#10b981', 'MIDNIGHT BREW', 'STUDIO FLAT-LAY MOCKUP', 'STUDIO MOCKUP'),
        artwork_thumb: makeDemoSvg('#18181b', '#34d399', 'BREW CLUB DTF', 'ISOLATED TRANSPARENT PNG', 'DTF ARTWORK'),
        detail_thumb: makeDemoSvg('#27272a', '#6ee7b7', 'ZOOM DETAIL', 'CRISP DTF PRINT DETAIL', 'CLOSE-UP'),
        folder_url: '',
        artwork_url: '',
        video_url: '',
      },
    },
  ],
};

/* ---------- Utilities ---------- */
function showToast(msg) {
  const el = document.getElementById('toast');
  el.textContent = msg;
  el.classList.remove('hidden');
  clearTimeout(showToast._t);
  showToast._t = setTimeout(() => el.classList.add('hidden'), 2600);
}

function escapeHtml(s) {
  return String(s || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function getRiskMeta(level) {
  const u = String(level || 'AMAN').toUpperCase();
  if (u.includes('TINGGI')) return { cls: 'badge-risk-tinggi', boxCls: 'tinggi', label: '🔴 RISIKO TINGGI' };
  if (u.includes('HATI')) return { cls: 'badge-risk-hati', boxCls: 'hati', label: '🟡 HATI-HATI IP' };
  return { cls: 'badge-risk-aman', boxCls: 'aman', label: '🟢 AMAN' };
}

async function copyText(text, label) {
  try {
    await navigator.clipboard.writeText(text || '');
    showToast(`✓ Disalin: ${label}`);
  } catch {
    const ta = document.createElement('textarea');
    ta.value = text || '';
    document.body.appendChild(ta);
    ta.select();
    document.execCommand('copy');
    document.body.removeChild(ta);
    showToast(`✓ Disalin: ${label}`);
  }
}

/* ---------- Data Loading ---------- */
async function loadData() {
  const gasUrl = (localStorage.getItem(STORAGE_GAS_URL) || '').trim();
  const badge = document.getElementById('connBadge');

  if (!gasUrl) {
    state.mode = 'demo';
    state.drops = structuredClone(DEMO_DATA.drops);
    state.trendSummary = DEMO_DATA.trend_summary;
    badge.textContent = 'DEMO MODE';
    badge.className = 'conn-badge demo';
    populateDateFilter();
    render();
    return;
  }

  badge.textContent = 'SYNCING...';
  try {
    const res = await fetch(`${gasUrl}?action=list_drops&limit=90`);
    const data = await res.json();
    if (!data.ok) throw new Error(data.error || 'Gagal memuat dari GAS');

    state.mode = 'live';
    state.drops = data.drops || [];
    state.settings = data.settings || {};
    state.trendSummary = data.trend_summary || 'Terhubung live ke Google Sheets Kila Auto Studio.';
    badge.textContent = 'LIVE • SHEETS';
    badge.className = 'conn-badge live';
    populateDateFilter();
    render();
    showToast(`✓ Sync live berhasil (${state.drops.length} drops)`);
  } catch (err) {
    console.error(err);
    badge.textContent = 'SYNC ERROR';
    badge.className = 'conn-badge demo';
    showToast(`Gagal sync GAS: ${err.message}`);
    if (!state.drops.length) {
      state.drops = structuredClone(DEMO_DATA.drops);
      state.trendSummary = DEMO_DATA.trend_summary;
      populateDateFilter();
      render();
    }
  }
}

function populateDateFilter() {
  const sel = document.getElementById('dateFilter');
  const current = sel.value || 'ALL';
  const dates = [...new Set(state.drops.map((d) => d.date).filter(Boolean))].sort().reverse();
  sel.innerHTML = `<option value="ALL">Semua Tanggal (${dates.length})</option>` +
    dates.map((dt) => `<option value="${escapeHtml(dt)}">${escapeHtml(dt)}</option>`).join('');
  sel.value = dates.includes(current) ? current : 'ALL';
  state.filterDate = sel.value;
}

/* ---------- Rendering ---------- */
function getFilteredDrops() {
  return state.drops.filter((d) => {
    if (state.filterDate !== 'ALL' && d.date !== state.filterDate) return false;
    if (state.filterStatus !== 'ALL' && String(d.status).toUpperCase() !== state.filterStatus) return false;
    if (state.filterRisk !== 'ALL') {
      const r = String(d.ip_risk_level || 'AMAN').toUpperCase();
      if (state.filterRisk === 'AMAN' && !r.includes('AMAN')) return false;
      if (state.filterRisk === 'HATI-HATI IP' && !r.includes('HATI')) return false;
      if (state.filterRisk === 'RISIKO TINGGI' && !r.includes('TINGGI')) return false;
    }
    return true;
  });
}

function render() {
  document.getElementById('trendSummaryText').textContent = state.trendSummary;
  const approvedCount = state.drops.filter((d) => d.status === 'APPROVED').length;
  const launchedCount = state.drops.filter((d) => d.status === 'LAUNCHED').length;
  document.getElementById('statsSummary').textContent =
    `${state.drops.length} Total Drops • ${approvedCount} Approved • ${launchedCount} Launched`;

  const grid = document.getElementById('dropsGrid');
  const filtered = getFilteredDrops();

  if (!filtered.length) {
    grid.innerHTML = `<div class="empty-state">Tidak ada desain untuk filter ini. Coba ubah filter tanggal/status atau jalankan GitHub Actions untuk drop harian baru.</div>`;
    return;
  }

  grid.innerHTML = filtered
    .map((drop) => {
      const risk = getRiskMeta(drop.ip_risk_level);
      const a = drop.assets || {};
      const heroSrc = a.catalog_thumb || a.studio_thumb || a.artwork_thumb || '';
      const statusCls = `status-${String(drop.status || 'NEW').toUpperCase()}`;

      return `
      <article class="drop-card" data-id="${escapeHtml(drop.drop_id)}">
        <div class="card-media" data-open-detail="${escapeHtml(drop.drop_id)}">
          <img class="card-img" src="${escapeHtml(heroSrc)}" alt="${escapeHtml(drop.design_title)}" loading="lazy" />
          <div class="card-badges">
            <span class="badge badge-slot">DROP #${drop.slot || 1} • ${escapeHtml(drop.date)}</span>
            <span class="badge ${risk.cls}">${risk.label}</span>
          </div>
          <div class="card-view-pills" onclick="event.stopPropagation()">
            <button class="view-pill active" data-img-key="catalog_thumb">Catalog</button>
            <button class="view-pill" data-img-key="studio_thumb">Mockup</button>
            <button class="view-pill" data-img-key="artwork_thumb">DTF</button>
            <button class="view-pill" data-img-key="detail_thumb">Zoom</button>
          </div>
        </div>

        <div class="card-body">
          <div class="card-meta-row">
            <span>${escapeHtml(drop.category || 'Streetwear')}</span>
            <span class="status-pill ${statusCls}">${escapeHtml(drop.status || 'NEW')}</span>
          </div>
          <h3 class="card-title">${escapeHtml(drop.design_title)}</h3>
          <div class="card-trend">🔥 <strong>${escapeHtml(drop.trend_topic)}</strong></div>
          <p class="card-why">${escapeHtml(drop.why_it_sells)}</p>
          <div class="card-actions">
            <button class="btn btn-primary" data-open-detail="${escapeHtml(drop.drop_id)}">Buka Paket Launching</button>
            <button class="quick-approve-btn" data-quick-approve="${escapeHtml(drop.drop_id)}" title="Approve desain ini">
              ${drop.status === 'APPROVED' ? '✓ Approved' : '✓ Approve'}
            </button>
          </div>
        </div>
      </article>`;
    })
    .join('');

  // Bind card events
  grid.querySelectorAll('.view-pill').forEach((btn) => {
    btn.addEventListener('click', (e) => {
      e.stopPropagation();
      const card = btn.closest('.drop-card');
      const drop = state.drops.find((d) => d.drop_id === card.dataset.id);
      if (!drop) return;
      const key = btn.dataset.imgKey;
      const src = (drop.assets || {})[key] || drop.assets.catalog_thumb;
      if (src) card.querySelector('.card-img').src = src;
      card.querySelectorAll('.view-pill').forEach((p) => p.classList.remove('active'));
      btn.classList.add('active');
    });
  });

  grid.querySelectorAll('[data-open-detail]').forEach((el) => {
    el.addEventListener('click', () => openDetailModal(el.dataset.openDetail));
  });

  grid.querySelectorAll('[data-quick-approve]').forEach((btn) => {
    btn.addEventListener('click', () => updateDropStatus(btn.dataset.quickApprove, 'APPROVED', null));
  });
}

/* ---------- Detail Modal ---------- */
function openDetailModal(dropId) {
  const drop = state.drops.find((d) => d.drop_id === dropId);
  if (!drop) return;
  state.activeDrop = drop;
  state.pendingStatus = drop.status || 'NEW';
  state.activeKitTab = 'seo';

  document.getElementById('modalMeta').textContent =
    `DROP #${drop.slot} • ${drop.date} • ${drop.category} • Kaos ${drop.shirt_color === 'white' ? 'Putih' : 'Hitam'}`;
  document.getElementById('modalTitle').textContent = drop.design_title;

  const a = drop.assets || {};
  const thumbs = [
    { key: 'catalog_thumb', label: 'Catalog', src: a.catalog_thumb },
    { key: 'studio_thumb', label: 'Mockup', src: a.studio_thumb },
    { key: 'artwork_thumb', label: 'DTF PNG', src: a.artwork_thumb },
    { key: 'detail_thumb', label: 'Zoom', src: a.detail_thumb },
  ].filter((t) => t.src);

  const mainImg = document.getElementById('modalMainImg');
  mainImg.src = thumbs[0] ? thumbs[0].src : '';

  const strip = document.getElementById('modalThumbStrip');
  strip.innerHTML = thumbs
    .map(
      (t, i) => `
      <button class="thumb-btn ${i === 0 ? 'active' : ''}" data-src="${escapeHtml(t.src)}">
        <img src="${escapeHtml(t.src)}" alt="${t.label}" />
        <span>${t.label}</span>
      </button>`
    )
    .join('');

  strip.querySelectorAll('.thumb-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      mainImg.src = btn.dataset.src;
      strip.querySelectorAll('.thumb-btn').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
    });
  });

  // Drive Links
  const linksHtml = [];
  if (a.folder_url) linksHtml.push(`<a class="drive-link" href="${escapeHtml(a.folder_url)}" target="_blank">📁 Folder Drive</a>`);
  if (a.artwork_url) linksHtml.push(`<a class="drive-link" href="${escapeHtml(a.artwork_url)}" target="_blank">🎨 Download Artwork DTF</a>`);
  if (a.video_url) linksHtml.push(`<a class="drive-link" href="${escapeHtml(a.video_url)}" target="_blank">🎬 Tonton / Download Video 9:16</a>`);
  if (!linksHtml.length) {
    linksHtml.push(`<span class="helper-text" style="margin:0;">Mode Demo — tautan Google Drive & MP4 muncul otomatis setelah terhubung ke GAS.</span>`);
  }
  document.getElementById('modalDriveLinks').innerHTML = linksHtml.join('');

  // IP Risk Alert Box
  const risk = getRiskMeta(drop.ip_risk_level);
  const ipBox = document.getElementById('modalIpBox');
  ipBox.className = `ip-alert-box ${risk.boxCls}`;
  ipBox.innerHTML = `<strong>${risk.label} — Tren: ${escapeHtml(drop.trend_topic)}</strong><br/>${escapeHtml(drop.ip_risk_note || 'Periksa kembali kelayakan listing marketplace.')}`;

  // Status buttons & notes
  document.getElementById('modalNotes').value = drop.notes || '';
  refreshStatusButtons();

  // Kit tabs
  document.querySelectorAll('#kitTabs .kit-tab').forEach((t) => {
    t.classList.toggle('active', t.dataset.kit === 'seo');
  });
  renderKitTab();

  document.getElementById('detailModal').classList.remove('hidden');
}

function refreshStatusButtons() {
  document.querySelectorAll('#modalStatusBtns .btn-status').forEach((btn) => {
    btn.classList.toggle('active', btn.dataset.setStatus === state.pendingStatus);
  });
}

function renderKitTab() {
  const drop = state.activeDrop;
  if (!drop) return;
  const c = drop.copy || {};
  const container = document.getElementById('kitContent');

  if (state.activeKitTab === 'seo') {
    container.innerHTML = `
      <div class="copy-block">
        <div class="copy-block-head"><span>Judul SEO Utama (Keyword Tren)</span><button class="btn-copy" data-copy-field="seo_main">Copy</button></div>
        <div class="copy-pre">${escapeHtml(c.seo_title_main || '-')}</div>
      </div>
      <div class="copy-block">
        <div class="copy-block-head"><span>Judul SEO Aman HAKI (Rekomendasi Shopee/TikTok)</span><button class="btn-copy" data-copy-field="seo_safe">Copy</button></div>
        <div class="copy-pre">${escapeHtml(c.seo_title_safe || '-')}</div>
      </div>
      <div class="copy-block">
        <div class="copy-block-head"><span>Deskripsi Produk Marketplace</span><button class="btn-copy" data-copy-field="desc">Copy</button></div>
        <div class="copy-pre">${escapeHtml(c.marketplace_description || '-')}</div>
      </div>`;
  } else if (state.activeKitTab === 'captions') {
    const caps = c.captions || {};
    container.innerHTML = `
      <div class="copy-block">
        <div class="copy-block-head"><span>Instagram Feed / Reels</span><button class="btn-copy" data-copy-field="cap_ig">Copy</button></div>
        <div class="copy-pre">${escapeHtml(caps.instagram || '-')}</div>
      </div>
      <div class="copy-block">
        <div class="copy-block-head"><span>TikTok / Shopee Video</span><button class="btn-copy" data-copy-field="cap_tt">Copy</button></div>
        <div class="copy-pre">${escapeHtml(caps.tiktok || '-')}</div>
      </div>
      <div class="copy-block">
        <div class="copy-block-head"><span>Threads / X</span><button class="btn-copy" data-copy-field="cap_th">Copy</button></div>
        <div class="copy-pre">${escapeHtml(caps.threads || '-')}</div>
      </div>
      <div class="copy-block">
        <div class="copy-block-head"><span>Hashtags</span><button class="btn-copy" data-copy-field="hashtags">Copy</button></div>
        <div class="copy-pre">${escapeHtml(c.hashtags || '-')}</div>
      </div>`;
  } else if (state.activeKitTab === 'script') {
    const scenes = Array.isArray(c.video_script_15s) ? c.video_script_15s : [];
    const rows = scenes
      .map(
        (s) => `
        <div class="script-row">
          <div class="script-time">${escapeHtml(s.time)}<br/><small style="color:#a1a1aa">${escapeHtml(s.scene)}</small></div>
          <div>
            <div><strong>Visual:</strong> ${escapeHtml(s.visual)}</div>
            <div style="margin-top:4px;color:#d4d4d8;"><strong>VO/Teks:</strong> "${escapeHtml(s.voiceover)}"</div>
          </div>
        </div>`
      )
      .join('');
    container.innerHTML = `
      <div class="copy-block">
        <div class="copy-block-head"><span>Storyboard Video 15 Detik (9:16)</span><button class="btn-copy" data-copy-field="script_all">Copy Full Script</button></div>
        ${rows || '<div class="copy-pre">Belum ada script video.</div>'}
      </div>`;
  } else if (state.activeKitTab === 'veo') {
    container.innerHTML = `
      <div class="copy-block">
        <div class="copy-block-head"><span>Prompt Video Sinematik (Veo / Grok Imagine)</span><button class="btn-copy" data-copy-field="veo">Copy Prompt</button></div>
        <div class="copy-pre">${escapeHtml(c.veo_grok_video_prompt || '-')}</div>
      </div>
      <div class="copy-block">
        <div class="copy-block-head"><span>Cara Pakai Rp0 dengan Langganan Gemini Pro-mu</span></div>
        <div class="copy-pre">1. Download gambar <strong>Studio Mockup</strong> di kiri.\n2. Buka <strong>Gemini Pro Web</strong> (atau Grok Web).\n3. Upload foto mockup tersebut lalu paste prompt di atas untuk generate video model manusia bergerak tanpa biaya API!</div>
        <div style="margin-top:10px;display:flex;gap:8px;flex-wrap:wrap;">
          <a class="drive-link" href="https://gemini.google.com/" target="_blank">✨ Buka Gemini Pro Web</a>
          <a class="drive-link" href="https://grok.com/" target="_blank">⚡ Buka Grok Web</a>
        </div>
      </div>`;
  }

  container.querySelectorAll('[data-copy-field]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const f = btn.dataset.copyField;
      const caps = c.captions || {};
      const map = {
        seo_main: [c.seo_title_main, 'Judul SEO Utama'],
        seo_safe: [c.seo_title_safe, 'Judul SEO Aman HAKI'],
        desc: [c.marketplace_description, 'Deskripsi Marketplace'],
        cap_ig: [`${caps.instagram || ''}\n\n${c.hashtags || ''}`.trim(), 'Caption Instagram'],
        cap_tt: [`${caps.tiktok || ''}\n\n${c.hashtags || ''}`.trim(), 'Caption TikTok'],
        cap_th: [caps.threads || '', 'Caption Threads'],
        hashtags: [c.hashtags || '', 'Hashtags'],
        script_all: [
          (c.video_script_15s || []).map((s) => `[${s.time} ${s.scene}] Visual: ${s.visual} | VO: ${s.voiceover}`).join('\n'),
          'Script Video 15s',
        ],
        veo: [c.veo_grok_video_prompt || '', 'Prompt Veo / Grok'],
      };
      const [val, label] = map[f] || ['', 'Teks'];
      copyText(val, label);
    });
  });
}

async function updateDropStatus(dropId, newStatus, notes) {
  const drop = state.drops.find((d) => d.drop_id === dropId);
  if (!drop) return;

  drop.status = newStatus;
  if (notes !== null) drop.notes = notes;
  render();

  if (state.mode !== 'live') {
    showToast(`✓ [Demo] ${drop.design_title} -> ${newStatus}`);
    return;
  }

  const gasUrl = (localStorage.getItem(STORAGE_GAS_URL) || '').trim();
  const secret = (localStorage.getItem(STORAGE_SECRET) || '').trim();
  try {
    // Use text/plain to avoid CORS preflight with Google Apps Script Web App
    const res = await fetch(gasUrl, {
      method: 'POST',
      headers: { 'Content-Type': 'text/plain;charset=utf-8' },
      body: JSON.stringify({
        action: 'update_status',
        secret,
        drop_id: dropId,
        status: newStatus,
        notes: notes !== null ? notes : undefined,
      }),
    });
    const data = await res.json();
    if (!data.ok) throw new Error(data.error || 'Update failed');
    showToast(`✓ Tersimpan di Sheets: ${newStatus}`);
  } catch (err) {
    showToast(`Gagal simpan ke Sheets: ${err.message}`);
  }
}

/* ---------- Event Listeners ---------- */
document.addEventListener('DOMContentLoaded', () => {
  // Filter listeners
  document.getElementById('dateFilter').addEventListener('change', (e) => {
    state.filterDate = e.target.value;
    render();
  });

  document.getElementById('riskFilter').addEventListener('change', (e) => {
    state.filterRisk = e.target.value;
    render();
  });

  document.querySelectorAll('#statusTabs .tab-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('#statusTabs .tab-btn').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      state.filterStatus = btn.dataset.status;
      render();
    });
  });

  // Modal close handlers
  document.querySelectorAll('[data-close]').forEach((el) => {
    el.addEventListener('click', () => {
      document.getElementById(el.dataset.close).classList.add('hidden');
    });
  });

  // Detail modal status + tabs
  document.querySelectorAll('#modalStatusBtns .btn-status').forEach((btn) => {
    btn.addEventListener('click', () => {
      state.pendingStatus = btn.dataset.setStatus;
      refreshStatusButtons();
    });
  });

  document.getElementById('btnSaveNotes').addEventListener('click', () => {
    if (!state.activeDrop) return;
    const notes = document.getElementById('modalNotes').value;
    updateDropStatus(state.activeDrop.drop_id, state.pendingStatus, notes);
  });

  document.querySelectorAll('#kitTabs .kit-tab').forEach((btn) => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('#kitTabs .kit-tab').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      state.activeKitTab = btn.dataset.kit;
      renderKitTab();
    });
  });

  // Settings modal
  document.getElementById('btnSettings').addEventListener('click', () => {
    document.getElementById('inputGasUrl').value = localStorage.getItem(STORAGE_GAS_URL) || '';
    document.getElementById('inputSecret').value = localStorage.getItem(STORAGE_SECRET) || '';
    document.getElementById('settingsModal').classList.remove('hidden');
  });

  document.getElementById('btnSaveConfig').addEventListener('click', () => {
    localStorage.setItem(STORAGE_GAS_URL, document.getElementById('inputGasUrl').value.trim());
    localStorage.setItem(STORAGE_SECRET, document.getElementById('inputSecret').value.trim());
    document.getElementById('settingsModal').classList.add('hidden');
    loadData();
  });

  document.getElementById('btnUseDemo').addEventListener('click', () => {
    localStorage.removeItem(STORAGE_GAS_URL);
    document.getElementById('settingsModal').classList.add('hidden');
    loadData();
    showToast('Beralih ke Demo Mode');
  });

  document.getElementById('btnSync').addEventListener('click', loadData);

  // Research Scope & Run Anytime modal
  document.getElementById('btnResearch').addEventListener('click', openResearchModal);
  document.getElementById('btnSaveResearch').addEventListener('click', () => saveResearchConfig(false));
  document.getElementById('btnSaveAndRun').addEventListener('click', () => saveResearchConfig(true));

  // Initial load
  loadData();
});

function openResearchModal() {
  const s = state.settings || {};
  document.getElementById('cfgCustomTopic').value = s.CUSTOM_TOPIC || '';
  document.getElementById('cfgNewsKeywords').value =
    s.CUSTOM_NEWS_KEYWORDS || 'konser jakarta, pokemon, anime viral, streetwear, timnas';
  document.getElementById('cfgSlot1').value = s.SLOT_1_CATEGORY || 'Pop Culture / Gaming / Anime / Film';
  document.getElementById('cfgSlot2').value = s.SLOT_2_CATEGORY || 'Musik / Konser / Band / Event Hiburan';
  document.getElementById('cfgSlot3').value = s.SLOT_3_CATEGORY || 'Streetwear / Lifestyle / Olahraga / Meme Viral';
  document.getElementById('cfgDesignStyle').value =
    s.DESIGN_STYLE_PREF || 'Vintage 90s Bootleg, Retro Japanese Poster, Grunge Tour Tee';
  document.getElementById('cfgShirtColor').value = (s.SHIRT_COLOR_PREF || 'AUTO').toUpperCase();
  document.getElementById('cfgRecipientEmail').value = s.RECIPIENT_EMAIL || 'oktavianusreynaldo@gmail.com';

  const activeRegions = (s.TREND_REGIONS || 'ID,US,JP')
    .split(',')
    .map((r) => r.trim().toUpperCase());
  document.querySelectorAll('#cfgRegions input[type="checkbox"]').forEach((cb) => {
    cb.checked = activeRegions.includes(cb.value);
  });

  const fb = document.getElementById('runFeedbackBox');
  fb.className = 'run-feedback hidden';
  fb.innerHTML = '';

  document.getElementById('researchModal').classList.remove('hidden');
}

async function saveResearchConfig(triggerRunNow) {
  const gasUrl = (localStorage.getItem(STORAGE_GAS_URL) || '').trim();
  const secret = (localStorage.getItem(STORAGE_SECRET) || '').trim();
  const fb = document.getElementById('runFeedbackBox');

  if (!gasUrl) {
    fb.className = 'run-feedback warn';
    fb.innerHTML = 'Hubungkan dulu <strong>⚙ Koneksi GAS</strong> agar pengaturan tersimpan ke Google Sheets dan bisa memicu Run Anytime.';
    return;
  }

  const checkedRegions = Array.from(document.querySelectorAll('#cfgRegions input[type="checkbox"]:checked')).map(
    (cb) => cb.value
  );

  const newSettings = {
    CUSTOM_TOPIC: document.getElementById('cfgCustomTopic').value.trim(),
    TREND_REGIONS: checkedRegions.length ? checkedRegions.join(',') : 'ID,US,JP',
    CUSTOM_NEWS_KEYWORDS: document.getElementById('cfgNewsKeywords').value.trim(),
    SLOT_1_CATEGORY: document.getElementById('cfgSlot1').value.trim(),
    SLOT_2_CATEGORY: document.getElementById('cfgSlot2').value.trim(),
    SLOT_3_CATEGORY: document.getElementById('cfgSlot3').value.trim(),
    DESIGN_STYLE_PREF: document.getElementById('cfgDesignStyle').value.trim(),
    SHIRT_COLOR_PREF: document.getElementById('cfgShirtColor').value,
    RECIPIENT_EMAIL: document.getElementById('cfgRecipientEmail').value.trim(),
  };

  const btnSave = document.getElementById('btnSaveResearch');
  const btnRun = document.getElementById('btnSaveAndRun');
  btnSave.disabled = true;
  btnRun.disabled = true;

  try {
    // 1. Save settings to Google Sheet
    const saveRes = await fetch(gasUrl, {
      method: 'POST',
      headers: { 'Content-Type': 'text/plain;charset=utf-8' },
      body: JSON.stringify({
        action: 'save_settings',
        secret,
        settings: newSettings,
      }),
    });
    const saveData = await saveRes.json();
    if (!saveData.ok) throw new Error(saveData.error || 'Gagal menyimpan Settings');

    state.settings = saveData.settings || { ...state.settings, ...newSettings };

    if (!triggerRunNow) {
      fb.className = 'run-feedback ok';
      fb.innerHTML = '✓ Pengaturan riset berhasil disimpan ke tab <strong>Settings</strong> Google Sheets! Berlaku otomatis untuk jadwal 07:00 WIB & run berikutnya.';
      showToast('✓ Pengaturan riset tersimpan');
      return;
    }

    // 2. Trigger GitHub Actions live right now!
    fb.className = 'run-feedback ok';
    fb.innerHTML = '⏳ Pengaturan tersimpan. Memicu 4 Agent di GitHub Actions...';

    const runRes = await fetch(gasUrl, {
      method: 'POST',
      headers: { 'Content-Type': 'text/plain;charset=utf-8' },
      body: JSON.stringify({
        action: 'trigger_github_run',
        secret,
        custom_topic: newSettings.CUSTOM_TOPIC,
      }),
    });
    const runData = await runRes.json();

    if (runData.ok) {
      fb.className = 'run-feedback ok';
      fb.innerHTML = `🚀 <strong>${escapeHtml(runData.message)}</strong><br/><a href="${escapeHtml(runData.actions_url)}" target="_blank">Pantau progress live di GitHub Actions →</a>`;
      showToast('🚀 4 Agent sedang jalan sekarang!');
    } else if (runData.needs_pat) {
      fb.className = 'run-feedback warn';
      fb.innerHTML = `✓ Pengaturan sudah tersimpan di Google Sheets!<br/>Supaya tombol ini bisa memicu GitHub 1-klik, tambahkan <code>GITHUB_PAT</code> di GAS Script Properties — atau klik langsung: <a href="${escapeHtml(runData.actions_url)}" target="_blank">Buka GitHub Actions & klik Run workflow →</a>`;
    } else {
      throw new Error(runData.error || 'Gagal memicu GitHub Actions');
    }
  } catch (err) {
    fb.className = 'run-feedback warn';
    fb.innerHTML = `Gagal: ${escapeHtml(err.message)}`;
  } finally {
    btnSave.disabled = false;
    btnRun.disabled = false;
  }
}
