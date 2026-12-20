"""Gera arquivos de relatório (Excel e PDF) a partir de colunas e linhas já prontas.

Quem chama (o service do relatório) decide QUAIS colunas entram: coluna sem permissão não vem
para cá, então não existe no arquivo. Este módulo só formata."""
from datetime import datetime
from io import BytesIO
from typing import NamedTuple
from xml.sax.saxutils import escape
from zoneinfo import ZoneInfo

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

AZUL = "123B70"
MEDIA = {
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "pdf": "application/pdf",
}
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]


class Coluna(NamedTuple):
    titulo: str
    chave: str
    tipo: str = "texto"      # texto | inteiro | decimal | dinheiro | pct
    largura: int = 14        # largura no Excel
    pdf: bool = True         # False = só no Excel (o PDF é estreito)


def nome_mes(d) -> str:
    return f"{MESES[d.month - 1].capitalize()}/{d.year}"


def agora() -> datetime:
    return datetime.now(ZoneInfo("America/Sao_Paulo"))


def _br(v: float, casas: int) -> str:
    return f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _texto(valor, tipo: str) -> str:
    """Valor como aparece no PDF (formato brasileiro)."""
    if valor is None:
        return "—"
    if tipo == "dinheiro":
        return "R$ " + _br(valor, 2)
    if tipo == "inteiro":
        return _br(valor, 0)
    if tipo == "decimal":
        return _br(valor, 2) if valor != int(valor) else _br(valor, 0)
    if tipo == "pct":
        return f"{valor:+.1f}%".replace(".", ",")
    return str(valor)


def _seguro(valor):
    """Texto que começa com = + - @ viraria fórmula no Excel; o apóstrofo impede."""
    if isinstance(valor, str) and valor[:1] in ("=", "+", "-", "@"):
        return "'" + valor
    return valor


def _xlsx(titulo: str, cabecalho: list[str], colunas: list[Coluna], linhas: list[dict]) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "".join(c for c in titulo if c not in '[]:*?/\\')[:31] or "Relatório"
    ws.append([titulo]); ws["A1"].font = Font(bold=True, size=14, color=AZUL)
    for linha in cabecalho:
        ws.append([linha])
        ws.cell(row=ws.max_row, column=1).font = Font(color="475569")
    ws.append([])
    topo = ws.max_row + 1
    ws.append([c.titulo for c in colunas])
    for i, c in enumerate(colunas, 1):
        cel = ws.cell(row=topo, column=i)
        cel.font = Font(bold=True, color="FFFFFF")
        cel.fill = PatternFill("solid", fgColor=AZUL)
        cel.alignment = Alignment(horizontal="left" if c.tipo == "texto" else "right", vertical="center")
        ws.column_dimensions[get_column_letter(i)].width = c.largura
    formatos = {"dinheiro": '"R$" #,##0.00', "inteiro": "#,##0", "decimal": "#,##0.##", "pct": '+0.0"%";-0.0"%";0.0"%"'}
    for l in linhas:
        ws.append([_seguro(l.get(c.chave)) for c in colunas])
        for i, c in enumerate(colunas, 1):
            cel = ws.cell(row=ws.max_row, column=i)
            if c.tipo in formatos:
                cel.number_format = formatos[c.tipo]
                cel.alignment = Alignment(horizontal="right")
    ws.freeze_panes = ws.cell(row=topo + 1, column=1)
    if linhas:
        ws.auto_filter.ref = f"A{topo}:{get_column_letter(len(colunas))}{topo + len(linhas)}"
    saida = BytesIO()
    wb.save(saida)
    return saida.getvalue()


def _pdf(titulo: str, cabecalho: list[str], colunas: list[Coluna], linhas: list[dict]) -> bytes:
    colunas = [c for c in colunas if c.pdf]
    saida = BytesIO()
    doc = SimpleDocTemplate(saida, pagesize=landscape(A4), leftMargin=12 * mm, rightMargin=12 * mm,
                            topMargin=12 * mm, bottomMargin=14 * mm, title=titulo)
    h = ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=15, textColor=colors.HexColor("#" + AZUL), spaceAfter=3)
    s = ParagraphStyle("s", fontName="Helvetica", fontSize=9, textColor=colors.HexColor("#475569"), leading=12)
    cel = ParagraphStyle("c", fontName="Helvetica", fontSize=8, leading=10)
    cab = ParagraphStyle("cab", parent=cel, fontName="Helvetica-Bold", textColor=colors.white)
    cab_d = ParagraphStyle("cabd", parent=cab, alignment=2)
    cel_d = ParagraphStyle("celd", parent=cel, alignment=2)

    dados = [[Paragraph(escape(c.titulo), cab if c.tipo == "texto" else cab_d) for c in colunas]]
    for l in linhas:
        dados.append([Paragraph(escape(_texto(l.get(c.chave), c.tipo)), cel if c.tipo == "texto" else cel_d) for c in colunas])
    peso = [c.largura for c in colunas]
    total = landscape(A4)[0] - 24 * mm
    tabela = Table(dados, colWidths=[total * p / sum(peso) for p in peso], repeatRows=1)
    estilo = [
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#" + AZUL)),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LINEBELOW", (0, 1), (-1, -1), 0.25, colors.HexColor("#E8EDF5")),
    ]
    for i in range(2, len(dados), 2):
        estilo.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#F1F5F9")))
    tabela.setStyle(TableStyle(estilo))

    historia = [Paragraph(escape(titulo), h)] + [Paragraph(escape(x), s) for x in cabecalho] + [Spacer(1, 6 * mm)]
    historia.append(tabela if linhas else Paragraph("Sem dados para este filtro.", s))

    def rodape(canvas, d):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#64748B"))
        canvas.drawRightString(landscape(A4)[0] - 12 * mm, 7 * mm, f"Página {d.page}")
        canvas.drawString(12 * mm, 7 * mm, "Grupo Auto · uso interno")
        canvas.restoreState()

    doc.build(historia, onFirstPage=rodape, onLaterPages=rodape)
    return saida.getvalue()


def gerar(formato: str, titulo: str, cabecalho: list[str], colunas: list[Coluna], linhas: list[dict]) -> tuple[bytes, str]:
    """Devolve (bytes do arquivo, tipo de mídia)."""
    if formato == "xlsx":
        return _xlsx(titulo, cabecalho, colunas, linhas), MEDIA["xlsx"]
    if formato == "pdf":
        return _pdf(titulo, cabecalho, colunas, linhas), MEDIA["pdf"]
    raise ValueError(f"Formato desconhecido: {formato}")
