/**
 * Kila Auto Studio — Google Apps Script Backend (Drive + Sheets + Daily Email + REST API)
 *
 * Cara Setup Singkat:
 * 1. Buat Google Sheet baru (misal: "[DB] Kila Auto Studio").
 * 2. Buka Extensions -> Apps Script -> paste seluruh kode ini.
 * 3. Buka Project Settings (ikon gerigi) -> Script Properties -> tambahkan:
 *      STUDIO_SECRET = <buat kata sandi acak buatanmu, misal kila2026rahasia>
 * 4. Jalankan fungsi `setupStudioSheet()` 1 kali (klik Run & beri izin akses Drive/Sheets/Gmail).
 * 5. Klik Deploy -> New deployment -> Web app:
 *      - Execute as: Me
 *      - Who has access: Anyone
 * 6. Salin URL Web App (/exec) untuk dimasukkan ke GitHub Secrets & Dashboard Cloudflare Pages.
 */

const DRIVE_ROOT_FOLDER = 'Kila_Auto_Studio';
const SHEET_DROPS = 'Daily_Drops';
const SHEET_TRENDS = 'Trend_Logs';
const SHEET_SETTINGS = 'Settings';

const DROPS_HEADERS = [
  'Date',
  'Created_WIB',
  'Drop_ID',
  'Slot',
  'Category',
  'Trend_Topic',
  'Trend_Source',
  'Why_It_Sells',
  'Design_Title',
  'Design_Style',
  'Shirt_Color',
  'IP_Risk_Level',
  'IP_Risk_Note',
  'Image_Engine',
  'Status',
  'SEO_Title_Main',
  'SEO_Title_Safe',
  'Description',
  'Captions_JSON',
  'Hashtags',
  'Video_Script_JSON',
  'Veo_Grok_Prompt',
  'Artwork_URL',
  'Artwork_Thumb',
  'Studio_URL',
  'Studio_Thumb',
  'Catalog_URL',
  'Catalog_Thumb',
  'Detail_URL',
  'Detail_Thumb',
  'Video_URL',
  'Folder_URL',
  'Notes',
  'Updated_At',
];

function onOpen() {
  SpreadsheetApp.getUi()
    .createMenu('Kila Auto Studio')
    .addItem('Initialize / Repair Tabs', 'setupStudioSheet')
    .addToUi();
}

function setupStudioSheet() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();

  // 1. Daily_Drops
  let drops = ss.getSheetByName(SHEET_DROPS);
  if (!drops) {
    drops = ss.insertSheet(SHEET_DROPS);
  }
  if (drops.getLastRow() === 0) {
    drops.appendRow(DROPS_HEADERS);
    drops.getRange(1, 1, 1, DROPS_HEADERS.length)
      .setBackground('#111827')
      .setFontColor('#FACC15')
      .setFontWeight('bold');
    drops.setFrozenRows(1);
  }

  // 2. Trend_Logs
  let trends = ss.getSheetByName(SHEET_TRENDS);
  if (!trends) {
    trends = ss.insertSheet(SHEET_TRENDS);
  }
  if (trends.getLastRow() === 0) {
    const tHeaders = ['Date', 'Logged_WIB', 'Trend_Summary', 'Trends_Count', 'Top_20_Trends'];
    trends.appendRow(tHeaders);
    trends.getRange(1, 1, 1, tHeaders.length)
      .setBackground('#111827')
      .setFontColor('#38BDF8')
      .setFontWeight('bold');
    trends.setFrozenRows(1);
  }

  // 3. Settings
  let settings = ss.getSheetByName(SHEET_SETTINGS);
  if (!settings) {
    settings = ss.insertSheet(SHEET_SETTINGS);
  }
  if (settings.getLastRow() === 0) {
    settings.appendRow(['Key', 'Value', 'Description']);
    settings.getRange(1, 1, 1, 3)
      .setBackground('#111827')
      .setFontColor('#34D399')
      .setFontWeight('bold');
    settings.appendRow(['BRAND_NAME', 'Kila Lifewear', 'Nama brand untuk email & katalog']);
    settings.appendRow(['RECIPIENT_EMAIL', 'oktavianusreynaldo@gmail.com', 'Bisa pisahkan beberapa email dengan koma']);
    settings.appendRow(['DASHBOARD_URL', '', 'URL Cloudflare Pages kamu (misal https://kilastudio.pages.dev)']);
    settings.appendRow(['TREND_REGIONS', 'ID,US,JP', 'Wilayah Google Trends dipisah koma (ID, US, JP, KR)']);
    settings.appendRow(['CUSTOM_TOPIC', '', 'Opsional: paksa fokus riset hari ini (misal: Pokemon, Konser Coldplay, F1). Kosongkan untuk otomatis tren harian']);
    settings.appendRow(['CUSTOM_NEWS_KEYWORDS', 'konser jakarta, pokemon, anime viral, streetwear, timnas', 'Kata kunci tambahan untuk radar Google News ID (pisah koma)']);
    settings.appendRow(['SLOT_1_CATEGORY', 'Pop Culture / Gaming / Anime / Film', 'Cakupan desain Slot #1']);
    settings.appendRow(['SLOT_2_CATEGORY', 'Musik / Konser / Band / Event Hiburan', 'Cakupan desain Slot #2']);
    settings.appendRow(['SLOT_3_CATEGORY', 'Streetwear / Lifestyle / Olahraga / Meme Viral', 'Cakupan desain Slot #3']);
    settings.appendRow(['DESIGN_STYLE_PREF', 'Vintage 90s Bootleg, Retro Japanese Poster, Grunge Tour Tee', 'Preferensi gaya visual desain kaos']);
    settings.appendRow(['SHIRT_COLOR_PREF', 'AUTO', 'Pilihan warna kaos: AUTO, BLACK, atau WHITE']);
    settings.appendRow(['GITHUB_REPO', 'oktavianusreynaldo-glitch/kilastudio', 'Repo GitHub untuk tombol Run Sekarang']);
    settings.setFrozenRows(1);
  }

  // Ensure root Drive folder exists
  _getOrCreateFolder(DriveApp.getRootFolder(), DRIVE_ROOT_FOLDER);

  return { ok: true, message: 'Studio sheets & Drive folder initialized.' };
}

function doGet(e) {
  try {
    const params = (e && e.parameter) || {};
    const action = params.action || 'ping';

    if (action === 'ping') {
      return _jsonOut({ ok: true, service: 'Kila Auto Studio GAS', time_wib: _nowWib() });
    }

    if (action === 'list_drops') {
      const limit = Math.min(parseInt(params.limit || '60', 10) || 60, 200);
      const filterDate = (params.date || '').trim();
      return _jsonOut(_listDrops(limit, filterDate));
    }

    if (action === 'get_settings') {
      return _jsonOut({ ok: true, settings: _readSettings() });
    }

    return _jsonOut({ ok: false, error: 'Unknown GET action: ' + action });
  } catch (err) {
    return _jsonOut({ ok: false, error: String(err) });
  }
}

function doPost(e) {
  try {
    const raw = (e && e.postData && e.postData.contents) || '{}';
    const body = JSON.parse(raw);

    // Verify shared secret
    const expectedSecret = PropertiesService.getScriptProperties().getProperty('STUDIO_SECRET') || '';
    if (expectedSecret && body.secret !== expectedSecret) {
      return _jsonOut({ ok: false, error: 'Unauthorized: invalid STUDIO_SECRET' });
    }

    const action = body.action || '';
    if (action === 'upload_asset') {
      return _jsonOut(_handleUploadAsset(body));
    }
    if (action === 'save_drop') {
      return _jsonOut(_handleSaveDrop(body.drop || {}));
    }
    if (action === 'save_trend_log') {
      return _jsonOut(_handleSaveTrendLog(body));
    }
    if (action === 'send_daily_email') {
      return _jsonOut(_handleSendDailyEmail(body));
    }
    if (action === 'update_status') {
      return _jsonOut(_handleUpdateStatus(body));
    }
    if (action === 'save_settings') {
      return _jsonOut(_handleSaveSettings(body.settings || {}));
    }
    if (action === 'trigger_github_run') {
      return _jsonOut(_handleTriggerGithubRun(body));
    }

    return _jsonOut({ ok: false, error: 'Unknown POST action: ' + action });
  } catch (err) {
    return _jsonOut({ ok: false, error: String(err) });
  }
}

/* ==================== HANDLERS ==================== */

function _handleUploadAsset(body) {
  const dateStr = body.date || Utilities.formatDate(new Date(), 'Asia/Jakarta', 'yyyy-MM-dd');
  const slot = body.slot || 1;
  const slug = body.slug || 'design';
  const filename = body.filename || 'asset.png';
  const mimeType = body.mime_type || 'application/octet-stream';
  const b64 = body.base64_data || '';

  if (!b64) {
    return { ok: false, error: 'Missing base64_data' };
  }

  const root = _getOrCreateFolder(DriveApp.getRootFolder(), DRIVE_ROOT_FOLDER);
  const dateFolder = _getOrCreateFolder(root, dateStr);
  const designFolder = _getOrCreateFolder(dateFolder, 'Design_' + slot + '_' + slug);

  // Overwrite if filename already exists in this folder
  const existing = designFolder.getFilesByName(filename);
  while (existing.hasNext()) {
    existing.next().setTrashed(true);
  }

  const bytes = Utilities.base64Decode(b64);
  const blob = Utilities.newBlob(bytes, mimeType, filename);
  const file = designFolder.createFile(blob);

  // Allow dashboard & email image thumbnails to load cleanly
  try {
    file.setSharing(DriveApp.Access.ANYONE_WITH_LINK, DriveApp.Permission.VIEW);
    designFolder.setSharing(DriveApp.Access.ANYONE_WITH_LINK, DriveApp.Permission.VIEW);
  } catch (shareErr) {
    // Non-fatal on restricted Workspace domains
  }

  const fileId = file.getId();
  return {
    ok: true,
    file_id: fileId,
    view_url: 'https://drive.google.com/file/d/' + fileId + '/view',
    thumb_url: 'https://drive.google.com/thumbnail?id=' + fileId + '&sz=w1200',
    download_url: 'https://drive.google.com/uc?export=download&id=' + fileId,
    folder_url: designFolder.getUrl(),
  };
}

function _handleSaveDrop(drop) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sheet = ss.getSheetByName(SHEET_DROPS);
  if (!sheet) {
    setupStudioSheet();
    sheet = ss.getSheetByName(SHEET_DROPS);
  }

  const copy = drop.copy || {};
  const assets = drop.assets || {};
  const nowStr = _nowWib();

  const row = [
    drop.date || '',
    drop.created_wib || nowStr,
    drop.drop_id || '',
    drop.slot || 1,
    drop.category || '',
    drop.trend_topic || '',
    drop.trend_source || '',
    drop.why_it_sells || '',
    drop.design_title || '',
    drop.design_style || '',
    drop.shirt_color || 'black',
    drop.ip_risk_level || 'AMAN',
    drop.ip_risk_note || '',
    drop.image_engine || '',
    drop.status || 'NEW',
    copy.seo_title_main || '',
    copy.seo_title_safe || '',
    copy.marketplace_description || '',
    JSON.stringify(copy.captions || {}),
    copy.hashtags || '',
    JSON.stringify(copy.video_script_15s || []),
    copy.veo_grok_video_prompt || '',
    assets.artwork_url || '',
    assets.artwork_thumb || '',
    assets.studio_url || '',
    assets.studio_thumb || '',
    assets.catalog_url || '',
    assets.catalog_thumb || '',
    assets.detail_url || '',
    assets.detail_thumb || '',
    assets.video_url || '',
    assets.folder_url || '',
    '',
    nowStr,
  ];

  sheet.appendRow(row);
  return { ok: true, drop_id: drop.drop_id };
}

function _handleSaveTrendLog(body) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sheet = ss.getSheetByName(SHEET_TRENDS);
  if (!sheet) {
    setupStudioSheet();
    sheet = ss.getSheetByName(SHEET_TRENDS);
  }
  sheet.appendRow([
    body.date || '',
    _nowWib(),
    body.summary || '',
    body.trends_count || 0,
    (body.top_titles || []).join(' | '),
  ]);
  return { ok: true };
}

function _handleUpdateStatus(body) {
  const dropId = (body.drop_id || '').trim();
  const newStatus = (body.status || '').trim().toUpperCase();
  const notes = body.notes !== undefined ? String(body.notes) : null;

  if (!dropId) return { ok: false, error: 'Missing drop_id' };

  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getSheetByName(SHEET_DROPS);
  if (!sheet) return { ok: false, error: 'Daily_Drops sheet not found' };

  const data = sheet.getDataRange().getValues();
  const headers = data[0];
  const idCol = headers.indexOf('Drop_ID');
  const statusCol = headers.indexOf('Status');
  const notesCol = headers.indexOf('Notes');
  const updatedCol = headers.indexOf('Updated_At');

  for (let i = 1; i < data.length; i++) {
    if (String(data[i][idCol]) === dropId) {
      if (newStatus && statusCol >= 0) sheet.getRange(i + 1, statusCol + 1).setValue(newStatus);
      if (notes !== null && notesCol >= 0) sheet.getRange(i + 1, notesCol + 1).setValue(notes);
      if (updatedCol >= 0) sheet.getRange(i + 1, updatedCol + 1).setValue(_nowWib());
      return { ok: true, drop_id: dropId, status: newStatus, updated_at: _nowWib() };
    }
  }
  return { ok: false, error: 'Drop_ID not found: ' + dropId };
}

function _handleSaveSettings(newSettings) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sheet = ss.getSheetByName(SHEET_SETTINGS);
  if (!sheet) {
    setupStudioSheet();
    sheet = ss.getSheetByName(SHEET_SETTINGS);
  }
  const data = sheet.getDataRange().getValues();
  Object.keys(newSettings).forEach(function (k) {
    let found = false;
    for (let i = 1; i < data.length; i++) {
      if (String(data[i][0]) === k) {
        sheet.getRange(i + 1, 2).setValue(newSettings[k]);
        found = true;
        break;
      }
    }
    if (!found) {
      sheet.appendRow([k, newSettings[k], 'Updated from Dashboard']);
    }
  });
  return { ok: true, settings: _readSettings() };
}

function _handleTriggerGithubRun(body) {
  const props = PropertiesService.getScriptProperties();
  const pat = (props.getProperty('GITHUB_PAT') || '').trim();
  const settings = _readSettings();
  const repo = (body.repo || settings.GITHUB_REPO || 'oktavianusreynaldo-glitch/kilastudio').trim();

  if (!pat) {
    return {
      ok: false,
      needs_pat: true,
      actions_url: 'https://github.com/' + repo + '/actions/workflows/daily_studio.yml',
      error: 'GITHUB_PAT belum dipasang di GAS Script Properties. Tambahkan GITHUB_PAT (izin Actions: Read & write) agar tombol Run Sekarang bekerja 1-klik.',
    };
  }

  const inputs = { dry_run: 'false' };
  if (body.custom_topic !== undefined && String(body.custom_topic).trim() !== '') {
    inputs.custom_topic = String(body.custom_topic).trim();
  }

  const url = 'https://api.github.com/repos/' + repo + '/actions/workflows/daily_studio.yml/dispatches';
  const resp = UrlFetchApp.fetch(url, {
    method: 'post',
    contentType: 'application/json',
    muteHttpExceptions: true,
    headers: {
      Authorization: 'Bearer ' + pat,
      Accept: 'application/vnd.github+json',
      'X-GitHub-Api-Version': '2022-11-28',
    },
    payload: JSON.stringify({
      ref: 'main',
      inputs: inputs,
    }),
  });

  const code = resp.getResponseCode();
  if (code === 204 || code === 200 || code === 201) {
    return {
      ok: true,
      message: 'GitHub Actions berhasil dipicu! 4 Agent sedang bekerja (~2-3 menit), cek Email & klik Sync sebentar lagi.',
      actions_url: 'https://github.com/' + repo + '/actions',
    };
  }

  return {
    ok: false,
    error: 'GitHub API HTTP ' + code + ': ' + resp.getContentText().slice(0, 220),
    actions_url: 'https://github.com/' + repo + '/actions',
  };
}

function _handleSendDailyEmail(body) {
  const settings = _readSettings();
  const brand = settings.BRAND_NAME || 'Kila Lifewear';
  const recipient = (body.recipient_email || settings.RECIPIENT_EMAIL || 'oktavianusreynaldo@gmail.com').trim();
  const dashboardUrl = (body.dashboard_url || settings.DASHBOARD_URL || '').trim();
  const dateStr = body.date || Utilities.formatDate(new Date(), 'Asia/Jakarta', 'yyyy-MM-dd');
  const summary = body.summary || '3 desain kaos harian berbasis riset tren live sudah siap direview.';
  const drops = body.drops || [];

  const subject = '🔥 [' + brand + '] 3 Desain Kaos Tren Hari Ini — ' + dateStr;

  let cardsHtml = '';
  drops.forEach(function (d) {
    const copy = d.copy || {};
    const assets = d.assets || {};
    const risk = String(d.ip_risk_level || 'AMAN').toUpperCase();
    let badgeBg = '#065F46';
    let badgeTxt = '#D1FAE5';
    let badgeLabel = '🟢 AMAN KOMERSIAL';
    if (risk.indexOf('TINGGI') >= 0) {
      badgeBg = '#991B1B';
      badgeTxt = '#FEE2E2';
      badgeLabel = '🔴 RISIKO HAKI TINGGI';
    } else if (risk.indexOf('HATI') >= 0) {
      badgeBg = '#92400E';
      badgeTxt = '#FEF3C7';
      badgeLabel = '🟡 HATI-HATI IP';
    }

    const previewImg = assets.catalog_thumb || assets.studio_thumb || assets.artwork_thumb || '';
    const imgBlock = previewImg
      ? '<img src="' + previewImg + '" alt="' + _esc(d.design_title) + '" style="width:100%;max-width:520px;border-radius:12px;display:block;margin:12px 0;border:1px solid #27272A;" />'
      : '';

    const links = [];
    if (assets.folder_url) links.push('<a href="' + assets.folder_url + '" style="color:#FACC15;text-decoration:none;font-weight:bold;">📁 Folder Drive</a>');
    if (assets.artwork_url) links.push('<a href="' + assets.artwork_url + '" style="color:#38BDF8;text-decoration:none;font-weight:bold;">🎨 Artwork DTF</a>');
    if (assets.video_url) links.push('<a href="' + assets.video_url + '" style="color:#34D399;text-decoration:none;font-weight:bold;">🎬 Video 9:16 MP4</a>');

    cardsHtml +=
      '<div style="background:#18181B;border:1px solid #27272A;border-radius:16px;padding:20px;margin-bottom:20px;">' +
      '  <div style="margin-bottom:8px;">' +
      '    <span style="background:#FACC15;color:#111;font-size:11px;font-weight:800;padding:4px 10px;border-radius:99px;margin-right:8px;">DROP #' + (d.slot || 1) + '</span>' +
      '    <span style="background:' + badgeBg + ';color:' + badgeTxt + ';font-size:11px;font-weight:700;padding:4px 10px;border-radius:99px;">' + badgeLabel + '</span>' +
      '  </div>' +
      '  <h2 style="margin:8px 0 4px;color:#FAFAFA;font-size:20px;">' + _esc(d.design_title) + '</h2>' +
      '  <div style="color:#A1A1AA;font-size:13px;margin-bottom:10px;">' + _esc(d.category) + ' • Tren: <strong style="color:#E4E4E7;">' + _esc(d.trend_topic) + '</strong> (' + _esc(d.design_style) + ')</div>' +
      imgBlock +
      '  <p style="color:#D4D4D8;font-size:13px;line-height:1.5;margin:10px 0;"><strong>Kenapa potensial laku:</strong> ' + _esc(d.why_it_sells) + '</p>' +
      '  <p style="color:#FDE68A;font-size:12px;line-height:1.4;margin:8px 0;background:#27272A;padding:10px;border-radius:8px;"><strong>Catatan IP/Marketplace:</strong> ' + _esc(d.ip_risk_note) + '</p>' +
      '  <div style="background:#09090B;border-radius:10px;padding:12px;margin:12px 0;font-size:12px;color:#E4E4E7;">' +
      '    <div style="margin-bottom:6px;"><strong style="color:#38BDF8;">SEO Utama:</strong> ' + _esc(copy.seo_title_main || '') + '</div>' +
      '    <div><strong style="color:#34D399;">SEO Aman HAKI:</strong> ' + _esc(copy.seo_title_safe || '') + '</div>' +
      '  </div>' +
      '  <div style="margin-top:12px;font-size:13px;">' + links.join(' &nbsp;|&nbsp; ') + '</div>' +
      '</div>';
  });

  const ctaBtn = dashboardUrl
    ? '<div style="text-align:center;margin:24px 0;"><a href="' + dashboardUrl + '" style="background:#FACC15;color:#09090B;text-decoration:none;font-weight:800;padding:14px 28px;border-radius:12px;display:inline-block;font-size:14px;">🚀 Buka Studio Dashboard (Approve & Copy Aset)</a></div>'
    : '';

  const htmlBody =
    '<div style="background:#09090B;padding:24px 14px;font-family:Inter,Segoe UI,Arial,sans-serif;color:#FAFAFA;">' +
    '  <div style="max-width:600px;margin:0 auto;">' +
    '    <div style="padding:18px 20px;background:linear-gradient(135deg,#18181B,#27272A);border-radius:16px;border:1px solid #3F3F46;margin-bottom:20px;">' +
    '      <div style="color:#FACC15;font-size:12px;font-weight:800;letter-spacing:1.2px;">' + _esc(brand.toUpperCase()) + ' • 4-AGENT AUTO STUDIO</div>' +
    '      <h1 style="margin:6px 0 8px;font-size:22px;color:#FFFFFF;">Daily Trend Drop — ' + _esc(dateStr) + '</h1>' +
    '      <p style="margin:0;color:#D4D4D8;font-size:13px;line-height:1.5;">' + _esc(summary) + '</p>' +
    '    </div>' +
    cardsHtml +
    ctaBtn +
    '    <div style="text-align:center;color:#71717A;font-size:11px;margin-top:20px;">Dikirim otomatis jam 07:00 WIB oleh 4-Agent Apparel Studio (Desainer • Copywriter • Photo Editor • Video Editor)</div>' +
    '  </div>' +
    '</div>';

  MailApp.sendEmail({
    to: recipient,
    subject: subject,
    htmlBody: htmlBody,
    body: 'Daily Trend Drop ' + dateStr + ' — ' + summary + (dashboardUrl ? '\nDashboard: ' + dashboardUrl : ''),
  });

  return { ok: true, sent_to: recipient, subject: subject };
}

/* ==================== READ HELPERS ==================== */

function _listDrops(limit, filterDate) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getSheetByName(SHEET_DROPS);
  if (!sheet || sheet.getLastRow() <= 1) {
    return { ok: true, drops: [], trend_summary: '', settings: _readSettings() };
  }

  const data = sheet.getDataRange().getValues();
  const headers = data[0];
  const items = [];

  for (let i = data.length - 1; i >= 1; i--) {
    const row = data[i];
    const obj = {};
    for (let c = 0; c < headers.length; c++) {
      obj[headers[c]] = row[c];
    }
    const rowDate = obj.Date instanceof Date
      ? Utilities.formatDate(obj.Date, 'Asia/Jakarta', 'yyyy-MM-dd')
      : String(obj.Date || '');
    obj.Date = rowDate;

    if (filterDate && rowDate !== filterDate) continue;

    let captions = {};
    let script = [];
    try { captions = JSON.parse(obj.Captions_JSON || '{}'); } catch (e) {}
    try { script = JSON.parse(obj.Video_Script_JSON || '[]'); } catch (e) {}

    items.push({
      date: rowDate,
      created_wib: String(obj.Created_WIB || ''),
      drop_id: String(obj.Drop_ID || ''),
      slot: Number(obj.Slot || 1),
      category: String(obj.Category || ''),
      trend_topic: String(obj.Trend_Topic || ''),
      trend_source: String(obj.Trend_Source || ''),
      why_it_sells: String(obj.Why_It_Sells || ''),
      design_title: String(obj.Design_Title || ''),
      design_style: String(obj.Design_Style || ''),
      shirt_color: String(obj.Shirt_Color || 'black'),
      ip_risk_level: String(obj.IP_Risk_Level || 'AMAN'),
      ip_risk_note: String(obj.IP_Risk_Note || ''),
      image_engine: String(obj.Image_Engine || ''),
      status: String(obj.Status || 'NEW'),
      notes: String(obj.Notes || ''),
      updated_at: String(obj.Updated_At || ''),
      copy: {
        seo_title_main: String(obj.SEO_Title_Main || ''),
        seo_title_safe: String(obj.SEO_Title_Safe || ''),
        marketplace_description: String(obj.Description || ''),
        captions: captions,
        hashtags: String(obj.Hashtags || ''),
        video_script_15s: script,
        veo_grok_video_prompt: String(obj.Veo_Grok_Prompt || ''),
      },
      assets: {
        artwork_url: String(obj.Artwork_URL || ''),
        artwork_thumb: String(obj.Artwork_Thumb || ''),
        studio_url: String(obj.Studio_URL || ''),
        studio_thumb: String(obj.Studio_Thumb || ''),
        catalog_url: String(obj.Catalog_URL || ''),
        catalog_thumb: String(obj.Catalog_Thumb || ''),
        detail_url: String(obj.Detail_URL || ''),
        detail_thumb: String(obj.Detail_Thumb || ''),
        video_url: String(obj.Video_URL || ''),
        folder_url: String(obj.Folder_URL || ''),
      },
    });

    if (items.length >= limit) break;
  }

  // Latest trend summary
  let latestSummary = '';
  const tSheet = ss.getSheetByName(SHEET_TRENDS);
  if (tSheet && tSheet.getLastRow() > 1) {
    latestSummary = String(tSheet.getRange(tSheet.getLastRow(), 3).getValue() || '');
  }

  return {
    ok: true,
    drops: items,
    trend_summary: latestSummary,
    settings: _readSettings(),
  };
}

function _readSettings() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getSheetByName(SHEET_SETTINGS);
  const out = {};
  if (!sheet || sheet.getLastRow() <= 1) return out;
  const rows = sheet.getDataRange().getValues();
  for (let i = 1; i < rows.length; i++) {
    const k = String(rows[i][0] || '').trim();
    if (k) out[k] = String(rows[i][1] || '');
  }
  return out;
}

function _getOrCreateFolder(parent, name) {
  const iter = parent.getFoldersByName(name);
  if (iter.hasNext()) return iter.next();
  return parent.createFolder(name);
}

function _nowWib() {
  return Utilities.formatDate(new Date(), 'Asia/Jakarta', 'yyyy-MM-dd HH:mm') + ' WIB';
}

function _esc(str) {
  return String(str || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function _jsonOut(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}
