"""PDF del informe sin dependencias: el respaldo cuando WeasyPrint no puede cargar.

WeasyPrint necesita pango/cairo del sistema y en Windows casi nunca están, así que
la descarga del informe fallaba en las máquinas del equipo. Este escritor usa solo
las fuentes estándar del PDF (Times), que todo lector trae incorporadas, con
codificación WinAnsi: cubre tildes, ñ, ¿ y ¡. Lo que no entra en cp1252 se reemplaza
por «?» en vez de romper la descarga.

Formato de informe formal: título centrado, ficha del paciente en dos columnas,
secciones numeradas con filete, cuerpo justificado, encabezado y pie con número de
página, y espacio para la firma del profesional.
"""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass, field

# Anchos de Times-Roman en milésimas de em (AFM estándar), de chr(32) a chr(126).
_WIDTHS = [
    250, 333, 408, 500, 500, 833, 778, 180, 333, 333, 500, 564, 250, 333, 250, 278,
    500, 500, 500, 500, 500, 500, 500, 500, 500, 500, 278, 278, 564, 564, 564, 444,
    921, 722, 667, 667, 722, 611, 556, 722, 722, 333, 389, 722, 611, 889, 722, 722,
    556, 722, 667, 556, 611, 722, 722, 944, 722, 722, 611, 333, 278, 333, 469, 500,
    333, 444, 500, 444, 500, 444, 333, 500, 500, 278, 278, 500, 278, 778, 500, 500,
    500, 500, 333, 389, 278, 500, 500, 722, 500, 500, 444, 480, 200, 480, 541,
]

PAGE_W, PAGE_H = 595.28, 841.89  # A4 en puntos
MARGIN_X = 70.0  # ~25 mm, margen de documento formal
MARGIN_TOP = 80.0
MARGIN_BOTTOM = 75.0
USABLE = PAGE_W - 2 * MARGIN_X

BLACK = (0.0, 0.0, 0.0)
DARK = (0.12, 0.12, 0.16)
GREY = (0.38, 0.38, 0.42)
ACCENT = (0.145, 0.114, 0.294)  # violeta del design system, sobrio en impresión

REGULAR, BOLD, ITALIC = b"/F1", b"/F2", b"/F3"


def _char_width(ch: str) -> int:
    code = ord(ch)
    if 32 <= code <= 126:
        return _WIDTHS[code - 32]
    base = unicodedata.normalize("NFD", ch)[0]  # á -> a, Ñ -> N
    if 32 <= ord(base) <= 126:
        return _WIDTHS[ord(base) - 32]
    return 500


def text_width(text: str, size: float, font: bytes = REGULAR) -> float:
    # La negrita de Times es algo más ancha; se sobreestima para no pasar el margen.
    factor = 1.06 if font == BOLD else 1.0
    return sum(_char_width(c) for c in text) * size / 1000 * factor


def _clean(text: str) -> str:
    replacements = {
        "‘": "'", "’": "'", "“": '"', "”": '"',
        " ": " ", "\t": "    ", "\r": "",
    }
    for src, dst in replacements.items():
        text = text.replace(src, dst)
    return text


def _pdf_string(text: str) -> bytes:
    raw = _clean(text).encode("cp1252", errors="replace")
    return b"(" + raw.replace(b"\\", b"\\\\").replace(b"(", b"\\(").replace(b")", b"\\)") + b")"


def wrap(text: str, size: float, font: bytes, width: float) -> list[str]:
    """Corta un párrafo (sin saltos de línea) en líneas que caben en `width`."""
    lines: list[str] = []
    current = ""
    for word in text.split():
        candidate = f"{current} {word}" if current else word
        if text_width(candidate, size, font) <= width:
            current = candidate
            continue
        if current:
            lines.append(current)
        # Una palabra más larga que la línea (un UUID, una URL) se corta a la fuerza.
        while text_width(word, size, font) > width:
            cut = len(word)
            while cut > 1 and text_width(word[:cut], size, font) > width:
                cut -= 1
            lines.append(word[:cut])
            word = word[cut:]
        current = word
    if current:
        lines.append(current)
    return lines


@dataclass
class Document:
    """Maquetador mínimo: escribe de arriba hacia abajo y pagina solo."""

    running_header: str = ""
    footer_left: str = ""
    pages: list[list[bytes]] = field(default_factory=lambda: [[]])
    y: float = PAGE_H - MARGIN_TOP

    # -- primitivas -------------------------------------------------------------
    def _op(self, op: bytes) -> None:
        self.pages[-1].append(op)

    def text_at(self, x: float, y: float, text: str, size: float, font: bytes = REGULAR,
                color=BLACK, word_spacing: float = 0.0) -> None:
        r, g, b = color
        self._op(
            b"BT %s %.2f Tf %.3f %.3f %.3f rg %.3f Tw %.2f %.2f Td %s Tj ET"
            % (font, size, r, g, b, word_spacing, x, y, _pdf_string(text))
        )

    def rule(self, y: float, x0: float = MARGIN_X, x1: float = PAGE_W - MARGIN_X,
             width: float = 0.6, color=ACCENT) -> None:
        r, g, b = color
        self._op(b"%.3f %.3f %.3f RG %.2f w %.2f %.2f m %.2f %.2f l S"
                 % (r, g, b, width, x0, y, x1, y))

    def new_page(self) -> None:
        self.pages.append([])
        self.y = PAGE_H - MARGIN_TOP

    def ensure(self, height: float) -> None:
        if self.y - height < MARGIN_BOTTOM:
            self.new_page()

    def space(self, points: float) -> None:
        self.y -= points

    # -- bloques ----------------------------------------------------------------
    def centered(self, text: str, size: float, font: bytes = BOLD, color=ACCENT) -> None:
        self.ensure(size * 1.4)
        self.y -= size * 1.4
        x = (PAGE_W - text_width(text, size, font)) / 2
        self.text_at(x, self.y, text, size, font, color)

    def field_row(self, label: str, value: str, size: float = 11, label_w: float = 130) -> None:
        """Ficha de datos: etiqueta en negrita y valor alineado en una segunda columna."""
        lines = wrap(value, size, REGULAR, USABLE - label_w) or [""]
        leading = size * 1.45
        self.ensure(leading * len(lines))
        for i, line in enumerate(lines):
            self.y -= leading
            if i == 0:
                self.text_at(MARGIN_X, self.y, label, size, BOLD, DARK)
            self.text_at(MARGIN_X + label_w, self.y, line, size, REGULAR, BLACK)

    def heading(self, text: str, size: float = 12.5) -> None:
        # Título + filete + al menos dos líneas de cuerpo: un título no queda huérfano.
        self.ensure(size * 1.6 + 8 + 2 * 16)
        self.y -= size * 1.6
        self.text_at(MARGIN_X, self.y, text, size, BOLD, ACCENT)
        self.y -= 5
        self.rule(self.y, width=0.5)
        self.y -= 6

    def paragraph(self, text: str, size: float = 11, leading: float = 16,
                  indent: float = 0.0, after: float = 6) -> None:
        """Párrafo justificado; la última línea queda alineada a la izquierda."""
        text = _clean(text).strip()
        if not text:
            return
        # Viñetas: sangría francesa, el texto alineado bajo el primer carácter.
        bullet = ""
        for mark in ("- ", "• ", "* "):
            if text.startswith(mark):
                bullet, text = "•", text[len(mark):].strip()
                break
        x = MARGIN_X + indent + (14 if bullet else 0)
        width = PAGE_W - MARGIN_X - x
        lines = wrap(text, size, REGULAR, width)
        for i, line in enumerate(lines):
            self.ensure(leading)
            self.y -= leading
            if i == 0 and bullet:
                self.text_at(x - 11, self.y, bullet, size, REGULAR, BLACK)
            spacing = 0.0
            gaps = line.count(" ")
            if i < len(lines) - 1 and gaps:
                spacing = (width - text_width(line, size)) / gaps
            self.text_at(x, self.y, line, size, REGULAR, BLACK, spacing)
        self.y -= after

    def body(self, content: str) -> None:
        paragraphs = [p for p in _clean(content).split("\n") if p.strip()]
        if not paragraphs:
            self.paragraph("Sin contenido registrado.", after=6)
            return
        for p in paragraphs:
            self.paragraph(p)

    # -- salida -----------------------------------------------------------------
    def _decorate(self) -> None:
        # Encabezado y pie van al final porque "Página X de N" necesita conocer N.
        # Las primitivas escriben en la última página, así que se apunta a cada una.
        pages = self.pages
        total = len(pages)
        for number, ops in enumerate(pages, start=1):
            self.pages = [ops]
            if number > 1 and self.running_header:
                self.text_at(MARGIN_X, PAGE_H - 50, self.running_header, 9, ITALIC, GREY)
                self.rule(PAGE_H - 56, width=0.4, color=GREY)
            self.rule(MARGIN_BOTTOM - 22, width=0.4, color=GREY)
            if self.footer_left:
                self.text_at(MARGIN_X, MARGIN_BOTTOM - 36, self.footer_left, 9, ITALIC, GREY)
            label = f"Página {number} de {total}"
            self.text_at(PAGE_W - MARGIN_X - text_width(label, 9), MARGIN_BOTTOM - 36,
                         label, 9, REGULAR, GREY)
        self.pages = pages

    def render(self) -> bytes:
        self._decorate()
        objects: list[bytes] = [
            b"<< /Type /Catalog /Pages 2 0 R >>",
            b"",  # /Pages, se completa al final
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Times-Roman /Encoding /WinAnsiEncoding >>",
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Times-Bold /Encoding /WinAnsiEncoding >>",
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Times-Italic /Encoding /WinAnsiEncoding >>",
        ]
        kids = []
        for ops in self.pages:
            stream = b"\n".join(ops)
            objects.append(b"<< /Length %d >>\nstream\n%s\nendstream" % (len(stream), stream))
            content_id = len(objects)
            objects.append(
                b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 %.2f %.2f] "
                b"/Resources << /Font << /F1 3 0 R /F2 4 0 R /F3 5 0 R >> >> /Contents %d 0 R >>"
                % (PAGE_W, PAGE_H, content_id)
            )
            kids.append(b"%d 0 R" % len(objects))
        objects[1] = b"<< /Type /Pages /Kids [%s] /Count %d >>" % (b" ".join(kids), len(kids))

        out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        offsets = []
        for number, body in enumerate(objects, start=1):
            offsets.append(len(out))
            out += b"%d 0 obj\n%s\nendobj\n" % (number, body)
        xref = len(out)
        out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
        out += b"".join(b"%010d 00000 n \n" % off for off in offsets)
        out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (
            len(objects) + 1, xref,
        )
        return bytes(out)
