"""Generación, edición, validación y exportación de informes."""

from __future__ import annotations

import html
import logging
from datetime import date
from uuid import UUID

from fastapi import APIRouter, Query, Response, status

from .....adapter.outbound import simple_pdf
from .....adapter.outbound.llm.drafter import LlmNoDisponible, build_drafter, draft_all
from .....config.container import Reports
from .....domain.model import CONCLUSIONS_SECTION
from .....domain.services.compose_report import compose_report, hechos_recomendaciones
from ..schemas import ReportOut, ReportSectionOut, ReportSectionPatch

logger = logging.getLogger("psicograma")
router = APIRouter(prefix="/reports", tags=["informes"])
session_router = APIRouter(prefix="/sessions", tags=["informes"])


def _out(report, patient, sections) -> ReportOut:
    return ReportOut(
        id=report.id,
        session_id=report.session_id,
        status=report.status,
        validated_at=report.validated_at,
        created_at=report.created_at,
        updated_at=report.updated_at,
        patient_name=patient.full_name,
        sections=[ReportSectionOut(
            id=s.id,
            section_number=s.section_number,
            title=s.title,
            content=s.content or "",
            is_ai_generated=s.is_ai_generated,
            edited_by_examiner=s.edited_by_examiner,
        ) for s in sections],
    )


@router.get("", response_model=list[ReportOut])
async def list_reports(
    reports: Reports,
    status_filter: str | None = Query(None, alias="status"),
    patient_id: UUID | None = None,
) -> list[ReportOut]:
    return [_out(report, patient, await reports.sections(report.id))
            for report, patient in await reports.list(status_filter, patient_id)]


@session_router.post(
    "/{session_id}/report",
    response_model=ReportOut,
    status_code=status.HTTP_201_CREATED,
)
async def generate_report(session_id: UUID, reports: Reports) -> ReportOut:
    context = await reports.context_for_session(session_id)
    composed = compose_report(context)

    # Las seis secciones deterministas se persisten siempre. Se marcan con
    # is_ai_generated=False porque salen de plantilla, y el editor usa esa marca para
    # decirle al profesional qué tiene que revisar con más atención.
    sections = [
        {
            "section_number": section.section_number,
            "title": section.title,
            "content": section.content,
            "is_ai_generated": False,
            "edited_by_examiner": False,
        }
        for section in composed.ready
    ]

    # Las tres que piden redacción van al modelo, en paralelo. Si el proveedor no
    # responde, esas secciones quedan vacías y el informe se entrega igual: el
    # análisis objetivo y las plantillas no dependen de la IA.
    drafter = build_drafter()
    redactadas, fallidas = await draft_all(
        drafter,
        [(r.section_number, r.title, r.facts) for r in composed.to_draft],
    )

    sections.extend({
        "section_number": request.section_number,
        "title": request.title,
        # `fallback` es la version por plantilla: la seccion 5 sale con las
        # mediciones listadas si el modelo no contesta, en vez de salir vacia.
        "content": redactadas.get(request.section_number) or request.fallback,
        "is_ai_generated": request.section_number in redactadas,
        "edited_by_examiner": False,
    } for request in composed.to_draft)

    # Seccion 9: la IA solo SUGIERE. Llega marcada como generada y sin editar, y
    # `ReportStore.validate` no deja firmar el informe hasta que el profesional la
    # revise. Sin indicadores validados no hay material y la 9 sale vacia.
    hechos9 = hechos_recomendaciones(context)
    if hechos9:
        try:
            sugerencia = await drafter.draft_recommendations(hechos9)
        except LlmNoDisponible as exc:
            logger.info("recomendaciones sin redactar: %s", exc)
            fallidas.append(CONCLUSIONS_SECTION)
        else:
            for item in sections:
                if item["section_number"] == CONCLUSIONS_SECTION:
                    item["content"] = sugerencia
                    item["is_ai_generated"] = True

    report, rows = await reports.create(session_id, sections)
    _, patient, _ = await reports.get(report.id)
    out = _out(report, patient, rows)
    out.llm_available = drafter.disponible and not fallidas
    out.pending_sections = sorted(fallidas)
    return out


@session_router.get("/{session_id}/report", response_model=ReportOut)
async def session_report(session_id: UUID, reports: Reports) -> ReportOut:
    result = await reports.get_for_session(session_id)
    if result is None:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="la sesión todavía no tiene informe")
    report, patient, sections = result
    return _out(report, patient, sections)


@router.get("/{report_id}", response_model=ReportOut)
async def get_report(report_id: UUID, reports: Reports) -> ReportOut:
    report, patient, sections = await reports.get(report_id)
    return _out(report, patient, sections)


@router.patch("/{report_id}/sections/{section_number}", response_model=ReportOut)
async def update_section(
    report_id: UUID, section_number: int, data: ReportSectionPatch, reports: Reports
) -> ReportOut:
    report, _ = await reports.update_section(report_id, section_number, data.content)
    report, patient, sections = await reports.get(report.id)
    return _out(report, patient, sections)


@router.post("/{report_id}/validate", response_model=ReportOut)
async def validate_report(report_id: UUID, reports: Reports) -> ReportOut:
    report, sections = await reports.validate(report_id)
    _, patient, _ = await reports.get(report.id)
    return _out(report, patient, sections)


def _pdf(report, patient, sections) -> bytes:
    # WeasyPrint da mejor maquetación, pero necesita pango/cairo del sistema. Sin
    # ellos el import falla con OSError (no ImportError) — el caso normal en
    # Windows —, y antes eso terminaba en un 500 y el informe no se podía descargar.
    try:
        from weasyprint import HTML
    except (ImportError, OSError) as exc:
        logger.info("WeasyPrint no disponible (%s); PDF con el escritor simple", exc)
        return _pdf_simple(report, patient, sections)
    body = "".join(
        f"<section><h2>{s.section_number}. {html.escape(s.title)}</h2>"
        f"<div>{html.escape(s.content).replace(chr(10), '<br>')}</div></section>"
        for s in sections
    )
    document = f"""<!doctype html><html><head><meta charset='utf-8'>
    <style>@page {{ size:A4; margin:28mm 25mm 26mm;
      @bottom-right {{ content:"Página " counter(page) " de " counter(pages); font-size:9pt; }} }}
    body {{ font-family:'Times New Roman',Times,serif; font-size:11pt; color:#000;
      text-align:justify; line-height:1.45; }}
    h1 {{ color:#251D4B; text-align:center; letter-spacing:1px; }}
    h2 {{ color:#251D4B; font-size:12.5pt; border-bottom:1px solid #251D4B; text-align:left; }}
    section {{ page-break-inside:avoid; margin-bottom:18px; }}
    .meta {{ color:#52636d; margin-bottom:24px; }}</style></head><body>
    <h1>Informe psicológico</h1><div class='meta'>Paciente: {html.escape(patient.full_name)}<br>
    Estado: Validado<br>Informe: {report.id}</div>{body}</body></html>"""
    return HTML(string=document).write_pdf()


_SEXO = {"M": "Masculino", "F": "Femenino", "U": "No especificado"}


def _fecha(value) -> str:
    return value.strftime("%d/%m/%Y") if value else "—"


def _ficha(report, patient) -> list[tuple[str, str]]:
    """Datos de identificación. Los atributos se leen con getattr: en los tests el
    paciente es un objeto mínimo y la ficha muestra solo lo que haya."""
    rows = [("Paciente:", patient.full_name)]
    if documento := getattr(patient, "document_number", None):
        rows.append(("Documento:", documento))
    if nacimiento := getattr(patient, "birth_date", None):
        hoy = date.today()
        cumplio = (hoy.month, hoy.day) >= (nacimiento.month, nacimiento.day)
        edad = hoy.year - nacimiento.year - (0 if cumplio else 1)
        rows.append(("Fecha de nacimiento:", f"{_fecha(nacimiento)} ({edad} años)"))
    if sexo := getattr(patient, "sex", None):
        rows.append(("Sexo:", _SEXO.get(sexo, sexo)))
    rows.append(("Prueba aplicada:", "Persona bajo la lluvia (PBLL)"))
    rows.append(("Fecha de validación:", _fecha(getattr(report, "validated_at", None))))
    rows.append(("N.º de informe:", str(report.id).split("-")[0].upper()))
    return rows


def _pdf_simple(report, patient, sections) -> bytes:
    doc = simple_pdf.Document(
        running_header=f"Informe psicológico — {patient.full_name}",
        footer_left="Documento confidencial — uso exclusivamente profesional",
    )
    doc.centered("INFORME PSICOLÓGICO", 17)
    doc.space(4)
    doc.centered("Evaluación mediante técnica proyectiva gráfica", 11,
                 simple_pdf.ITALIC, simple_pdf.GREY)
    doc.space(14)
    doc.rule(doc.y, width=1.0)
    doc.space(6)
    for label, value in _ficha(report, patient):
        doc.field_row(label, value)
    doc.space(10)
    doc.rule(doc.y, width=1.0)
    doc.space(8)

    for s in sorted(sections, key=lambda s: s.section_number):
        doc.heading(f"{s.section_number}. {s.title.upper()}")
        doc.body(s.content or "")

    # Firma: se mantiene junta en la misma página.
    doc.ensure(110)
    doc.space(60)
    x0 = simple_pdf.PAGE_W - simple_pdf.MARGIN_X - 210
    doc.rule(doc.y, x0=x0, x1=x0 + 210, width=0.6, color=simple_pdf.BLACK)
    doc.space(14)
    label = "Firma y sello del profesional"
    doc.text_at(x0 + (210 - simple_pdf.text_width(label, 10)) / 2, doc.y, label, 10)
    return doc.render()


@router.get("/{report_id}/pdf")
async def pdf(report_id: UUID, reports: Reports) -> Response:
    report, patient, sections = await reports.get(report_id)
    if report.status != "validated":
        from fastapi import HTTPException
        raise HTTPException(status_code=409, detail="solo se puede descargar un informe validado")
    try:
        data = _pdf(report, patient, sections)
    except RuntimeError as exc:
        from fastapi import HTTPException
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return Response(content=data, media_type="application/pdf", headers={
        "Content-Disposition": f'attachment; filename="informe-{report.id}.pdf"'
    })
