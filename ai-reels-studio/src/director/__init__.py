"""Template-Free Script-to-Animation Director & Render Harness for Shyam Decode."""

from .render_director import build_custom_film_html, lint_and_render_html
from .script_director import compute_dhash, direct_script, evaluate_variation
from .technique_library import load_library, retrieve_techniques

__all__ = [
    "build_custom_film_html",
    "compute_dhash",
    "direct_script",
    "evaluate_variation",
    "lint_and_render_html",
    "load_library",
    "retrieve_techniques",
]
