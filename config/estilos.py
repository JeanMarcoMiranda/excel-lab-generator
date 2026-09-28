"""Estilos centrales del proyecto.

Define dos temas reutilizables (a nivel de hoja de calculo) y los formatos
numericos comunes. Ningun modulo debe definir sus propios estilos: se importan
desde aqui para mantener una apariencia consistente en todo el proyecto.
"""

from dataclasses import dataclass

from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

FORMATO_MONEDA = '"S/" #,##0.00'
FORMATO_MONEDA_ROJO = '"S/" #,##0.00;[Rojo]-"S/" #,##0.00'
FORMATO_PORCENTAJE = "0.00%"
FORMATO_FECHA = "dd-mmm-aaaa"


@dataclass(frozen=True)
class Tema:
    """Conjunto de estilos de un tema de planilla."""

    nombre: str
    color_primario: str
    color_texto: str

    font_titulo: Font
    font_subtitulo: Font
    font_seccion: Font
    font_header: Font
    font_bold: Font
    font_regular: Font
    font_small: Font
    font_code: Font

    fill_band: PatternFill
    fill_header: PatternFill
    fill_section: PatternFill
    fill_zebra: PatternFill
    fill_input: PatternFill
    fill_ok: PatternFill
    fill_red: PatternFill

    align_center: Alignment
    align_left: Alignment
    align_right: Alignment
    align_titulo: Alignment
    align_seccion: Alignment
    align_instruccion: Alignment

    border_thin: Border

    formato_moneda: str
    formato_porcentaje: str
    formato_fecha: str


# ==============================================================================
# Tema de laboratorios (amigable para el estudiante)
# ==============================================================================

_COLOR_LAB_PRIMARY = "2E75B6"
_COLOR_LAB_TEXT = "1F4E78"
_COLOR_LAB_BAND = "DDEBF7"
_COLOR_LAB_HEADER_BG = "BDD7EE"
_COLOR_LAB_ZEBRA = "F5F5F5"
_COLOR_LAB_INPUT = "FFF2CC"
_COLOR_LAB_TEXT_BODY = "222222"
_COLOR_LAB_MUTED = "7F7F7F"
_COLOR_LAB_OK = "E2EFDA"
_COLOR_LAB_RED = "FCE4D6"

TEMA_LAB = Tema(
    nombre="laboratorio",
    color_primario=_COLOR_LAB_PRIMARY,
    color_texto=_COLOR_LAB_TEXT,
    font_titulo=Font(name="Calibri", size=18, bold=True, color=_COLOR_LAB_TEXT),
    font_subtitulo=Font(name="Calibri", size=11, italic=True, color=_COLOR_LAB_MUTED),
    font_seccion=Font(name="Calibri", size=13, bold=True, color=_COLOR_LAB_TEXT),
    font_header=Font(name="Calibri", size=11, bold=True, color=_COLOR_LAB_TEXT),
    font_bold=Font(name="Calibri", size=11, bold=True, color=_COLOR_LAB_TEXT_BODY),
    font_regular=Font(name="Calibri", size=11, color=_COLOR_LAB_TEXT_BODY),
    font_small=Font(name="Calibri", size=9, italic=True, color=_COLOR_LAB_MUTED),
    font_code=Font(name="Consolas", size=10, color=_COLOR_LAB_TEXT),
    fill_band=PatternFill("solid", fgColor=_COLOR_LAB_BAND),
    fill_header=PatternFill("solid", fgColor=_COLOR_LAB_HEADER_BG),
    fill_section=PatternFill("solid", fgColor=_COLOR_LAB_BAND),
    fill_zebra=PatternFill("solid", fgColor=_COLOR_LAB_ZEBRA),
    fill_input=PatternFill("solid", fgColor=_COLOR_LAB_INPUT),
    fill_ok=PatternFill("solid", fgColor=_COLOR_LAB_OK),
    fill_red=PatternFill("solid", fgColor=_COLOR_LAB_RED),
    align_center=Alignment(horizontal="center", vertical="center", wrap_text=True),
    align_left=Alignment(horizontal="left", vertical="center", wrap_text=True),
    align_right=Alignment(horizontal="right", vertical="center"),
    align_titulo=Alignment(horizontal="left", vertical="center"),
    align_seccion=Alignment(horizontal="left", vertical="center", indent=1),
    align_instruccion=Alignment(horizontal="left", vertical="center", indent=1, wrap_text=True),
    border_thin=Border(
        left=Side(style="thin", color="D0D0D0"),
        right=Side(style="thin", color="D0D0D0"),
        top=Side(style="thin", color="D0D0D0"),
        bottom=Side(style="thin", color="D0D0D0"),
    ),
    formato_moneda=FORMATO_MONEDA,
    formato_porcentaje=FORMATO_PORCENTAJE,
    formato_fecha=FORMATO_FECHA,
)


# ==============================================================================
# Tema de planillas (institucional)
# ==============================================================================

_COLOR_NAVY_DARK = "17284D"
_COLOR_NAVY = "1F3864"
_COLOR_BLUE = "2E5395"
_COLOR_BLUE_LIGHT = "D9E2F3"
_COLOR_GRAY_LIGHT = "F2F2F2"
_COLOR_GRAY_TEXT = "333333"
_COLOR_WHITE = "FFFFFF"
_COLOR_INPUT = "FFF2CC"
_COLOR_GREEN_BG = "E2EFDA"
_COLOR_RED_BG = "FCE4D6"

TEMA_PLANILLA = Tema(
    nombre="planilla",
    color_primario=_COLOR_NAVY,
    color_texto=_COLOR_NAVY_DARK,
    font_titulo=Font(name="Calibri", size=20, bold=True, color=_COLOR_WHITE),
    font_subtitulo=Font(name="Calibri", size=12, italic=True, color=_COLOR_WHITE),
    font_seccion=Font(name="Calibri", size=13, bold=True, color=_COLOR_NAVY_DARK),
    font_header=Font(name="Calibri", size=11, bold=True, color=_COLOR_WHITE),
    font_bold=Font(name="Calibri", size=11, bold=True, color=_COLOR_NAVY_DARK),
    font_regular=Font(name="Calibri", size=11, color=_COLOR_GRAY_TEXT),
    font_small=Font(name="Calibri", size=9, italic=True, color="7F7F7F"),
    font_code=Font(name="Consolas", size=10, color=_COLOR_NAVY_DARK),
    fill_band=PatternFill("solid", fgColor=_COLOR_NAVY),
    fill_header=PatternFill("solid", fgColor=_COLOR_BLUE),
    fill_section=PatternFill("solid", fgColor=_COLOR_BLUE_LIGHT),
    fill_zebra=PatternFill("solid", fgColor=_COLOR_GRAY_LIGHT),
    fill_input=PatternFill("solid", fgColor=_COLOR_INPUT),
    fill_ok=PatternFill("solid", fgColor=_COLOR_GREEN_BG),
    fill_red=PatternFill("solid", fgColor=_COLOR_RED_BG),
    align_center=Alignment(horizontal="center", vertical="center", wrap_text=True),
    align_left=Alignment(horizontal="left", vertical="center", wrap_text=True),
    align_right=Alignment(horizontal="right", vertical="center"),
    align_titulo=Alignment(horizontal="left", vertical="center"),
    align_seccion=Alignment(horizontal="left", vertical="center", indent=1),
    align_instruccion=Alignment(horizontal="left", vertical="center", indent=1, wrap_text=True),
    border_thin=Border(
        left=Side(style="thin", color="BFBFBF"),
        right=Side(style="thin", color="BFBFBF"),
        top=Side(style="thin", color="BFBFBF"),
        bottom=Side(style="thin", color="BFBFBF"),
    ),
    formato_moneda=FORMATO_MONEDA,
    formato_porcentaje=FORMATO_PORCENTAJE,
    formato_fecha=FORMATO_FECHA,
)

__all__ = [
    "Tema",
    "TEMA_LAB",
    "TEMA_PLANILLA",
    "FORMATO_MONEDA",
    "FORMATO_MONEDA_ROJO",
    "FORMATO_PORCENTAJE",
    "FORMATO_FECHA",
]
