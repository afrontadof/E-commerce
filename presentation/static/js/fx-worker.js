/*
 * WEB WORKER: conversión y formato de precios
 * ---------------------------------------------
 * Este archivo se ejecuta en un HILO APARTE del navegador (no en el hilo de la página).
 * Un worker no puede tocar el DOM ni sessionStorage: solo recibe datos con postMessage,
 * calcula y devuelve el resultado con postMessage. Así la página principal no se bloquea
 * aunque la lista de productos sea grande.
 *
 * Mensaje que recibe (desde exchange.js):
 *   { id, rate, currency, lang, prices: [3200, 45.5, ...] }      precios en soles (PEN)
 * Mensaje que responde:
 *   { id, values: ["US$ 864.00", ...] }     o     { id, error: "texto" }
 *
 * `id` identifica la petición: si el usuario cambia de moneda rápido, la página
 * descarta las respuestas viejas.
 */
"use strict";

self.onmessage = (event) => {
  const { id, rate, currency, lang, prices } = event.data;
  try {
    if (!Number.isFinite(rate) || rate <= 0) throw new Error("Tasa inválida: " + rate);
    const format = new Intl.NumberFormat(lang, { style: "currency", currency });
    const values = prices.map((price) => format.format(price * rate));
    self.postMessage({ id, values });
  } catch (error) {
    self.postMessage({ id, error: String(error && error.message || error) });
  }
};
