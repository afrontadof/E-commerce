 
(() => {
  "use strict";

  const bar = document.getElementById("live-bar");
  const body = document.getElementById("products-body");
  if (!bar || !body || typeof io === "undefined") return;

  const d = bar.dataset;
  const statusEl = document.getElementById("live-status");
  const viewersEl = document.getElementById("live-viewers");
  const toasts = document.getElementById("toasts");
  const money = (n) => "S/ " + Number(n).toFixed(2);
  const fill = (tpl, vars) => tpl.replace(/\{(\w+)\}/g, (_, k) => vars[k]);

  const socket = io({ transports: ["websocket"] });   // WebSocket directo, sin long-polling

  // ---- Estado de la conexión ----
  function setState(state, text) {
    bar.classList.remove("online", "offline");
    if (state) bar.classList.add(state);
    statusEl.textContent = text;
  }
  socket.on("connect", () => setState("online", d.msgOnline));
  socket.on("disconnect", () => setState("offline", d.msgOffline));
  socket.on("connect_error", () => setState("offline", d.msgOffline));
  socket.on("viewers", ({ count }) => { viewersEl.textContent = fill(d.msgViewers, { n: count }); });

  // ---- Filas de la tabla ----
  const rowFor = (id) => body.querySelector(`tr[data-id="${id}"]`);

  function cell(text, attrs = {}) {
    const td = document.createElement("td");
    td.textContent = text;
    Object.entries(attrs).forEach(([k, v]) => td.setAttribute(k, v));
    return td;
  }

  function actionsCell(p) {
    const td = document.createElement("td");
    const edit = document.createElement("a");
    edit.className = "button";
    edit.href = d.editUrl.replace(/0(?=\/edit$)/, p.id);
    edit.textContent = d.btnEdit;
    const form = document.createElement("form");
    form.className = "inline";
    form.method = "POST";
    form.action = d.deleteUrl.replace(/0(?=\/delete$)/, p.id);
    form.dataset.confirm = d.confirmDelete;
    const btn = document.createElement("button");
    btn.className = "button danger";
    btn.type = "submit";
    btn.textContent = d.btnDelete;
    form.appendChild(btn);
    td.append(edit, " ", form);
    return td;
  }

  function buildRow(p) {
    const tr = document.createElement("tr");
    tr.dataset.id = p.id;
    tr.append(
      cell(p.id), cell(p.name), cell(p.description || ""),
      cell(money(p.price), { "data-col": "price" }),
      cell("—", { "data-converted": "", "data-price": p.price }),
      cell(p.stock, { "data-col": "stock" }),
      actionsCell(p)
    );
    return tr;
  }

  function highlight(tr, kind) {
    tr.classList.remove("flash-created", "flash-updated", "flash-deleted");
    void tr.offsetWidth;                       // reinicia la animación si ya la tenía
    tr.classList.add("flash-" + kind);
  }

  function toast(kind, name) {
    const el = document.createElement("div");
    el.className = "toast " + kind;
    el.textContent = fill(d["msg" + kind[0].toUpperCase() + kind.slice(1)], { name });
    toasts.appendChild(el);
    setTimeout(() => el.remove(), 4000);
  }

  function removeEmptyRow() {
    const empty = body.querySelector("tr[data-empty-row]");
    if (empty) empty.remove();
  }

  function showEmptyIfNeeded() {
    if (body.querySelector("tr[data-id]")) return;
    const tr = document.createElement("tr");
    tr.setAttribute("data-empty-row", "");
    const td = cell(d.empty, { colspan: "7" });
    tr.appendChild(td);
    body.appendChild(tr);
  }

  const changed = () => document.dispatchEvent(new Event("catalog:changed"));   // exchange.js reconvierte precios

  socket.on("product_created", (p) => {
    removeEmptyRow();
    if (rowFor(p.id)) return;
    const tr = buildRow(p);
    body.appendChild(tr);
    highlight(tr, "created");
    toast("created", p.name);
    changed();
  });

  socket.on("product_updated", (p) => {
    const old = rowFor(p.id);
    const tr = buildRow(p);
    if (old) old.replaceWith(tr); else { removeEmptyRow(); body.appendChild(tr); }
    highlight(tr, "updated");
    toast("updated", p.name);
    changed();
  });

  socket.on("product_deleted", (p) => {
    const tr = rowFor(p.id);
    toast("deleted", p.name);
    if (!tr) return;
    highlight(tr, "deleted");
    setTimeout(() => { tr.remove(); showEmptyIfNeeded(); }, 900);
  });
})();
