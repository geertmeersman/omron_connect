const OMRON_I18N = {
  nl: {
    blood_pressure: 'Bloeddruk',
    systolic: 'Systolisch',
    diastolic: 'Diastolisch',
    pulse: 'Hartslag',
    last_measurement: 'Laatste meting',
    history: 'Historiek',
    no_data: 'Geen gegevens beschikbaar.',
    choose_device: 'Kies een apparaat in de editor.',
    afib: 'AFib',
    irregular: 'Onregelmatig',
    measurements: 'metingen',
    choose_device_label: '— Kies een apparaat —',
    show_label: 'Tonen',
    show_history: 'Historiek tabel',
    show_chart: 'Grafiek',
    device: 'Apparaat',
    export_csv: 'Exporteer CSV',
    cat_optimal: 'Optimaal',
    cat_normal: 'Normaal',
    cat_high_normal: 'Hoog normaal',
    cat_grade1: 'Graad 1',
    cat_grade2: 'Graad 2',
    cat_grade3: 'Graad 3',
  },
  en: {
    blood_pressure: 'Blood Pressure',
    systolic: 'Systolic',
    diastolic: 'Diastolic',
    pulse: 'Pulse',
    last_measurement: 'Last measurement',
    history: 'History',
    no_data: 'No data available.',
    choose_device: 'Choose a device in the editor.',
    afib: 'AFib',
    irregular: 'Irregular',
    measurements: 'measurements',
    choose_device_label: '— Choose a device —',
    show_label: 'Show',
    show_history: 'History table',
    show_chart: 'Chart',
    device: 'Device',
    export_csv: 'Export CSV',
    cat_optimal: 'Optimal',
    cat_normal: 'Normal',
    cat_high_normal: 'High normal',
    cat_grade1: 'Grade 1',
    cat_grade2: 'Grade 2',
    cat_grade3: 'Grade 3',
  },
  fr: {
    blood_pressure: 'Tension artérielle',
    systolic: 'Systolique',
    diastolic: 'Diastolique',
    pulse: 'Pouls',
    last_measurement: 'Dernière mesure',
    history: 'Historique',
    no_data: 'Aucune donnée disponible.',
    choose_device: 'Choisissez un appareil dans l\'éditeur.',
    afib: 'FAib',
    irregular: 'Irrégulier',
    measurements: 'mesures',
    choose_device_label: '— Choisir un appareil —',
    show_label: 'Afficher',
    show_history: 'Tableau historique',
    show_chart: 'Graphique',
    device: 'Appareil',
    export_csv: 'Exporter CSV',
    cat_optimal: 'Optimal',
    cat_normal: 'Normal',
    cat_high_normal: 'Normal élevé',
    cat_grade1: 'Grade 1',
    cat_grade2: 'Grade 2',
    cat_grade3: 'Grade 3',
  },
  de: {
    blood_pressure: 'Blutdruck',
    systolic: 'Systolisch',
    diastolic: 'Diastolisch',
    pulse: 'Puls',
    last_measurement: 'Letzte Messung',
    history: 'Verlauf',
    no_data: 'Keine Daten verfügbar.',
    choose_device: 'Wählen Sie ein Gerät im Editor.',
    afib: 'VHF',
    irregular: 'Unregelmäßig',
    measurements: 'Messungen',
    choose_device_label: '— Gerät auswählen —',
    show_label: 'Anzeigen',
    show_history: 'Verlaufstabelle',
    show_chart: 'Diagramm',
    device: 'Gerät',
    export_csv: 'CSV exportieren',
    cat_optimal: 'Optimal',
    cat_normal: 'Normal',
    cat_high_normal: 'Hoch normal',
    cat_grade1: 'Grad 1',
    cat_grade2: 'Grad 2',
    cat_grade3: 'Grad 3',
  },
};

function _esc(str) {
  return String(str ?? '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#39;');
}

function _t(hass, key) {
  const lang = (hass?.locale?.language || 'en').slice(0, 2).toLowerCase();
  return (OMRON_I18N[lang] || OMRON_I18N.en)[key] || OMRON_I18N.en[key] || key;
}

function _bpCategory(hass, sys, dia) {
  const t = k => _t(hass, k);
  if (sys < 120 && dia < 80)  return { label: t('cat_optimal'),     color: '#1b7a3e', bg: '#d4edda' };
  if (sys < 130 && dia < 85)  return { label: t('cat_normal'),      color: '#2d6a2d', bg: '#e2f0e2' };
  if (sys < 140 && dia < 90)  return { label: t('cat_high_normal'), color: '#7a5000', bg: '#fff3cd' };
  if (sys < 160 && dia < 100) return { label: t('cat_grade1'),      color: '#7a3300', bg: '#ffe5cc' };
  if (sys < 180 && dia < 110) return { label: t('cat_grade2'),      color: '#7a0000', bg: '#ffd6d6' };
  return                              { label: t('cat_grade3'),      color: '#ffffff', bg: '#b71c1c' };
}

function _formatDate(hass, iso) {
  if (!iso) return '';
  const lang = hass?.locale?.language || 'nl-BE';
  const d = new Date(iso);
  return d.toLocaleDateString(lang, { day: '2-digit', month: '2-digit', year: '2-digit' })
    + ' ' + d.toLocaleTimeString(lang, { hour: '2-digit', minute: '2-digit' });
}

function _sparkline(history, field, color, width = 200, height = 40) {
  if (!history || history.length < 2) return '';
  const vals = history.map(r => r[field]).filter(v => v != null);
  if (vals.length < 2) return '';
  const min = Math.min(...vals) - 5;
  const max = Math.max(...vals) + 5;
  const pts = vals.map((v, i) => {
    const x = (i / (vals.length - 1)) * width;
    const y = height - ((v - min) / (max - min)) * height;
    return `${x.toFixed(1)},${y.toFixed(1)}`;
  }).join(' ');
  return `<polyline points="${pts}" fill="none" stroke="${color}" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round"/>`;
}

class OmronBpCard extends HTMLElement {
  set hass(hass) {
    const old = this._hass;
    this._hass = hass;
    if (!old || this._hasChanged(old, hass)) this._render();
  }

  setConfig(config) {
    this._config = config;
    this._render();
  }

  _entities() {
    const deviceId = this._config?.device_id;
    if (!deviceId || !this._hass?.entities) return {};
    const result = {};
    for (const [entityId, entity] of Object.entries(this._hass.entities)) {
      if (entity.platform !== 'omron_connect') continue;
      if (entity.device_id !== deviceId) continue;
      const tk = entity.translation_key;
      if (tk === 'bp_systolic') result.systolic = entityId;
      else if (tk === 'bp_diastolic') result.diastolic = entityId;
      else if (tk === 'bp_pulse') result.pulse = entityId;
      else if (tk === 'bp_last_measurement') result.last = entityId;
      else if (tk === 'refresh') result.refresh = entityId;
    }
    return result;
  }

  _hasChanged(old, hass) {
    const e = this._entities();
    return [e.systolic, e.diastolic, e.pulse, e.last]
      .some(id => id && old.states[id] !== hass.states[id]);
  }

  _pressRefresh(entityId) {
    this._hass.callService('button', 'press', { entity_id: entityId });
  }

  _exportCsv(history) {
    if (!history || history.length === 0) return;
    const headers = ['date', 'systolic', 'diastolic', 'pulse', 'afib'];
    const rows = history.map(r => [
      r.date ?? '',
      r.systolic ?? '',
      r.diastolic ?? '',
      r.pulse ?? '',
      r.afib ?? 0,
    ].map(v => `"${String(v).replace(/"/g, '""')}"`).join(','));

    const csv = [headers.join(','), ...rows].join('\n');
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `omron_bp_history_${new Date().toISOString().slice(0, 10)}.csv`;
    a.click();
    URL.revokeObjectURL(url);
  }

  _s(id) { return id ? (this._hass.states[id]?.state ?? null) : null; }
  _a(id, attr) { return id ? (this._hass.states[id]?.attributes?.[attr] ?? null) : null; }

  _moreInfo(id) {
    if (!id) return;
    this.dispatchEvent(new CustomEvent('hass-more-info', { detail: { entityId: id }, bubbles: true, composed: true }));
  }

  _render() {
    if (!this._hass || !this._config) return;
    const t = k => _t(this._hass, k);
    const e = this._entities();
    const show = {
      history: this._config.show_history !== false,
      chart:   this._config.show_chart   !== false,
    };

    const sys  = parseFloat(this._s(e.systolic));
    const dia  = parseFloat(this._s(e.diastolic));
    const puls = parseFloat(this._s(e.pulse));
    const lastDate = this._a(e.systolic, 'measurement_date');
    const history  = this._a(e.systolic, 'history') || [];
    const afib     = this._a(e.systolic, 'afib_detection');
    const irregular = this._a(e.systolic, 'irregular_hb');

    if (!this._config?.device_id) {
      this.innerHTML = `<ha-card><div style="padding:16px;color:var(--secondary-text-color);">${t('choose_device')}</div></ha-card>`;
      return;
    }
    if (!e.systolic) {
      this.innerHTML = `<ha-card><div style="padding:16px;color:var(--secondary-text-color);">${t('no_data')}</div></ha-card>`;
      return;
    }

    const cat = (!isNaN(sys) && !isNaN(dia)) ? _bpCategory(this._hass, sys, dia) : null;

    const svgWidth = 260, svgHeight = 44;
    const chartHtml = show.chart && history.length >= 2 ? `
      <div class="chart-wrap">
        <svg viewBox="0 0 ${svgWidth} ${svgHeight}" preserveAspectRatio="none" style="width:100%;height:${svgHeight}px;">
          ${_sparkline(history, 'systolic',  '#e05c6a', svgWidth, svgHeight)}
          ${_sparkline(history, 'diastolic', '#4a90d9', svgWidth, svgHeight)}
          ${_sparkline(history, 'pulse',     '#4caf50', svgWidth, svgHeight)}
        </svg>
        <div class="chart-legend">
          <span><span class="dot" style="background:#e05c6a;"></span>${t('systolic')}</span>
          <span><span class="dot" style="background:#4a90d9;"></span>${t('diastolic')}</span>
          <span><span class="dot" style="background:#4caf50;"></span>${t('pulse')}</span>
        </div>
      </div>` : '';

    const historyRows = show.history && history.length > 0
      ? history.slice(0, 10).map(r => {
          const c = _bpCategory(this._hass, r.systolic, r.diastolic);
          const afibIcon = r.afib ? `<ha-icon icon="mdi:heart-flash" style="--mdc-icon-size:13px;color:#e05c6a;" title="${t('afib')}"></ha-icon>` : '';
          return `<tr>
            <td>${_esc(_formatDate(this._hass, r.date))}</td>
            <td style="color:#e05c6a;font-weight:600;">${_esc(r.systolic)}</td>
            <td style="color:#4a90d9;font-weight:600;">${_esc(r.diastolic)}</td>
            <td style="color:#4caf50;">${_esc(r.pulse)}</td>
            <td><span class="cat-badge" style="background:${c.bg};color:${c.color};">${_esc(c.label)}</span>${afibIcon}</td>
          </tr>`;
        }).join('')
      : `<tr><td colspan="5" style="color:var(--secondary-text-color);text-align:center;">${t('no_data')}</td></tr>`;

    this.innerHTML = `
      <ha-card>
        <style>
          ha-card { overflow: hidden; border-radius: var(--ha-card-border-radius, 12px); }
          .header {
            display: flex; align-items: center; gap: 12px;
            padding: 12px 14px; border-bottom: 1px solid var(--divider-color);
            cursor: pointer;
          }
          .header:hover { filter: brightness(1.05); }
          .header-icon {
            width: 42px; height: 42px; border-radius: 50%; flex-shrink: 0;
            background: rgba(224,92,106,0.12);
            display: flex; align-items: center; justify-content: center;
          }
          .header-text { flex: 1; }
          .header-name { font-size: 1em; font-weight: 700; }
          .header-sub { font-size: 0.78em; color: var(--secondary-text-color); }
          .cat-pill {
            font-size: 0.7em; font-weight: 700; padding: 3px 9px; border-radius: 10px;
            background: ${cat ? cat.bg : 'var(--secondary-background-color)'};
            color: ${cat ? cat.color : 'var(--secondary-text-color)'};
            white-space: nowrap;
          }
          .values {
            display: flex; justify-content: space-around; align-items: center;
            padding: 14px 10px; border-bottom: 1px solid var(--divider-color);
          }
          .val-block { text-align: center; cursor: pointer; flex: 1; }
          .val-block:hover { opacity: 0.8; }
          .val-num { font-size: 2em; font-weight: 700; line-height: 1; }
          .val-unit { font-size: 0.7em; color: var(--secondary-text-color); margin-top: 2px; }
          .val-label { font-size: 0.72em; color: var(--secondary-text-color); margin-top: 4px; }
          .val-divider { width: 1px; height: 48px; background: var(--divider-color); }
          .badges {
            display: flex; gap: 8px; padding: 6px 14px;
            border-bottom: 1px solid var(--divider-color); flex-wrap: wrap;
          }
          .badge {
            display: flex; align-items: center; gap: 4px;
            font-size: 0.75em; padding: 2px 8px; border-radius: 8px;
            background: var(--secondary-background-color);
            color: var(--secondary-text-color);
          }
          .badge ha-icon { --mdc-icon-size: 13px; }
          .chart-wrap { padding: 8px 14px 4px; border-bottom: 1px solid var(--divider-color); }
          .chart-legend {
            display: flex; gap: 12px; justify-content: center;
            font-size: 0.72em; color: var(--secondary-text-color); margin-top: 4px;
          }
          .chart-legend span { display: flex; align-items: center; gap: 4px; }
          .dot { width: 8px; height: 8px; border-radius: 50%; display: inline-block; }
          .section { padding: 8px 14px; }
          .section-title {
            font-size: 0.72em; font-weight: 700; color: var(--secondary-text-color);
            text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 6px;
          }
          table { width: 100%; border-collapse: collapse; font-size: 0.8em; }
          th { color: var(--secondary-text-color); font-weight: 600; text-align: left; padding: 2px 4px; font-size: 0.9em; }
          td { padding: 4px 4px; border-bottom: 1px solid var(--divider-color); vertical-align: middle; }
          tr:last-child td { border-bottom: none; }
          .cat-badge { font-size: 0.8em; padding: 1px 5px; border-radius: 6px; white-space: nowrap; }
        </style>

        <div class="header" id="hdr">
          <div class="header-icon">
            <ha-icon icon="mdi:heart-pulse" style="--mdc-icon-size:24px;color:#e05c6a;"></ha-icon>
          </div>
          <div class="header-text">
            <div class="header-name">${t('blood_pressure')}</div>
            <div class="header-sub">${lastDate ? _formatDate(this._hass, lastDate) : ''} · ${history.length} ${t('measurements')}</div>
          </div>
          ${cat ? `<div class="cat-pill">${_esc(cat.label)}</div>` : ''}
          ${history.length > 0 ? `<button id="btn-export" title="${_esc(t('export_csv'))}" style="background:none;border:none;cursor:pointer;padding:4px;color:var(--secondary-text-color);display:flex;align-items:center;"><ha-icon icon="mdi:download" style="--mdc-icon-size:20px;"></ha-icon></button>` : ''}
          ${e.refresh ? `<button id="btn-refresh" title="Refresh" style="background:none;border:none;cursor:pointer;padding:4px;color:var(--secondary-text-color);display:flex;align-items:center;"><ha-icon icon="mdi:refresh" style="--mdc-icon-size:20px;"></ha-icon></button>` : ''}
        </div>

        <div class="values">
          <div class="val-block" id="v-sys">
            <div class="val-num" style="color:#e05c6a;">${isNaN(sys) ? '—' : sys}</div>
            <div class="val-unit">mmHg</div>
            <div class="val-label">${t('systolic')}</div>
          </div>
          <div class="val-divider"></div>
          <div class="val-block" id="v-dia">
            <div class="val-num" style="color:#4a90d9;">${isNaN(dia) ? '—' : dia}</div>
            <div class="val-unit">mmHg</div>
            <div class="val-label">${t('diastolic')}</div>
          </div>
          <div class="val-divider"></div>
          <div class="val-block" id="v-puls">
            <div class="val-num" style="color:#4caf50;">${isNaN(puls) ? '—' : puls}</div>
            <div class="val-unit">bpm</div>
            <div class="val-label">${t('pulse')}</div>
          </div>
        </div>

        ${(afib || irregular) ? `
        <div class="badges">
          ${afib ? `<div class="badge" style="background:rgba(224,92,106,0.12);color:#e05c6a;"><ha-icon icon="mdi:heart-flash"></ha-icon>${t('afib')}</div>` : ''}
          ${irregular ? `<div class="badge" style="background:rgba(255,152,0,0.12);color:#ff9800;"><ha-icon icon="mdi:heart-broken"></ha-icon>${t('irregular')}</div>` : ''}
        </div>` : ''}

        ${chartHtml}

        ${show.history ? `
        <div class="section">
          <div class="section-title">${t('history')}</div>
          <table>
            <thead><tr>
              <th>Datum</th>
              <th style="color:#e05c6a;">Sys</th>
              <th style="color:#4a90d9;">Dia</th>
              <th style="color:#4caf50;">Puls</th>
              <th></th>
            </tr></thead>
            <tbody>${historyRows}</tbody>
          </table>
        </div>` : ''}
      </ha-card>
    `;

    this.querySelector('#btn-export')?.addEventListener('click', ev => { ev.stopPropagation(); this._exportCsv(history); });
    this.querySelector('#btn-refresh')?.addEventListener('click', ev => { ev.stopPropagation(); this._pressRefresh(e.refresh); });
    this.querySelector('#hdr')?.addEventListener('click', () => this._moreInfo(e.last));
    this.querySelector('#v-sys')?.addEventListener('click', () => this._moreInfo(e.systolic));
    this.querySelector('#v-dia')?.addEventListener('click', () => this._moreInfo(e.diastolic));
    this.querySelector('#v-puls')?.addEventListener('click', () => this._moreInfo(e.pulse));
  }

  getCardSize() { return 6; }
  static getConfigElement() { return document.createElement('omron-connect-bp-card-editor'); }
  static getStubConfig() { return { device_id: '' }; }
}

customElements.define('omron-connect-bp-card', OmronBpCard);

// -------------------------------------------------------
// Editor
// -------------------------------------------------------
class OmronBpCardEditor extends HTMLElement {
  set hass(hass) {
    this._hass = hass;
    if (!this.shadowRoot?.querySelector('select')) this._render();
  }

  setConfig(config) {
    this._config = { ...config };
    if (this._hass) this._render();
  }

  _omronDevices() {
    if (!this._hass?.entities || !this._hass?.devices) return [];
    const deviceIds = new Set();
    for (const entity of Object.values(this._hass.entities)) {
      if (entity.platform === 'omron_connect' && entity.device_id) {
        deviceIds.add(entity.device_id);
      }
    }
    return [...deviceIds].map(id => ({
      id,
      name: this._hass.devices[id]?.name_by_user || this._hass.devices[id]?.name || id,
    })).sort((a, b) => a.name.localeCompare(b.name));
  }

  _fireChanged(config) {
    this.dispatchEvent(new CustomEvent('config-changed', {
      detail: { config: { type: 'custom:omron-connect-bp-card', ...config } },
      bubbles: true, composed: true,
    }));
  }

  _render() {
    if (!this._hass) return;
    if (!this.shadowRoot) this.attachShadow({ mode: 'open' });
    const t = k => _t(this._hass, k);
    const cfg = this._config || {};
    const deviceId = cfg.device_id || '';
    const devices = this._omronDevices();
    const checks = [
      { key: 'show_chart',   label: t('show_chart') },
      { key: 'show_history', label: t('show_history') },
    ];
    this.shadowRoot.innerHTML = `
      <style>
        .editor { padding: 16px; display: flex; flex-direction: column; gap: 12px; }
        label { font-size: 0.85em; color: var(--secondary-text-color); display: block; margin-bottom: 4px; }
        select {
          width: 100%; padding: 8px; border-radius: 4px;
          border: 1px solid var(--divider-color);
          background: var(--card-background-color);
          color: var(--primary-text-color);
          font-size: 1em;
        }
        .toggles { display: flex; flex-direction: column; gap: 6px; }
        .toggle-row { display: flex; align-items: center; gap: 8px; font-size: 0.9em; cursor: pointer; }
        .toggle-row input { cursor: pointer; }
      </style>
      <div class="editor">
        <div>
          <label>${t('device')}</label>
          <select id="device-select">
            <option value="">${t('choose_device_label')}</option>
            ${devices.map(d => `<option value="${_esc(d.id)}" ${d.id === deviceId ? 'selected' : ''}>${_esc(d.name)}</option>`).join('')}
          </select>
        </div>
        <div>
          <label>${t('show_label')}</label>
          <div class="toggles">
            ${checks.map(c => `
            <label class="toggle-row">
              <input type="checkbox" id="${c.key}" ${cfg[c.key] !== false ? 'checked' : ''}>
              ${c.label}
            </label>`).join('')}
          </div>
        </div>
      </div>
    `;
    this.shadowRoot.querySelector('#device-select')?.addEventListener('change', e => {
      this._config = { ...this._config, device_id: e.target.value };
      this._fireChanged(this._config);
    });
    checks.forEach(({ key }) => {
      this.shadowRoot.querySelector(`#${key}`)?.addEventListener('change', e => {
        this._config = { ...this._config, [key]: e.target.checked };
        this._fireChanged(this._config);
      });
    });
  }
}

customElements.define('omron-connect-bp-card-editor', OmronBpCardEditor);

window.customCards = window.customCards || [];
if (!window.customCards.find(c => c.type === 'omron-connect-bp-card')) {
  window.customCards.push({
    type: 'omron-connect-bp-card',
    name: 'Omron Blood Pressure Card',
    description: 'Shows blood pressure, pulse and history from your Omron device.',
  });
}
