/*
 * Validación en vivo del formulario de registro con expresiones regulares.
 *
 * Los patrones y los mensajes (ya traducidos) los entrega Flask en el
 * <script type="application/json" id="register-config">. Son EXACTAMENTE los mismos
 * patrones que usa la capa de negocio en Python: esta validación solo mejora la
 * experiencia del usuario. La que protege al sistema es la del servidor.
 */
(() => {
  "use strict";

  const form = document.getElementById("register-form");
  if (!form) return;

  const { rules, messages } = JSON.parse(document.getElementById("register-config").textContent);
  const fieldNames = [...form.querySelectorAll(".field[data-field]")].map((el) => el.dataset.field);
  const patterns = Object.fromEntries(
    Object.entries(rules).map(([name, rule]) => [name, new RegExp(rule.pattern)])
  );

  const touched = new Set();   // campos que el usuario ya visitó
  const $ = (selector, root = document) => root.querySelector(selector);

  // Devuelve null si el valor es válido, o la clave del mensaje de error.
  function check(name, raw) {
    // Igual que en Python: los espacios de una contraseña cuentan, en el resto se recortan.
    const value = name.startsWith("password") ? raw : raw.trim();

    if (name === "password_confirm") {
      if (!value) return "err_required";
      return value === form.elements.password.value ? null : "err_password_mismatch";
    }
    const rule = rules[name];
    if (!value) return rule.required ? "err_required" : null;
    return patterns[name].test(value) ? null : rule.error;
  }

  function paintInspector(name, state) {
    const item = $(`.inspector li[data-field="${name}"]`);
    if (!item) return;   // "password_confirm" no usa regex, no aparece en el panel
    item.dataset.state = state;
    $("[data-badge]", item).textContent = messages[`status_${state}`];
  }

  function paintField(name, errorKey) {
    const wrapper = $(`.field[data-field="${name}"]`);
    const input = form.elements[name];
    $(`#err-${name}`).textContent = errorKey ? messages[errorKey] : "";
    input.setAttribute("aria-invalid", errorKey ? "true" : "false");
    wrapper.dataset.state = errorKey ? "bad" : (input.value ? "ok" : "");
  }

  function update(name, showError) {
    const input = form.elements[name];
    const error = check(name, input.value);
    paintInspector(name, !input.value.trim() ? "idle" : (error ? "bad" : "ok"));
    if (showError) paintField(name, error);
    return error;
  }

  const hasServerError = (name) => $(`#err-${name}`).textContent.trim() !== "";

  form.addEventListener("input", (event) => {
    const name = event.target.name;
    if (!fieldNames.includes(name)) return;
    update(name, touched.has(name) || hasServerError(name));
    // Si cambia la contraseña, la confirmación puede dejar de coincidir.
    if (name === "password" && (touched.has("password_confirm") || form.elements.password_confirm.value)) {
      update("password_confirm", true);
    }
  });

  form.addEventListener("focusout", (event) => {
    const name = event.target.name;
    if (!fieldNames.includes(name)) return;
    touched.add(name);
    update(name, true);
  });

  form.addEventListener("submit", (event) => {
    let firstInvalid = null;
    for (const name of fieldNames) {
      touched.add(name);
      if (update(name, true) && !firstInvalid) firstInvalid = name;
    }
    if (firstInvalid) {
      event.preventDefault();               // no se envía hasta que todo sea válido
      form.elements[firstInvalid].focus();
    }
    // Si todo es válido, el formulario se envía normalmente y el servidor vuelve a validar.
  });

  // Estado inicial: refleja en el panel los valores que ya haya (tras un error del servidor
  // o tras cambiar de idioma). No muestra errores nuevos hasta que el usuario interactúe.
  fieldNames.forEach((name) => update(name, false));
})();
