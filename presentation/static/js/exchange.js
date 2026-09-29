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

  const money = (value, currency) =>
    new Intl.NumberFormat(lang, { style: "currency", currency }).format(value);

  function setStatus(text, isError = false) {
    status.textContent = text;
    status.classList.toggle("error", isError);
  }

  function render(data) {
    const currency = select.value;
    const rate = data.rates[currency];
    if (!rate) throw new Error("Moneda no disponible: " + currency);

    for (const cell of cells) {
      cell.textContent = money(parseFloat(cell.dataset.price) * rate, currency);
    }
    const date = new Date(data.time_last_update_utc).toLocaleDateString(lang);
    setStatus(
      bar.dataset.msgUpdated
        .replace("{rate}", rate.toFixed(4))
        .replace("{cur}", currency)
        .replace("{date}", date)
    );
  }

  async function update() {
    setStatus(bar.dataset.msgLoading);
    try {
      render(await getRates());
    } catch (error) {
      console.error("Servicio de tipo de cambio:", error);
      cells.forEach((cell) => { cell.textContent = "—"; });
      setStatus(bar.dataset.msgError, true);   // la página sigue funcionando sin el servicio
    }
  }

  select.addEventListener("change", update);
  update();
})();
