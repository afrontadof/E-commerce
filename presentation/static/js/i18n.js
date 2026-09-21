/*
 * Comportamiento común a todas las páginas (capa de presentación):
 *   1. Menú desplegable de idioma: al elegir un idioma, se guarda lo que el
 *      usuario había escrito en el formulario y se pide a Flask que cambie el idioma.
 *   2. Confirmaciones: los formularios con data-confirm piden confirmación.
 */
(() => {
  "use strict";

  const select = document.getElementById("lang-select");
  const storageKey = "preserve:" + location.pathname;

  // Campos que se recuerdan al cambiar de idioma (las contraseñas NUNCA se guardan).
  const preservableFields = (form) =>
    [...form.elements].filter(
      (el) => el.name && !["password", "submit", "button", "hidden"].includes(el.type)
    );

  // 1a) Al cargar: si venimos de un cambio de idioma, devolver lo que se había escrito.
  try {
    const saved = sessionStorage.getItem(storageKey);
    const form = document.querySelector("form[data-preserve]");
    if (saved && form) {
      const values = JSON.parse(saved);
      for (const el of preservableFields(form)) {
        if (el.name in values) el.value = values[el.name];
      }
    }
    sessionStorage.removeItem(storageKey);
  } catch (_) { /* sessionStorage no disponible: no pasa nada */ }

  // 1b) Al elegir otro idioma: guardar el formulario y enviar el menú.
  if (select) {
    select.addEventListener("change", () => {
      const form = document.querySelector("form[data-preserve]");
      if (form) {
        try {
          const values = {};
          for (const el of preservableFields(form)) values[el.name] = el.value;
          sessionStorage.setItem(storageKey, JSON.stringify(values));
        } catch (_) { /* se recarga igual, solo se pierde lo escrito */ }
      }
      select.form.submit();
    });
  }

  // 2) Confirmación (el texto viene ya traducido desde la plantilla).
  document.addEventListener("submit", (event) => {
    const message = event.target.dataset && event.target.dataset.confirm;
    if (message && !window.confirm(message)) event.preventDefault();
  });
})();
