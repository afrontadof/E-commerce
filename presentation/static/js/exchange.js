/*
 * CONSUMO DE UN SERVICIO EXTERNO DESDE EL FRONT END
 * --------------------------------------------------
 * El navegador llama directamente (fetch) a la API pública de tipo de cambio
 *     https://open.er-api.com/v6/latest/PEN
 * (gratuita, sin API key y con CORS habilitado) y convierte los precios de la tabla
 * de productos, que están en soles (PEN), a la moneda elegida (USD, EUR o BRL).
 *
 * Flask no interviene en esta llamada: solo entrega el HTML con los precios
 * (data-price) y los textos ya traducidos (data-msg-*).
 *
 * WEB WORKER: la conversión y el formato de los precios NO se hacen aquí, sino en
 * un hilo aparte (static/js/fx-worker.js). Este archivo le envía las tasas y los
 * precios con postMessage y pinta en la tabla lo que el worker devuelve.
 *
 * Respuesta relevante del servicio:
 *   { "result": "success", "time_last_update_utc": "...", "rates": { "USD": 0.27, ... } }
 */
(() => {
  "use strict";

  const bar = document.getElementById("fx-bar");
  if (!bar) return;

  const API_URL = "https://open.er-api.com/v6/latest/PEN";
  const CACHE_KEY = "fx:PEN";
  const CACHE_MS = 60 * 60 * 1000;   // 1 hora: evita llamar a la API en cada visita

  const select = document.getElementById("currency-select");
  const status = document.getElementById("fx-status");
  const cells = [...document.querySelectorAll("td[data-converted]")];
  const lang = bar.dataset.lang || "es";
  const workerNote = document.getElementById("fx-worker-note");

  // ---- Web Worker: calcula y formatea los precios en otro hilo ----
  const worker = new Worker(bar.dataset.workerUrl);
  const pending = new Map();   // id de petición -> { resolve, reject }
  let requestId = 0;

  worker.onmessage = ({ data }) => {
    const request = pending.get(data.id);
    if (!request) return;
    pending.delete(data.id);
    if (data.error) request.reject(new Error(data.error));
    else request.resolve(data.values);
  };
  worker.onerror = (event) => {   // el worker no cargó o lanzó un error inesperado
    for (const request of pending.values()) request.reject(new Error(event.message || "Error en el Web Worker"));
    pending.clear();
  };

  // Devuelve una promesa con los precios ya convertidos y formateados.
  function convertInWorker(rate, currency, prices) {
    return new Promise((resolve, reject) => {
      const id = ++requestId;
      pending.set(id, { resolve, reject });
      worker.postMessage({ id, rate, currency, lang, prices });
    });
  }

  // ---- Llamada al servicio externo (con caché en sessionStorage) ----
  async function getRates() {
    try {
      const cached = JSON.parse(sessionStorage.getItem(CACHE_KEY));
      if (cached && Date.now() - cached.savedAt < CACHE_MS) return cached.data;
    } catch (_) { /* sin caché: se consulta la API */ }

    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 8000);   // no esperar para siempre
    try {
      const response = await fetch(API_URL, { signal: controller.signal });
      if (!response.ok) throw new Error("HTTP " + response.status);
      const data = await response.json();
      if (data.result !== "success" || !data.rates) throw new Error("Respuesta inesperada");
      try { sessionStorage.setItem(CACHE_KEY, JSON.stringify({ savedAt: Date.now(), data })); } catch (_) {}
      return data;
    } finally {
      clearTimeout(timer);
    }
  }

  function setStatus(text, isError = false) {
    status.textContent = text;
    status.classList.toggle("error", isError);
  }

  async function render(data, currency) {
    const rate = data.rates[currency];
    if (!rate) throw new Error("Moneda no disponible: " + currency);

    // El cálculo ocurre en el Web Worker; aquí solo se escribe el resultado en la tabla.
    const prices = cells.map((cell) => parseFloat(cell.dataset.price));
    const values = await convertInWorker(rate, currency, prices);
    if (currency !== select.value) return false;   // el usuario ya eligió otra moneda: respuesta vieja
    cells.forEach((cell, i) => { cell.textContent = values[i]; });
    if (workerNote) workerNote.hidden = false;
    const date = new Date(data.time_last_update_utc).toLocaleDateString(lang);
    setStatus(
      bar.dataset.msgUpdated
        .replace("{rate}", rate.toFixed(4))
        .replace("{cur}", currency)
        .replace("{date}", date)
    );
    return true;
  }

  async function update() {
    const currency = select.value;
    setStatus(bar.dataset.msgLoading);
    try {
      await render(await getRates(), currency);
    } catch (error) {
      if (currency !== select.value) return;   // ya hay otra actualización en curso
      console.error("Servicio de tipo de cambio:", error);
      cells.forEach((cell) => { cell.textContent = "—"; });
      setStatus(bar.dataset.msgError, true);   // la página sigue funcionando sin el servicio
    }
  }

  select.addEventListener("change", update);
  update();
})();
