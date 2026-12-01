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

const iconPaths = {
  warehouse: 'M2 14V6l6-4 6 4v8M1.5 14h13M5 14V8h6v6M5 11h6',
  dashboard: 'M3.25 3.25h9.5c.55 0 1 .45 1 1v7.5c0 .55-.45 1-1 1h-9.5c-.55 0-1-.45-1-1v-7.5c0-.55.45-1 1-1ZM2.5 6.5h11m-7 0v6',
  package: 'M8 1.75 14 5v6L8 14.25 2 11V5l6-3.25ZM2 5l6 3.25L14 5M8 8.25v6M5 3.4l6 3.25',
  transfer: 'M2.5 5h11m-3-3 3 3-3 3m3 3h-11m3-3-3 3 3 3',
  chart: 'M2.5 2.5v11h11m-8-3V8m3 2.5v-6m3 6v-4',
  calendar: 'M4.5 1.75v3m7-3v3M2.5 6.5h11m-10-3h9a1 1 0 0 1 1 1v8a1 1 0 0 1-1 1h-9a1 1 0 0 1-1-1v-8a1 1 0 0 1 1-1Z',
  sun: 'M8 1.5v1.25M8 13.25v1.25M1.5 8h1.25m10.5 0h1.25M3.4 3.4l.9.9m7.4 7.4.9.9m0-9.2-.9.9m-7.4 7.4-.9.9M11.25 8a3.25 3.25 0 1 1-6.5 0 3.25 3.25 0 0 1 6.5 0Z',
  moon: 'M13.75 9.4A5.9 5.9 0 0 1 6.6 2.25 5.8 5.8 0 1 0 13.75 9.4Z',
  device: 'M2.5 3h11a1 1 0 0 1 1 1v7a1 1 0 0 1-1 1h-11a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1ZM6 14h4m-2-2v2',
  in: 'M8 2v7.5m-3-3 3 3 3-3M2 10v2.75c0 .69.56 1.25 1.25 1.25h9.5c.69 0 1.25-.56 1.25-1.25V10',
  out: 'M8 9.5V2m-3 3 3-3 3 3M2 10v2.75c0 .69.56 1.25 1.25 1.25h9.5c.69 0 1.25-.56 1.25-1.25V10',
  alert: 'M7.25 2.4a.85.85 0 0 1 1.5 0l5.25 9.8a.85.85 0 0 1-.75 1.25H2.75A.85.85 0 0 1 2 12.2l5.25-9.8ZM8 6v2.75m0 2.25v.1',
  empty: 'M13.75 8a5.75 5.75 0 1 1-11.5 0 5.75 5.75 0 0 1 11.5 0ZM5.5 8h5',
  right: 'M2.5 8h11M9.5 4l4 4-4 4',
  history: 'M2 7a6 6 0 1 1 1.5 5m-1.5-8v3h3m3-3v4l2.5 1.5',
  search: 'M10.75 10.75 14 14m-1.9-7.4a4.7 4.7 0 1 1-9.4 0 4.7 4.7 0 0 1 9.4 0Z',
  plus: 'M8 2.5v11m-5.5-5.5h11',
  download: 'M8 2v8m-3-3 3 3 3-3m-8 6h10',
  list: 'M2.5 3.5h11m-11 4.5h11m-11 4.5h11M6 3.5v9',
  close: 'm4 4 8 8m0-8-8 8',
};

function icon(name) {
  return `<svg class="icon" viewBox="0 0 16 16" aria-hidden="true" focusable="false"><path d="${iconPaths[name]}"/></svg>`;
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
const current = { view: '', version: 0, movement: null };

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
  clock.textContent = today.toLocaleDateString('ru-RU', {day: 'numeric', month: 'long', year: 'numeric'});
}

function notice(text = '', error = false) {
  const message = select('#message');
  message.textContent = text;
  message.classList.toggle('error', error);
  message.hidden = !text;
}

function showFormError(form, text = '') {
  const error = select('.form-error', form);
  error.textContent = text;
  error.hidden = !text;
}

function query(path, params) {
  return `${path}?${new URLSearchParams(params)}`;
}

async function api(path, data) {
  let response;
  try {
    response = await fetch(path, data ? {
      method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(data),
    } : {});
  } catch {
    throw new Error('Нет связи с локальным сервером. Проверьте запуск и повторите попытку.');
  }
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
    <article class="stat"><div class="stat-title"><span class="stat-mark ${tone}">${icon(mark)}</span>${name}</div>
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

function renderMovements(target, items, withNote) {
  const columns = ['Дата и время', 'Товар', 'Операция', numberColumn('Кол-во, шт.')];
  if (withNote) columns.push('Комментарий');
  const rows = items.map((item) => {
    const formattedDate = `${shortDate(item.recorded_at)}.${item.recorded_at.slice(0, 4)}, ${item.recorded_at.slice(11, 16)}`;
    const cells = [
      {html: formattedDate, className: 'nowrap muted-cell'},
      `<strong>${escapeHtml(item.name)}</strong> <small class="sku">${escapeHtml(item.sku)}</small>`,
      badge(kinds[item.kind], item.kind),
      numberColumn(`${item.kind === 'in' ? '+' : '−'}${formatNumber(item.quantity)}`),
    ];
    if (withNote) cells.push(escapeHtml(item.note || '—'));
    return cells;
  });
  table(target, columns, rows, 'За выбранный период операций нет.');
}

function renderOverview(inventory, report, movements) {
  const {summary, products} = inventory;
  metricCards(select('#overview-stats'), [
    ['Товарных позиций', summary.products, 'package', ''],
    ['Единиц на складе', summary.units, 'warehouse', ''],
    ['Низкий остаток', summary.low, 'alert', 'attention-icon'],
    ['Нет в наличии', summary.empty, 'empty', 'danger-icon'],
  ]);
  select('#chart-period').textContent = shortDate(report.start) + ' — ' + shortDate(report.end);
  renderChart(select('#overview-chart'), report.days);
  const attention = products.filter((product) => product.status !== 'normal').sort((a, b) => a.stock - b.stock);
  const panel = select('#low-stock');
  if (!attention.length) {
    panel.innerHTML = `<p class="empty-state">${products.length ? 'Все остатки выше минимума.' : 'Добавьте первый товар, чтобы отслеживать остатки.'}</p>`;
  } else {
    const records = attention.slice(0, 4).map((product) => `<li><div><strong>${escapeHtml(product.name)}</strong>
      <small>${escapeHtml(product.sku)} · минимум ${formatNumber(product.minimum)} шт.</small></div>
      <div class="replenish">${badge(`${formatNumber(product.stock)} шт.`, product.status)}<button class="row-action" data-movement="in" data-product="${product.id}" aria-label="Пополнить запас: ${escapeHtml(product.name)}">${icon("in")}Принять</button></div></li>`);
    panel.innerHTML = `<ul class="low-list">${records.join('')}</ul>`;
  }
  panel.insertAdjacentHTML('beforeend', `<a class="text-link stock-link" href="#inventory">Открыть товары${icon("right")}</a>`);
  renderMovements(select('#recent'), movements.slice(0, 4), false);
}

function renderInventory({products, summary}) {
  table(select('#inventory-table'), ['Артикул', 'Товар', 'Категория', numberColumn('Остаток, шт.'), numberColumn('Минимум, шт.'), 'Статус', 'Операции'], 
    products.map((item) => [skuCell(item.sku), `<strong>${escapeHtml(item.name)}</strong>`, escapeHtml(item.category),
      numberCell(item.stock), numberCell(item.minimum), badge(statuses[item.status], item.status),
      `<div class="row-actions"><button class="row-action" data-movement="in" data-product="${item.id}" aria-label="Принять: ${escapeHtml(item.name)}">${icon("in")}Принять</button><button class="row-action" data-movement="out" data-product="${item.id}" aria-label="Списать: ${escapeHtml(item.name)}" ${item.stock ? '' : 'disabled'}>${icon("out")}Списать</button></div>`]),
    summary.products ? 'По заданным условиям товары не найдены.' : 'Каталог пуст. Добавьте первый товар.');
}

function renderReport(report) {
  const {summary, days, products, start, end} = report;
  metricCards(select('#report-stats'), [
    ['На начало, шт.', summary.opening, 'history', ''], ['Поступило, шт.', summary.received, 'in', 'success-icon'],
    ['Списано, шт.', summary.written_off, 'out', ''], ['На конец, шт.', summary.closing, 'package', ''],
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

function initApp() {
  const order = ['system', 'light', 'dark'];
  const themeNames = {system: 'Системная тема', light: 'Светлая тема', dark: 'Тёмная тема'};
  const setTheme = (name) => {
    document.documentElement.dataset.theme = name;
    select('#theme-icon').innerHTML = icon(themeIcons[name]);
    select('#theme-label').textContent = themeNames[name];
    for (const node of selectAll('.theme-compact-icon')) node.innerHTML = icon(themeIcons[name]);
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
    const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName);
    if ((event.key === '/' && !typing) || (event.key.toLowerCase() === 'k' && (event.ctrlKey || event.metaKey))) {
      event.preventDefault();
      const target = current.view === 'inventory' ? select('#search') : select('#ask-input');
      if (current.view !== 'inventory' && current.view !== 'overview') location.hash = '#overview';
      setTimeout(() => target.focus(), 0);
    }
  });

  const productDialog = select('#product-dialog');
  const productForm = select('#product-form');
  const movementDialog = select('#movement-dialog');
  const movementForm = select('#movement-form');

  function openProduct() {
    productForm.reset();
    showFormError(productForm);
    productDialog.showModal();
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

  function bindEntry(form, path, payload, success) {
    form.addEventListener('submit', async (event) => {
      event.preventDefault();
      if (form.dataset.saving) return;
      showFormError(form);
      const submit = select('button:not([type])', form);
      form.dataset.saving = 'true';
      submit.disabled = true;
      try {
        await api(path, payload(Object.fromEntries(new FormData(form))));
        form.closest('dialog').close();
        if (form === productForm && current.view === 'inventory') {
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

  bindEntry(productForm, '/api/products', (fields) => ({...fields, minimum: Number(fields.minimum)}), 'Товар добавлен.');
  bindEntry(movementForm, '/api/movements', (fields) => {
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
  for (const button of selectAll('.add-product')) button.addEventListener('click', openProduct);
  document.addEventListener('click', (event) => {
    const button = event.target.closest('button[data-movement]');
    if (button) openMovement(button);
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
  window.addEventListener('hashchange', navigate);
  setDefaultPeriods();
  navigate();
}

document.addEventListener('DOMContentLoaded', initApp);
