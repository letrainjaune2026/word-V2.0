"""Constantes générales de Word Ultra V2."""

APP_NAME = "Word Ultra V2"
APP_VERSION = "2.0.0"
ORG_NAME = "WordUltra"

#: Conversion millimetres -> pixels (base 96 dpi, identique à Qt).
MM_TO_PX = 96.0 / 25.4

#: Tailles de papier en millimètres (largeur, hauteur) en portrait.
PAGE_SIZES_MM = {
    "A4": (210.0, 297.0),
    "Letter": (215.9, 279.4),
    "Legal": (215.9, 355.6),
}

DEFAULT_PAGE_SIZE = "A4"
DEFAULT_MARGINS_MM = {"top": 25.0, "bottom": 25.0, "left": 25.0, "right": 25.0}

#: Polices essayées (dans l'ordre) pour le document et l'interface.
FONT_CANDIDATES = ["Calibri", "Carlito", "Segoe UI", "Arial", "DejaVu Sans",
                   "Liberation Sans"]

#: Tailles de police proposées dans le ruban.
FONT_SIZES = [8, 9, 10, 11, 12, 14, 16, 18, 20, 22, 24, 26, 28, 36, 48, 72]

#: Taille de police du corps de document (points).
BASE_POINT_SIZE = 11.0

#: Filtres de la boîte de dialogue d'ouverture.
OPEN_FILTER = (
    "Tous les documents compatibles (*.docx *.html *.htm *.txt);;"
    "Document Word (*.docx);;Document HTML (*.html *.htm);;"
    "Fichier texte (*.txt);;Tous les fichiers (*)"
)

#: Filtres de la boîte de dialogue d'enregistrement.
SAVE_FILTER = (
    "Document Word (*.docx);;Document HTML (*.html);;"
    "Fichier texte (*.txt)"
)

PDF_FILTER = "Document PDF (*.pdf)"
