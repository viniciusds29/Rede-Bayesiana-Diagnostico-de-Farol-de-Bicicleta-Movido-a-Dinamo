"""Gera docs/relatorio_completo.pdf e docs/relatorio_completo.docx a partir dos
arquivos Markdown de docs/ (relatorio.md, solucao.md, cpts.md).

Uso:  python gerar_projeto.py
Requer (opcional): pip install reportlab python-docx
Para acentos e símbolos matemáticos no PDF usa a fonte DejaVu, se encontrada
no sistema; caso contrário, cai para Helvetica (símbolos podem não aparecer).
"""
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
DOCS = RAIZ / "docs"
FONTES = ["relatorio.md", "solucao.md", "cpts.md"]


def ler_blocos():
    """Converte o Markdown em blocos: (tipo, conteúdo)."""
    blocos = []
    for nome in FONTES:
        linhas = (DOCS / nome).read_text(encoding="utf-8").splitlines()
        i = 0
        while i < len(linhas):
            ln = linhas[i]
            if ln.startswith("```"):
                cod = []
                i += 1
                while i < len(linhas) and not linhas[i].startswith("```"):
                    cod.append(linhas[i]); i += 1
                blocos.append(("code", "\n".join(cod)))
            elif ln.startswith("|"):
                tab = []
                while i < len(linhas) and linhas[i].startswith("|"):
                    cel = [c.strip().replace(r"\|", "|") for c in re.split(r"(?<!\\)\|", linhas[i].strip().strip("|"))]
                    if not all(re.fullmatch(r":?-+:?", c) for c in cel):
                        tab.append(cel)
                    i += 1
                blocos.append(("table", tab)); continue
            elif ln.startswith("#"):
                nivel = len(ln) - len(ln.lstrip("#"))
                blocos.append((f"h{min(nivel, 3)}", ln.lstrip("#").strip()))
            elif ln.startswith("- ") or re.match(r"\d+\. ", ln):
                blocos.append(("li", ln))
            elif re.match(r"!\[.*\]\(.+\)", ln.strip()):
                m = re.match(r"!\[(.*)\]\((.+)\)", ln.strip())
                blocos.append(("img", (m.group(1), DOCS / m.group(2))))
            elif ln.strip():
                par = [ln.strip()]       # junta linhas consecutivas do mesmo parágrafo
                while (i + 1 < len(linhas) and linhas[i + 1].strip()
                       and not re.match(r"(```|\||#|- |\d+\. |!\[)", linhas[i + 1])):
                    i += 1
                    par.append(linhas[i].strip())
                blocos.append(("p", " ".join(par)))
            i += 1
    return blocos


def limpo(t):
    return re.sub(r"[`*]", "", t)


def gerar_docx(blocos):
    from docx import Document
    from docx.shared import Inches, Pt
    doc = Document()
    for tipo, c in blocos:
        if tipo in ("h1", "h2", "h3"):
            doc.add_heading(limpo(c), level=int(tipo[1]) - 1 if tipo == "h1" else int(tipo[1]) - 1)
        elif tipo == "p":
            doc.add_paragraph(limpo(c))
        elif tipo == "li":
            doc.add_paragraph(limpo(re.sub(r"^(- |\d+\. )", "", c)), style="List Bullet")
        elif tipo == "img":
            doc.add_picture(str(c[1]), width=Inches(5.2))
        elif tipo == "code":
            p = doc.add_paragraph()
            r = p.add_run(c); r.font.name = "Courier New"; r.font.size = Pt(9)
        elif tipo == "table":
            t = doc.add_table(rows=len(c), cols=len(c[0])); t.style = "Table Grid"
            for a, linha in enumerate(c):
                for b, cel in enumerate(linha[:len(c[0])]):
                    t.cell(a, b).text = limpo(cel)
            doc.add_paragraph()
    destino = DOCS / "relatorio_completo.docx"
    doc.save(destino)
    return destino


def gerar_pdf(blocos):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import Image, Paragraph, Preformatted, SimpleDocTemplate, Spacer, Table, TableStyle
    from xml.sax.saxutils import escape

    base, mono = "Helvetica", "Courier"
    for d in ("/usr/share/fonts/truetype/dejavu", "C:/Windows/Fonts", "/Library/Fonts"):
        if (Path(d) / "DejaVuSans.ttf").exists() and (Path(d) / "DejaVuSansMono.ttf").exists():
            pdfmetrics.registerFont(TTFont("DejaVu", str(Path(d) / "DejaVuSans.ttf")))
            pdfmetrics.registerFont(TTFont("DejaVuMono", str(Path(d) / "DejaVuSansMono.ttf")))
            base, mono = "DejaVu", "DejaVuMono"
            break
    ss = getSampleStyleSheet()
    normal = ParagraphStyle("n", parent=ss["Normal"], fontName=base, fontSize=10, leading=14, spaceAfter=4)
    hs = {f"h{n}": ParagraphStyle(f"h{n}", parent=normal, fontSize=s, leading=s + 4, spaceBefore=10, spaceAfter=6)
          for n, s in ((1, 17), (2, 13), (3, 11))}
    codigo = ParagraphStyle("c", parent=normal, fontName=mono, fontSize=8, leading=10)
    cel_st = ParagraphStyle("t", parent=normal, fontSize=8.5, leading=11, spaceAfter=0)

    def inline(t):
        t = escape(t)
        t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
        return re.sub(r"`(.+?)`", rf'<font name="{mono}">\1</font>', t)

    historia = []
    for tipo, c in blocos:
        if tipo in hs:
            historia.append(Paragraph(inline(c), hs[tipo]))
        elif tipo == "p":
            historia.append(Paragraph(inline(c), normal))
        elif tipo == "li":
            historia.append(Paragraph(inline(re.sub(r"^- ", "• ", c)), normal))
        elif tipo == "img":
            from reportlab.lib.utils import ImageReader
            iw, ih = ImageReader(str(c[1])).getSize()
            larg = 335
            historia += [Image(str(c[1]), width=larg, height=larg * ih / iw), Spacer(1, 6)]
        elif tipo == "code":
            historia.append(Preformatted(c, codigo)); historia.append(Spacer(1, 6))
        elif tipo == "table":
            dados = [[Paragraph(inline(x), cel_st) for x in linha] for linha in c]
            t = Table(dados, repeatRows=1)
            t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                                   ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8E8E8")),
                                   ("VALIGN", (0, 0), (-1, -1), "TOP")]))
            historia += [t, Spacer(1, 8)]
    destino = DOCS / "relatorio_completo.pdf"
    SimpleDocTemplate(str(destino), pagesize=A4, leftMargin=50, rightMargin=50,
                      topMargin=50, bottomMargin=50, title="Trabalho B - Rede Bayesiana").build(historia)
    return destino


if __name__ == "__main__":
    blocos = ler_blocos()
    for gerador in (gerar_pdf, gerar_docx):
        try:
            print("Gerado:", gerador(blocos).relative_to(RAIZ))
        except ImportError as e:
            print(f"Pulado ({gerador.__name__}): falta {e.name}. Instale reportlab e python-docx.")
