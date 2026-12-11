'use strict';

const themeKey = 'warehouse-theme';
const themeIcons = {system: 'device', light: 'sun', dark: 'moon'};

function savedTheme() {
  try {
    const theme = localStorage.getItem(themeKey);
    return Object.hasOwn(themeIcons, theme) ? theme : 'system';
  } catch {
    return 'system';
  }
}

document.documentElement.dataset.theme = savedTheme();

// Собственный набор иконок: сетка 24×24, линия 1.8, скруглённые концы.
const iconPaths = {
  warehouse: 'M3.5 20.5V9.6L12 4.5l8.5 5.1v10.9M7.5 20.5v-7h9v7M7.5 17h9',
  dashboard: 'M4 5.5A1.5 1.5 0 0 1 5.5 4h3A1.5 1.5 0 0 1 10 5.5v5A1.5 1.5 0 0 1 8.5 12h-3A1.5 1.5 0 0 1 4 10.5zM14 5.5A1.5 1.5 0 0 1 15.5 4h3A1.5 1.5 0 0 1 20 5.5v1A1.5 1.5 0 0 1 18.5 8h-3A1.5 1.5 0 0 1 14 6.5zM14 13.5a1.5 1.5 0 0 1 1.5-1.5h3a1.5 1.5 0 0 1 1.5 1.5v5a1.5 1.5 0 0 1-1.5 1.5h-3a1.5 1.5 0 0 1-1.5-1.5zM4 17.5A1.5 1.5 0 0 1 5.5 16h3a1.5 1.5 0 0 1 1.5 1.5v1A1.5 1.5 0 0 1 8.5 20h-3A1.5 1.5 0 0 1 4 18.5z',
  package: 'M12 3.2 19.8 7.5v9L12 20.8l-7.8-4.3v-9zM4.2 7.5 12 11.8l7.8-4.3M12 11.8v9M8.1 5.35l7.8 4.3',
  transfer: 'M4 8h15.5M16 4.5 19.5 8 16 11.5M20 16H4.5M8 12.5 4.5 16 8 19.5',
  chart: 'M4 4v15a1 1 0 0 0 1 1h15M8.5 16v-4M13 16V8M17.5 16v-6',
  calendar: 'M7.5 3v3.5M16.5 3v3.5M4 10h16M6 5h12a2 2 0 0 1 2 2v11a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2z',
  sun: 'M12 2.8v2M12 19.2v2M2.8 12h2M19.2 12h2M5.5 5.5l1.4 1.4M17.1 17.1l1.4 1.4M18.5 5.5l-1.4 1.4M6.9 17.1l-1.4 1.4M16 12a4 4 0 1 1-8 0 4 4 0 0 1 8 0z',
  moon: 'M19.5 14.6A7.8 7.8 0 0 1 9.4 4.5a7.8 7.8 0 1 0 10.1 10.1z',
  device: 'M5 5h14a1.5 1.5 0 0 1 1.5 1.5v8.5a1.5 1.5 0 0 1-1.5 1.5H5A1.5 1.5 0 0 1 3.5 15V6.5A1.5 1.5 0 0 1 5 5zM9 20.5h6M12 16.5v4',
  in: 'M12 3.5v10.5M7.5 9.5 12 14l4.5-4.5M4 15.5v2.5A2.5 2.5 0 0 0 6.5 20.5h11a2.5 2.5 0 0 0 2.5-2.5v-2.5',
  out: 'M12 14V3.5M7.5 8 12 3.5 16.5 8M4 15.5v2.5A2.5 2.5 0 0 0 6.5 20.5h11a2.5 2.5 0 0 0 2.5-2.5v-2.5',
  alert: 'M10.3 4.3a2 2 0 0 1 3.4 0l7.2 12.6a2 2 0 0 1-1.7 3H4.8a2 2 0 0 1-1.7-3zM12 9.5v4M12 16.6v.1',
  empty: 'M20.5 12a8.5 8.5 0 1 1-17 0 8.5 8.5 0 0 1 17 0zM8 12h8',
  right: 'M5 12h13.5M13.5 6.5 19 12l-5.5 5.5',
  history: 'M3.6 12a8.4 8.4 0 1 0 2.5-6M3.6 4v4h4M12 8v4.4l3 1.8',
  search: 'M16.2 16.2 20.5 20.5M18.2 10.6a7.6 7.6 0 1 1-15.2 0 7.6 7.6 0 0 1 15.2 0z',
  plus: 'M12 5v14M5 12h14',
  download: 'M12 4v10.5M7.5 10 12 14.5 16.5 10M5 19.5h14',
  list: 'M4 6h16M4 12h16M4 18h16M9.5 6v12',
  close: 'M6.5 6.5l11 11M17.5 6.5l-11 11',
  edit: 'M4 20l4.4-1 10.4-10.4a2.1 2.1 0 0 0-3-3L5.4 16 4 20zM14.3 7.1l2.6 2.6',
  database: 'M4.5 6.5c0-1.7 3.4-3 7.5-3s7.5 1.3 7.5 3-3.4 3-7.5 3-7.5-1.3-7.5-3zM4.5 6.5v11c0 1.7 3.4 3 7.5 3s7.5-1.3 7.5-3v-11M4.5 12c0 1.7 3.4 3 7.5 3s7.5-1.3 7.5-3',
};

function icon(name) {
  return `<svg class="icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="${iconPaths[name]}"/></svg>`;
}

const select = (selector, root = document) => root.querySelector(selector);
const selectAll = (selector, root = document) => Array.from(root.querySelectorAll(selector));
const formatNumber = new Intl.NumberFormat('ru-RU').format;
const escapeHtml = (value) => String(value).replace(/[&<>"']/g, (char) => ({
  '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
})[char]);
const labels = {
  overview: ['Обзор', 'Обзор склада', 'Текущие остатки и движение за последние 7 дней.'],
  inventory: ['Товары', 'Товары на складе', 'Каталог, поиск и контроль остатков.'],
  movements: ['Движение', 'Журнал движения', 'Поступления и списания по датам.'],
  reports: ['Отчёты', 'Аналитические отчёты', 'Движение и остатки на начало и конец периода.'],
};
const statuses = {normal: 'В норме', low: 'Низкий остаток', empty: 'Нет в наличии'};
const kinds = {in: 'Поступление', out: 'Списание'};
const current = { view: '', version: 0, movement: null, products: new Map(), editing: null, server: '', online: false, contact: null };

function keyDate(date) {
  const part = (number) => String(number).padStart(2, '0');
  return `${date.getFullYear()}-${part(date.getMonth() + 1)}-${part(date.getDate())}`;
}

function setDefaultPeriods() {
  const today = new Date();
  const first = new Date(today);
  first.setDate(today.getDate() - 6);
  for (const form of selectAll('#movement-filter, #report-filter')) {
    form.elements.start.value = keyDate(first);
    form.elements.end.value = keyDate(today);
  }
  const clock = select('#today');
  clock.dateTime = keyDate(today);
  const label = today.toLocaleDateString('ru-RU', {weekday: 'long', day: 'numeric', month: 'long'});
  clock.textContent = label.charAt(0).toUpperCase() + label.slice(1);
}

let noticeTimer;
function notice(text = '', error = false) {
  const message = select('#message');
  clearTimeout(noticeTimer);
  message.textContent = text;
  message.classList.toggle('error', error);
  message.hidden = !text;
  if (text && !error) noticeTimer = setTimeout(() => { message.hidden = true; }, 4000);
}

// Панель подключения в шапке: какая база, есть ли связь и когда данные пришли в последний раз.
const clockTime = (date, seconds = false) =>
  date.toLocaleTimeString('ru-RU', seconds ? {hour: '2-digit', minute: '2-digit', second: '2-digit'} : {hour: '2-digit', minute: '2-digit'});

function databaseStatus(online) {
  current.online = online;
  current.contact = new Date();
  if (!select('#db-status').classList.contains('busy')) showConnection();
}

function showConnection() {
  const card = select('#db-status');
  const {online, contact: now} = current;
  const server = current.server ? `${current.server}. ` : '';
  card.classList.toggle('online', online);
  card.classList.toggle('offline', !online);
  select('#db-state').textContent = online ? `подключено · ${clockTime(now)}` : 'нет связи';
  card.title = online
    ? `${server}Данные получены из базы в ${clockTime(now, true)}. Нажмите, чтобы обновить.`
    : 'База данных не отвечает. Нажмите, чтобы повторить попытку.';
}

async function loadStatus() {
  try {
    const {server, version, database} = await api('/api/status');
    current.server = `${server} ${version}, база «${database}»`;
    select('#db-name').textContent = `${server} · ${database}`;
  } catch { /* «нет связи» уже показано в панели */ }
}

function showFormError(form, text = '') {
  const error = select('.form-error', form);
  error.textContent = text;
  error.hidden = !text;
}

function query(path, params) {
  return `${path}?${new URLSearchParams(params)}`;
}

async function api(path, data, method = 'POST') {
  let response;
  try {
    response = await fetch(path, data ? {
      method, headers: {'Content-Type': 'application/json'}, body: JSON.stringify(data),
    } : {});
  } catch {
    databaseStatus(false);
    throw new Error('Нет связи с сервером. Проверьте подключение и повторите попытку.');
  }
  databaseStatus(response.status !== 503);
  if (!(response.headers.get('Content-Type') || '').includes('application/json')) {
    throw new Error('Не удалось получить данные от сервера.');
  }
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || 'Не удалось выполнить операцию.');
  return result;
}

function table(target, columns, rows, empty, footer = null) {
  if (!rows.length && !footer) {
    target.innerHTML = `<p class="empty-state">${escapeHtml(empty)}</p>`;
    return;
  }
  const line = (cells, tag) => `<tr>${cells.map((cell) => {
    const {html, className = ''} = typeof cell === 'string' ? {html: cell} : cell;
    return `<${tag}${tag === 'th' ? ' scope="col"' : ''} class="${className}">${html}</${tag}>`;
  }).join('')}</tr>`;
  const totals = footer ? `<tfoot>${line(footer, 'td')}</tfoot>` : '';
  target.innerHTML = `<table><thead>${line(columns, 'th')}</thead><tbody>${rows.map((row) => line(row, 'td')).join('')}</tbody>${totals}</table>`;
}

function metricCards(target, metrics) {
  target.innerHTML = metrics.map(([name, value, mark, tone]) => `
    <article class="stat ${tone && value ? tone : ''}"><div class="stat-title">${icon(mark)}${name}</div>
    <strong>${formatNumber(value)}</strong></article>`).join('');
}

function badge(label, tone) {
  return `<span class="badge ${tone}">${label}</span>`;
}

const numberColumn = (html) => ({html, className: 'numeric'});
const numberCell = (number) => numberColumn(formatNumber(number));
const skuCell = (sku) => ({html: escapeHtml(sku), className: 'sku nowrap'});

function shortDate(date) {
  return `${date.slice(8, 10)}.${date.slice(5, 7)}`;
}

function renderChart(target, days) {
  if (!days.some((day) => day.received || day.written_off)) {
    target.innerHTML = '<p class="empty-state">За выбранный период операций нет.</p>';
    return;
  }
  const size = Math.ceil(days.length / 14);
  const groups = [];
  for (let offset = 0; offset < days.length; offset += size) {
    const bucket = days.slice(offset, offset + size);
    groups.push({
      label: shortDate(bucket[0].day),
      range: size === 1 || bucket.length === 1 ? shortDate(bucket[0].day) : `${shortDate(bucket[0].day)}–${shortDate(bucket.at(-1).day)}`,
      received: bucket.reduce((sum, day) => sum + day.received, 0),
      writtenOff: bucket.reduce((sum, day) => sum + day.written_off, 0),
    });
  }
  const peak = Math.max(...groups.flatMap((day) => [day.received, day.writtenOff]));
  const magnitude = 10 ** Math.floor(Math.log10(Math.max(1, peak / 4)));
  const step = [1, 2, 2.5, 5, 10].map(n => n * magnitude).find(n => n >= peak / 4);
  const top = Math.ceil(step) * 4;
  const bar = (qty) => `<i aria-hidden="true" style="--height:${100 * qty / top}%"></i>`;
  const keys = groups.map((group) => `<span>${group.label}</span>`).join('');
  const bars = groups.map((group) => {
    const label = `${group.range}. Поступило ${formatNumber(group.received)} шт., списано ${formatNumber(group.writtenOff)} шт.`;
    return `<div class="bar-group" role="img" aria-label="${label}" title="${label}">${bar(group.received)}${bar(group.writtenOff)}</div>`;
  }).join('');
  const axis = [4, 3, 2, 1, 0].map((tick) => `<span>${formatNumber(top * tick / 4)}</span>`).join('');
  target.innerHTML = `<div class="legend"><span><i></i>Поступление</span><span><i></i>Списание</span>${size > 1 ? `<span>Группы по ${size} дн.</span>` : ''}</div>
    <div class="plot-scroll"><div class="plot" style="--columns:${groups.length};min-width:${42 + groups.length * 29}px">
      <div class="axis" aria-hidden="true">${axis}</div><div class="bars">${bars}</div><div class="plot-dates" aria-hidden="true">${keys}</div>
    </div></div>`;
}

// Тип операции показан прямо в количестве: ↓ +24 — пришло на склад, ↑ −10 — ушло со склада.
function quantityTag(kind, quantity) {
  const [arrow, sign] = kind === 'in' ? ['↓', '+'] : ['↑', '−'];
  return `<span class="qty ${kind}"><span aria-hidden="true">${arrow}</span>${sign}${formatNumber(quantity)}</span>`;
}

function renderMovements(target, items, withNote) {
  const columns = ['Дата и время', 'Товар'];
  if (withNote) columns.push('Комментарий');
  columns.push(numberColumn('Кол-во, шт.'));
  const rows = items.map((item) => {
    const formattedDate = `${shortDate(item.recorded_at)}.${item.recorded_at.slice(0, 4)}, ${item.recorded_at.slice(11, 16)}`;
    const cells = [
      {html: formattedDate, className: 'nowrap muted-cell'},
      `<strong>${escapeHtml(item.name)}</strong> <small class="sku">${escapeHtml(item.sku)} · ${kinds[item.kind].toLowerCase()}</small>`,
    ];
    if (withNote) cells.push({html: escapeHtml(item.note || '—'), className: 'note-cell'});
    cells.push(numberColumn(quantityTag(item.kind, item.quantity)));
    return cells;
  });
  table(target, columns, rows, 'За выбранный период операций нет.');
}

function renderCategories(products) {
  const names = [...new Set(products.map((item) => item.category))].sort((a, b) => a.localeCompare(b, 'ru'));
  select('#categories').innerHTML = names.map((name) => `<option value="${escapeHtml(name)}"></option>`).join('');
}

function renderOverview(inventory, report, movements) {
  const {summary, products} = inventory;
  metricCards(select('#overview-stats'), [
    ['Товарных позиций', summary.products, 'package', ''],
    ['Единиц на складе', summary.units, 'warehouse', ''],
    ['Низкий остаток', summary.low, 'alert', 'warn'],
    ['Нет в наличии', summary.empty, 'empty', 'danger'],
  ]);
  select('#chart-summary').innerHTML = `${shortDate(report.start)} — ${shortDate(report.end)} · <b class="tone-in">+${formatNumber(report.summary.received)}</b> / <b class="tone-out">−${formatNumber(report.summary.written_off)}</b> шт.`;
  renderChart(select('#overview-chart'), report.days);
  renderCategories(products);
  const attention = products.filter((product) => product.status !== 'normal').sort((a, b) => a.stock - b.stock);
  const panel = select('#low-stock');
  if (!attention.length) {
    panel.innerHTML = `<p class="empty-state">${products.length ? 'Все остатки выше минимума.' : 'Добавьте первый товар, чтобы отслеживать остатки.'}</p>`;
  } else {
    const records = attention.slice(0, 4).map((product) => {
      const share = product.minimum ? Math.min(100, Math.round(100 * product.stock / product.minimum)) : 0;
      const note = product.status === 'empty' ? 'нет в наличии'
        : product.stock < product.minimum ? `ниже минимума ${formatNumber(product.minimum)} шт.` : 'на минимуме';
      return `<li class="attention ${product.status}">
        <div class="attention-top"><strong>${escapeHtml(product.name)}</strong><span class="attention-qty">${formatNumber(product.stock)} / ${formatNumber(product.minimum)}</span></div>
        <div class="meter" role="img" aria-label="Остаток ${formatNumber(product.stock)} из минимума ${formatNumber(product.minimum)}"><i style="width:${share}%"></i></div>
        <div class="attention-foot"><small>${escapeHtml(product.sku)} · ${note}</small><button class="row-action" data-movement="in" data-product="${product.id}" aria-label="Принять: ${escapeHtml(product.name)}">${icon('in')}Принять</button></div>
      </li>`;
    });
    panel.innerHTML = `<ul class="low-list">${records.join('')}</ul>`;
  }
  panel.insertAdjacentHTML('beforeend', `<a class="text-link stock-link" href="#inventory">Все товары${icon('right')}</a>`);
  renderMovements(select('#recent'), movements.slice(0, 5), false);
}

function renderInventory({products, summary}) {
  current.products = new Map(products.map((item) => [item.id, item]));
  renderCategories(products);
  table(select('#inventory-table'), ['Артикул', 'Товар', 'Категория', numberColumn('Остаток, шт.'), numberColumn('Минимум, шт.'), 'Статус', 'Операции'], 
    products.map((item) => [skuCell(item.sku), `<strong>${escapeHtml(item.name)}</strong>`, escapeHtml(item.category),
      numberCell(item.stock), numberCell(item.minimum), badge(statuses[item.status], item.status),
      `<div class="row-actions"><button class="row-action" data-movement="in" data-product="${item.id}" aria-label="Принять: ${escapeHtml(item.name)}">${icon("in")}Принять</button><button class="row-action" data-movement="out" data-product="${item.id}" aria-label="Списать: ${escapeHtml(item.name)}" ${item.stock ? '' : 'disabled'}>${icon("out")}Списать</button><button class="row-action icon-only" data-edit="${item.id}" aria-label="Изменить: ${escapeHtml(item.name)}" title="Изменить карточку товара">${icon("edit")}</button></div>`]),
    summary.products ? 'По заданным условиям товары не найдены.' : 'Каталог пуст. Добавьте первый товар.');
}

function renderReport(report) {
  const {summary, days, products, start, end} = report;
  metricCards(select('#report-stats'), [
    ['На начало, шт.', summary.opening, 'history', ''], ['Поступило, шт.', summary.received, 'in', 'in'],
    ['Списано, шт.', summary.written_off, 'out', 'out'], ['На конец, шт.', summary.closing, 'package', ''],
  ]);
  renderChart(select('#report-chart'), days);
  const quantities = (item) => ['opening', 'received', 'written_off', 'closing'].map((key) => numberCell(item[key]));
  table(select('#report-table'), ['Артикул', 'Товар', 'Категория', ...['На начало', 'Поступило', 'Списано', 'На конец'].map(numberColumn)],
    products.map((item) => [skuCell(item.sku), escapeHtml(item.name), escapeHtml(item.category), ...quantities(item)]),
    '', ['Итого, шт.', '', '', ...quantities(summary)]);
  const exportLink = select('#export');
  exportLink.href = query('/api/report.csv', {start, end});
  exportLink.hidden = false;
}

async function refresh() {
  const version = ++current.version;
  const visible = () => version === current.version;
  try {
    if (current.view === 'overview') {
      const results = await Promise.all(['/api/inventory', '/api/report', '/api/movements'].map((path) => api(path)));
      if (visible()) renderOverview(...results);
    } else if (current.view === 'inventory') {
      const data = await api(query('/api/inventory', {q: select('#search').value, status: select('#stock-filter').value}));
      if (visible()) renderInventory(data);
    } else if (current.view === 'movements') {
      const data = await api(query('/api/movements', new FormData(select('#movement-filter'))));
      if (visible()) renderMovements(select('#movement-table'), data, true);
    } else {
      select('#export').hidden = true;
      const data = await api(query('/api/report', new FormData(select('#report-filter'))));
      if (visible()) renderReport(data);
    }
  } catch (error) {
    if (visible()) notice(error.message, true);
  }
}

function navigate() {
  const hash = location.hash.slice(1);
  current.view = Object.hasOwn(labels, hash) ? hash : 'overview';
  const [label, title, description] = labels[current.view];
  document.title = label + ' — Складской учёт';
  select('#page-title').textContent = title;
  select('#page-description').textContent = description;
  for (const [id] of Object.entries(labels)) select(`#${id}`).hidden = id !== current.view;
  for (const link of selectAll('[data-view]')) {
    if (link.dataset.view === current.view) link.setAttribute('aria-current', 'page');
    else link.removeAttribute('aria-current');
  }
  notice();
  refresh();
}

// Следующий свободный артикул: берём самый частый префикс (например, «WH-»)
// и прибавляем единицу к наибольшему номеру с этим префиксом.
function suggestSku(products) {
  const taken = new Set(products.map((item) => item.sku.toUpperCase()));
  const parsed = products.map((item) => item.sku.toUpperCase().match(/^(.*?)(\d+)$/)).filter(Boolean);
  if (!parsed.length) return taken.has('WH-101') ? '' : 'WH-101';
  const counts = new Map();
  for (const [, prefix] of parsed) counts.set(prefix, (counts.get(prefix) || 0) + 1);
  const prefix = [...counts].sort((a, b) => b[1] - a[1])[0][0];
  const numbers = parsed.filter((match) => match[1] === prefix).map((match) => match[2]);
  const width = Math.max(...numbers.map((number) => number.length));
  let next = Math.max(...numbers.map(Number)) + 1;
  while (taken.has(prefix + String(next).padStart(width, '0'))) next += 1;
  return prefix + String(next).padStart(width, '0');
}

function initApp() {
  const order = ['system', 'light', 'dark'];
  const themeNames = {system: 'Системная тема', light: 'Светлая тема', dark: 'Тёмная тема'};
  const setTheme = (name) => {
    document.documentElement.dataset.theme = name;
    select('#theme-icon').innerHTML = icon(themeIcons[name]);
    select('#theme-label').textContent = themeNames[name];
    for (const button of selectAll('[data-theme-toggle]')) button.title = themeNames[name] + ' — нажмите, чтобы сменить';
  };
  for (const target of selectAll('[data-icon]')) target.innerHTML = icon(target.dataset.icon);
  setTheme(document.documentElement.dataset.theme);
  for (const button of selectAll('[data-theme-toggle]')) {
    button.addEventListener('click', () => {
      const next = order[(order.indexOf(document.documentElement.dataset.theme) + 1) % order.length];
      setTheme(next);
      try { localStorage.setItem(themeKey, next); } catch { /* storage may be disabled */ }
    });
  }
  document.addEventListener('keydown', (event) => {
    if (select('dialog[open]') || event.altKey || event.repeat) return;
    const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName);
    if ((event.key === '/' && !typing) || (event.key.toLowerCase() === 'k' && (event.ctrlKey || event.metaKey))) {
      event.preventDefault();
      (current.view === 'inventory' ? select('#search') : select('#ask-input')).focus();
    }
  });

  const productDialog = select('#product-dialog');
  const productForm = select('#product-form');
  const movementDialog = select('#movement-dialog');
  const movementForm = select('#movement-form');

  const skuField = productForm.elements.sku;
  const skuStatus = select('#sku-status');
  const sku = { list: [], suggestion: '' };

  function checkSku() {
    const value = skuField.value.trim().toUpperCase();
    skuStatus.className = 'field-status';
    skuField.removeAttribute('aria-invalid');
    skuField.setCustomValidity('');
    if (!value) {
      skuStatus.innerHTML = sku.suggestion
        ? `Свободный артикул: <b>${escapeHtml(sku.suggestion)}</b> — нажмите <kbd>Tab</kbd>, чтобы подставить`
        : '';
      return;
    }
    const owner = sku.list.find((item) => item.sku.toUpperCase() === value && item.id !== current.editing);
    let problem = '';
    if (!/^[A-ZА-ЯЁ0-9._-]{1,32}$/.test(value)) problem = 'Только буквы, цифры, точка, дефис и подчёркивание.';
    else if (owner) problem = `Артикул <b>${escapeHtml(value)}</b> уже занят: ${escapeHtml(owner.name)}.`;
    if (problem) {
      skuStatus.classList.add('taken');
      skuStatus.innerHTML = problem;
      skuField.setAttribute('aria-invalid', 'true');
      skuField.setCustomValidity(owner ? 'Артикул уже занят' : 'Недопустимые символы');
    } else if (!current.editing || value !== (current.products.get(current.editing)?.sku || '').toUpperCase()) {
      skuStatus.classList.add('free');
      skuStatus.innerHTML = `Артикул <b>${escapeHtml(value)}</b> свободен`;
    } else {
      skuStatus.innerHTML = '';
    }
  }

  async function loadSkuList() {
    try {
      sku.list = (await api('/api/inventory')).products;
    } catch {
      sku.list = [...current.products.values()];
    }
    sku.suggestion = current.editing ? '' : suggestSku(sku.list);
    if (!current.editing && sku.suggestion) skuField.placeholder = sku.suggestion;
    checkSku();
  }

  skuField.addEventListener('input', checkSku);
  skuField.addEventListener('keydown', (event) => {
    // Tab в пустом поле подставляет предложенный артикул, фокус уходит дальше как обычно
    if (event.key === 'Tab' && !event.shiftKey && !skuField.value && sku.suggestion) {
      skuField.value = sku.suggestion;
      checkSku();
    }
  });

  function openProduct(product = null) {
    productForm.reset();
    showFormError(productForm);
    current.editing = product ? product.id : null;
    sku.suggestion = '';
    skuField.placeholder = 'Например, WH-901';
    select('#product-title-text').textContent = product ? 'Изменить товар' : 'Новый товар';
    select('#product-submit').textContent = product ? 'Сохранить' : 'Добавить';
    if (product) {
      for (const field of ['sku', 'name', 'category', 'minimum']) productForm.elements[field].value = product[field];
    }
    checkSku();
    productDialog.showModal();
    loadSkuList();
  }

  function showStock() {
    const option = movementForm.elements.product_id.selectedOptions[0];
    const hint = select('#movement-stock');
    if (!option?.dataset.stock) {
      hint.textContent = '';
      return;
    }
    const stock = Number(option.dataset.stock);
    const quantity = movementForm.elements.quantity.valueAsNumber;
    let text = 'Сейчас на складе ' + formatNumber(stock) + ' шт.';
    if (Number.isSafeInteger(quantity) && quantity > 0) {
      const after = stock + (current.movement.kind === 'in' ? quantity : -quantity);
      text += after >= 0 ? ' → после операции ' + formatNumber(after) + ' шт.' : ' · не хватает ' + formatNumber(-after) + ' шт.';
    }
    hint.textContent = text;
  }

  async function openMovement(button) {
    const kind = button.dataset.movement;
    button.disabled = true;
    notice();
    try {
      const {products} = await api('/api/inventory');
      if (movementDialog.open || productDialog.open) return;
      if (!products.length) {
        if (current.view !== 'inventory') location.hash = 'inventory';
        openProduct();
        return;
      }
      current.movement = {kind};
      movementForm.reset();
      showFormError(movementForm);
      select('#movement-kind').textContent = kinds[kind];
      select('#movement-title [data-icon]').innerHTML = icon(kind);
      const field = movementForm.elements.product_id;
      field.replaceChildren(new Option('Выберите товар', ''));
      for (const item of products) {
        const option = new Option(`${item.sku} — ${item.name}`, item.id);
        option.dataset.stock = item.stock;
        field.add(option);
      }
      if (button.dataset.product) field.value = button.dataset.product;
      showStock();
      movementDialog.showModal();
      if (field.value) movementForm.elements.quantity.focus();
    } catch (error) {
      notice(error.message, true);
    } finally {
      button.disabled = false;
    }
  }

  function bindEntry(form, target, payload, success) {
    form.addEventListener('submit', async (event) => {
      event.preventDefault();
      if (form.dataset.saving) return;
      showFormError(form);
      const submit = select('button:not([type])', form);
      form.dataset.saving = 'true';
      submit.disabled = true;
      try {
        const [path, method, message] = target();
        await api(path, payload(Object.fromEntries(new FormData(form))), method);
        form.closest('dialog').close();
        success = message;
        if (form === productForm && current.view === 'inventory' && !current.editing) {
          select('#search').value = '';
          select('#stock-filter').value = 'all';
        }
        notice(success);
        await refresh();
      } catch (error) {
        showFormError(form, error.message);
      } finally {
        delete form.dataset.saving;
        submit.disabled = false;
      }
    });
  }

  bindEntry(productForm, () => (current.editing
    ? [`/api/products/${current.editing}`, 'PUT', 'Карточка товара сохранена.']
    : ['/api/products', 'POST', 'Товар добавлен.']),
  (fields) => ({...fields, minimum: Number(fields.minimum)}), '');
  bindEntry(movementForm, () => ['/api/movements', 'POST', 'Операция проведена.'], (fields) => {
    const data = {...fields, product_id: Number(fields.product_id), quantity: Number(fields.quantity), kind: current.movement.kind};
    const signature = JSON.stringify(data);
    if (current.movement.signature !== signature) {
      current.movement.signature = signature;
      current.movement.id = crypto.randomUUID();
    }
    return {...data, request_id: current.movement.id};
  }, 'Операция проведена.');

  for (const dialog of selectAll('dialog')) {
    dialog.addEventListener('cancel', (event) => {
      if (select('form', dialog).dataset.saving) event.preventDefault();
    });
    for (const button of selectAll('.cancel', dialog)) button.addEventListener('click', () => {
      if (!select('form', dialog).dataset.saving) dialog.close();
    });
  }
  for (const button of selectAll('.add-product')) button.addEventListener('click', () => openProduct());
  document.addEventListener('click', (event) => {
    const button = event.target.closest('button[data-movement]');
    if (button) openMovement(button);
    const edit = event.target.closest('button[data-edit]');
    if (edit) openProduct(current.products.get(Number(edit.dataset.edit)));
  });
  for (const form of selectAll('#movement-filter, #report-filter')) form.addEventListener('submit', (event) => {
    event.preventDefault();
    notice();
    refresh();
  });
  select('#report-filter').addEventListener('input', () => { select('#export').hidden = true; });
  movementForm.elements.product_id.addEventListener('change', showStock);
  movementForm.elements.quantity.addEventListener('input', showStock);
  select('#stock-filter').addEventListener('change', refresh);
  select('#ask').addEventListener('submit', (event) => {
    event.preventDefault();
    select('#search').value = select('#ask-input').value.trim();
    if (location.hash === '#inventory') refresh(); else location.hash = '#inventory';
  });

  let searchTimer;
  select('#search').addEventListener('input', () => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => { if (current.view === 'inventory') refresh(); }, 120);
  });
  select('#movement-filter').elements.q.addEventListener('input', () => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => { if (current.view === 'movements') refresh(); }, 200);
  });
  const statusCard = select('#db-status');
  statusCard.addEventListener('click', async () => {
    if (statusCard.classList.contains('busy')) return;
    statusCard.classList.add('busy');
    select('#db-state').textContent = 'обновление…';
    await Promise.all([loadStatus(), refresh(), new Promise((done) => { setTimeout(done, 450); })]);
    statusCard.classList.remove('busy');
    if (current.contact) showConnection();
  });

  window.addEventListener('hashchange', navigate);
  setDefaultPeriods();
  loadStatus();
  navigate();
}

document.addEventListener('DOMContentLoaded', initApp);
