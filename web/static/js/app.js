function getApiKey() {
  const meta = document.querySelector('meta[name="api-key"]');
  return meta ? meta.getAttribute('content') || 'demo-secret' : 'demo-secret';
}

function showResult(el, text) {
  if (!el) return;
  el.classList.remove('d-none');
  el.textContent = text;
}

async function apiFetch(path, options = {}) {
  const headers = new Headers(options.headers || {});
  if (!headers.has('X-API-Key')) {
    headers.set('X-API-Key', getApiKey());
  }
  if (options.json !== undefined) {
    headers.set('Content-Type', 'application/json');
  }
  const response = await fetch(path, {
    ...options,
    headers,
    credentials: 'include',
    body: options.json !== undefined ? JSON.stringify(options.json) : options.body,
  });
  return response;
}

function formToProductPayload(form) {
  const data = new FormData(form);
  return {
    sku: String(data.get('sku') || ''),
    name: String(data.get('name') || ''),
    description: String(data.get('description') || '') || null,
    quantity: Number(data.get('quantity') || 0),
    unit_price: Number(data.get('unit_price') || 0),
    category: String(data.get('category') || ''),
    is_active: form.querySelector('[name="is_active"]')?.checked === true,
  };
}

function renderProductsTable(rows) {
  const body = document.getElementById('productsBody');
  if (!body) return;
  if (!rows.length) {
    body.innerHTML = '<tr><td colspan="7" class="text-center text-muted py-4">Sin productos</td></tr>';
    return;
  }
  body.innerHTML = rows
    .map(
      (p) => `<tr>
      <td>${p.sku}</td>
      <td>${p.name}</td>
      <td>${p.category}</td>
      <td>${p.quantity}</td>
      <td>${Number(p.unit_price).toFixed(2)}</td>
      <td>${p.is_active ? 'Si' : 'No'}</td>
      <td class="text-end">
        <a class="btn btn-sm btn-outline-secondary" href="/ui/products/${p.id}">Ver</a>
        <a class="btn btn-sm btn-outline-primary" href="/ui/products/${p.id}/edit">Editar</a>
        <button class="btn btn-sm btn-outline-danger" data-delete-id="${p.id}">Borrar</button>
      </td>
    </tr>`
    )
    .join('');
}

async function onHealthClick() {
  const response = await apiFetch('/api/inventory/health-message', { method: 'GET' });
  const text = await response.text();
  const healthHeader = response.headers.get('X-Inventory-Health');
  showResult(
    document.getElementById('globalResult'),
    `${response.status} X-Inventory-Health=${healthHeader}\n${text}`
  );
}

async function onExportClick() {
  const response = await apiFetch('/api/inventory/export', { method: 'GET' });
  const data = await response.json();
  const msg = `${response.status}\n${JSON.stringify(data, null, 2)}\nstatic: /static/exports/${data.file}`;
  showResult(document.getElementById('globalResult'), msg);
}

async function onDeleteClick(productId) {
  const confirmed = window.confirm('Eliminar producto?');
  if (!confirmed) return;
  const response = await apiFetch(`/api/inventory/products/${productId}`, { method: 'DELETE' });
  if (response.status === 204) {
    window.location.href = '/';
    return;
  }
  window.alert('No se pudo eliminar: ' + response.status);
}

async function onRefreshApi() {
  const params = new URLSearchParams(window.location.search);
  const response = await apiFetch(`/api/inventory/products?${params.toString()}`, { method: 'GET' });
  const rows = await response.json();
  renderProductsTable(rows);
  showResult(document.getElementById('globalResult'), `API refresh ${response.status}: ${rows.length} productos`);
}

async function onCreateApiSubmit(event) {
  event.preventDefault();
  const form = event.currentTarget;
  const payload = formToProductPayload(form);
  document.cookie = 'session_id=ui-session; path=/';
  const response = await apiFetch('/api/inventory/products', {
    method: 'POST',
    json: payload,
  });
  const text = await response.text();
  const seen = response.headers.get('X-Session-Seen');
  showResult(
    document.getElementById('createApiResult'),
    `${response.status} X-Session-Seen=${seen}\n${text}`
  );
  if (response.status === 201) {
    const body = JSON.parse(text);
    window.setTimeout(() => {
      window.location.href = `/ui/products/${body.id}`;
    }, 800);
  }
}

async function onReplaceSubmit(event) {
  event.preventDefault();
  const form = event.currentTarget;
  const productId = form.getAttribute('data-product-id');
  const payload = formToProductPayload(form);
  const response = await apiFetch(`/api/inventory/products/${productId}`, {
    method: 'PUT',
    json: payload,
  });
  showResult(document.getElementById('editResult'), `${response.status}\n${await response.text()}`);
}

async function onPatchSubmit(event) {
  event.preventDefault();
  const form = event.currentTarget;
  const productId = form.getAttribute('data-product-id');
  const data = new FormData(form);
  const payload = {
    name: String(data.get('name') || ''),
    description: String(data.get('description') || '') || null,
    category: String(data.get('category') || ''),
    is_active: form.querySelector('[name="is_active"]')?.checked === true,
  };
  const response = await apiFetch(`/api/inventory/products/${productId}`, {
    method: 'PATCH',
    json: payload,
  });
  showResult(document.getElementById('editResult'), `${response.status}\n${await response.text()}`);
}

async function onAdjustStockSubmit(event) {
  event.preventDefault();
  const form = event.currentTarget;
  const productId = form.getAttribute('data-product-id');
  const data = new FormData(form);
  const payload = {
    delta: Number(data.get('delta') || 0),
    reason: String(data.get('reason') || 'ajuste'),
  };
  const response = await apiFetch(`/api/inventory/products/${productId}/adjust-stock`, {
    method: 'POST',
    json: payload,
  });
  const text = await response.text();
  showResult(document.getElementById('adjustResult'), `${response.status}\n${text}`);
  if (response.ok) {
    const body = JSON.parse(text);
    const qty = document.querySelector('[data-field="quantity"]');
    if (qty) qty.textContent = String(body.quantity);
  }
}

async function onReloadProduct(productId) {
  const response = await apiFetch(`/api/inventory/products/${productId}`, { method: 'GET' });
  const body = await response.json();
  const map = {
    sku: body.sku,
    quantity: body.quantity,
    unit_price: Number(body.unit_price).toFixed(2),
    category: body.category,
    is_active: body.is_active ? 'Si' : 'No',
    description: body.description || '-',
  };
  Object.entries(map).forEach(([key, value]) => {
    const el = document.querySelector(`[data-field="${key}"]`);
    if (el) el.textContent = String(value);
  });
  showResult(document.getElementById('globalResult'), `GET product ${response.status}`);
}

async function onUploadSubmit(event) {
  event.preventDefault();
  const form = event.currentTarget;
  const data = new FormData(form);
  const response = await fetch('/api/uploads/product-image', {
    method: 'POST',
    body: data,
    credentials: 'include',
  });
  showResult(document.getElementById('uploadResult'), await response.text());
}

document.addEventListener('click', async (event) => {
  const target = event.target;
  if (!(target instanceof HTMLElement)) return;

  if (target.id === 'btnHealth') {
    await onHealthClick();
    return;
  }
  if (target.matches('[data-export]') || target.id === 'btnExportNav') {
    await onExportClick();
    return;
  }
  if (target.id === 'btnRefreshApi') {
    await onRefreshApi();
    return;
  }
  if (target.id === 'btnReloadProduct') {
    const productId = target.getAttribute('data-product-id');
    if (productId) await onReloadProduct(productId);
    return;
  }
  const productId = target.getAttribute('data-delete-id');
  if (productId) {
    await onDeleteClick(productId);
  }
});

document.addEventListener('DOMContentLoaded', () => {
  document.getElementById('createApiForm')?.addEventListener('submit', onCreateApiSubmit);
  document.getElementById('replaceForm')?.addEventListener('submit', onReplaceSubmit);
  document.getElementById('patchForm')?.addEventListener('submit', onPatchSubmit);
  document.getElementById('adjustStockForm')?.addEventListener('submit', onAdjustStockSubmit);
  document.getElementById('uploadForm')?.addEventListener('submit', onUploadSubmit);
});
