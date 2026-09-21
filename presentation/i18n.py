"""
CAPA DE PRESENTACIÓN (Presentation Layer) - Internacionalización (i18n)
-----------------------------------------------------------------------
Maneja el idioma de la interfaz. Es un asunto de presentación, por eso vive
aquí y no en la capa de negocio.

Cómo funciona:
    1. Los textos están en presentation/translations/<código>.json
    2. El idioma activo se decide así:  sesión  >  cabecera Accept-Language  >  español
    3. En las plantillas se usa   {{ t("clave") }}
       y en Python                translate("clave", parametro=valor)

Para agregar un idioma: crear translations/<código>.json (copia de es.json) y
añadirlo al diccionario LANGUAGES.
"""

import json
from pathlib import Path

from flask import request, session

# código -> nombre que se muestra en el menú desplegable (cada idioma en su propio idioma)
LANGUAGES = {
    "es": "Español",
    "en": "English",
    "pt": "Português",
}
DEFAULT_LANGUAGE = "es"

_TRANSLATIONS_DIR = Path(__file__).parent / "translations"
_TRANSLATIONS = {
    code: json.loads((_TRANSLATIONS_DIR / f"{code}.json").read_text(encoding="utf-8"))
    for code in LANGUAGES
}


def get_language():
    """Idioma activo para la petición actual."""
    if session.get("lang") in LANGUAGES:
        return session["lang"]
    # request.accept_languages viene ordenado de mayor a menor preferencia,
    # p. ej. [("es-PE", 1.0), ("es", 0.9), ("en", 0.8)]. Comparamos solo "es", "en"...
    for value, _quality in request.accept_languages:
        primary = value.split("-")[0].lower()
        if primary in LANGUAGES:
            return primary
    return DEFAULT_LANGUAGE


def translate(key, **params):
    """Devuelve el texto de `key` en el idioma activo (con respaldo en español)."""
    text = _TRANSLATIONS[get_language()].get(key)
    if text is None:
        text = _TRANSLATIONS[DEFAULT_LANGUAGE].get(key, key)
    return text.format(**params) if params else text


def init_i18n(app):
    """Deja disponibles `t`, `current_lang` y `languages` en todas las plantillas."""

    @app.context_processor
    def inject_i18n():
        return {"t": translate, "current_lang": get_language(), "languages": LANGUAGES}
