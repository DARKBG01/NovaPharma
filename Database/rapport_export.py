#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
rapport_export.py — Générateur PDF professionnel pour rapports.
"""

import logging
import os
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak,
)
from reportlab.lib.enums import TA_CENTER, TA_RIGHT

logger = logging.getLogger(__name__)

# Palette
PRIMARY  = colors.HexColor("#023E8A")
BLUE     = colors.HexColor("#0077B6")
CYAN     = colors.HexColor("#00B4D8")
DANGER   = colors.HexColor("#DC2626")
SUCCESS  = colors.HexColor("#16A34A")
WARNING  = colors.HexColor("#F4A261")
GREY     = colors.HexColor("#64748B")
LIGHT    = colors.HexColor("#F8FAFC")
BORDER   = colors.HexColor("#E2E8F0")


def _styles():
    base = getSampleStyleSheet()
    return {
        "h1": ParagraphStyle(
            "h1", parent=base["Heading1"],
            fontSize=20, leading=26, textColor=PRIMARY,
            fontName="Helvetica-Bold", spaceAfter=14),
        "h2": ParagraphStyle(
            "h2", parent=base["Heading2"],
            fontSize=13, leading=18, textColor=BLUE,
            fontName="Helvetica-Bold", spaceBefore=14, spaceAfter=8),
        "body": ParagraphStyle(
            "body", parent=base["BodyText"],
            fontSize=10, leading=14, textColor=colors.black),
        "kpi_label": ParagraphStyle(
            "kl", parent=base["Normal"],
            fontSize=9, textColor=GREY, alignment=TA_CENTER),
        "kpi_value": ParagraphStyle(
            "kv", parent=base["Normal"],
            fontSize=14, fontName="Helvetica-Bold",
            textColor=PRIMARY, alignment=TA_CENTER),
    }


def _table(data, col_widths=None, header_bg=PRIMARY):
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), header_bg),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, LIGHT]),
    ]))
    return t


def export_pdf(path: str, titre: str, sous_titre: str,
               sections: list, nom_entreprise: str = "NOVA PHARMA") -> bool:
    """Génère un PDF professionnel."""
    try:
        styles = _styles()
        doc = SimpleDocTemplate(
            path, pagesize=A4,
            leftMargin=2 * cm, rightMargin=2 * cm,
            topMargin=2 * cm, bottomMargin=2 * cm,
            title=titre, author=nom_entreprise)

        elements = []

        # ─── Couverture ───
        elements.append(Paragraph(nom_entreprise, styles["h1"]))
        elements.append(Paragraph(titre, ParagraphStyle(
            "t", parent=styles["h2"],
            fontSize=16, textColor=colors.black)))
        elements.append(Paragraph(sous_titre, ParagraphStyle(
            "s", parent=styles["body"],
            textColor=GREY, fontSize=11)))
        elements.append(Spacer(1, 14))

        # ─── Sections ───
        for section in sections:
            elements.append(Paragraph(section["titre"], styles["h2"]))

            if section.get("type") == "kpis":
                data = []
                for label, value in section["data"]:
                    data.append([
                        Paragraph(label, styles["kpi_label"]),
                        Paragraph(str(value), styles["kpi_value"]),
                    ])
                t = Table(data, colWidths=[7 * cm, 8 * cm])
                t.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
                    ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
                    ("TOPPADDING", (0, 0), (-1, -1), 10),
                ]))
                elements.append(t)

            elif section.get("type") == "table":
                data = [section["headers"]] + section["rows"]
                elements.append(_table(
                    data,
                    col_widths=section.get("col_widths")))

            elements.append(Spacer(1, 14))

        # ─── Pied ───
        elements.append(Spacer(1, 20))
        elements.append(Paragraph(
            f"Document généré le "
            f"{datetime.now().strftime('%d/%m/%Y à %H:%M')}",
            ParagraphStyle("f", parent=styles["body"],
                           fontSize=8, textColor=GREY,
                           alignment=TA_CENTER)))

        doc.build(elements)
        logger.info("PDF rapport généré : %s", path)
        return True

    except Exception:
        logger.exception("Erreur export PDF")
        return False

# ══════════════════════════════════════════════════════════════════
# Export CSV
# ══════════════════════════════════════════════════════════════════
def export_csv(path: str, headers: list, rows: list[list]) -> bool:
    """
    Exporte une liste de lignes vers un fichier CSV (UTF-8 BOM pour Excel).

    Args:
        path    : chemin de destination
        headers : liste des titres de colonnes
        rows    : liste de listes (une par ligne de données)

    Retourne True si succès, False sinon.
    """
    import csv
    try:
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(headers)
            w.writerows(rows)
        logger.info("CSV exporté : %s (%d lignes)", path, len(rows))
        return True
    except Exception:
        logger.exception("Erreur export CSV : %s", path)
        return False


# ══════════════════════════════════════════════════════════════════
# Export Excel
# ══════════════════════════════════════════════════════════════════
def export_excel(path: str, sheets: dict) -> bool:
    """
    Exporte plusieurs feuilles vers un classeur Excel.

    Args:
        path   : chemin de destination (.xlsx)
        sheets : dict {nom_feuille: {"headers": [...], "rows": [[...], ...]}}

    Retourne True si succès, False sinon.
    """
    try:
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, PatternFill, Alignment
        except ImportError:
            logger.error(
                "openpyxl non installé — pip install openpyxl")
            return False

        wb = Workbook()
        # Supprime la feuille par défaut
        wb.remove(wb.active)

        for sheet_name, data in sheets.items():
            # Excel limite le nom à 31 caractères
            safe_name = str(sheet_name)[:31] or "Sheet"
            ws = wb.create_sheet(safe_name)

            headers = data.get("headers", [])
            rows = data.get("rows", [])

            # ─── En-têtes stylés ───
            ws.append(headers)
            for cell in ws[1]:
                cell.font = Font(bold=True, color="FFFFFF", size=11)
                cell.fill = PatternFill(
                    "solid", fgColor="023E8A")  # bleu primaire
                cell.alignment = Alignment(
                    horizontal="center", vertical="center")

            # ─── Données ───
            for row in rows:
                ws.append(row)

            # ─── Ajustement auto des colonnes ───
            for col in ws.columns:
                max_len = 10
                for cell in col:
                    v = cell.value
                    if v is not None:
                        max_len = max(max_len, len(str(v)))
                col_letter = col[0].column_letter
                ws.column_dimensions[col_letter].width = min(
                    max_len + 2, 40)

            # ─── Figer la ligne d'en-tête ───
            ws.freeze_panes = "A2"

        wb.save(path)
        logger.info(
            "Excel exporté : %s (%d feuille(s))", path, len(sheets))
        return True

    except Exception:
        logger.exception("Erreur export Excel : %s", path)
        return False

# ══════════════════════════════════════════════════════════════════
# Export PDF — Évaluation de stock (en-tête 2 niveaux)
# ══════════════════════════════════════════════════════════════════
def export_evaluation_stock_pdf(path: str, data: list,
                                 debut: str = "", fin: str = "",
                                 devise: str = "FC",
                                 nom_entreprise: str = "NOVA PHARMA") -> bool:
    """
    Génère un PDF d'évaluation de stock avec en-tête à 2 niveaux :
       ARTICLE | DATE ENTREE (Date|Qté|P.U|P.T) | SORTIE (...) | STOCK RESTANT (...)
    """
    try:
        from reportlab.lib.styles import ParagraphStyle
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer

        doc = SimpleDocTemplate(
            path, pagesize=A4,
            leftMargin=0.9 * cm, rightMargin=0.9 * cm,
            topMargin=1.2 * cm, bottomMargin=1.2 * cm,
            title="Évaluation de stock", author=nom_entreprise)

        elements = []

        # ─── Titre ───
        titre = "EVALUATION DE STOCK"
        if debut and fin:
            titre += f" DU {debut} AU {fin}"

        titre_style = ParagraphStyle(
            "tstock", fontSize=14, leading=18,
            textColor=colors.black, fontName="Helvetica-Bold",
            alignment=TA_CENTER, spaceAfter=10)
        elements.append(Paragraph(titre, titre_style))
        elements.append(Spacer(1, 6))

        # ─── Formatage numérique (virgule, 3 décimales) ───
        def fmt(v):
            try:
                return f"{float(v):.3f}".replace(".", ",")
            except Exception:
                return "—"

        # ─── En-têtes ───
        header_row1 = [
            "",  # ARTICLE (spanned)
            "DATE ENTREE", "", "", "",
            "SORTIE", "", "", "",
            "STOCK RESTANT", "", "", "",
        ]
        header_row2 = [
            "ARTICLE",
            "DATE", "Qté", "P.U", "P.T",
            "DATE", "Qté", "P.U", "P.T",
            "DATE", "Qté", "P.U", "P.T",
        ]

        rows = [header_row1, header_row2]

        for item in data:
            rows.append([
                item["nom"] or "—",
                item["entree_date"],
                str(item["entree_qte"]) if item["entree_qte"] else "—",
                fmt(item["entree_pu"]) if item["entree_pu"] else "—",
                fmt(item["entree_pt"]) if item["entree_pt"] else "—",
                item["sortie_date"],
                str(item["sortie_qte"]) if item["sortie_qte"] else "—",
                fmt(item["sortie_pu"]) if item["sortie_pu"] else "—",
                fmt(item["sortie_pt"]) if item["sortie_pt"] else "—",
                item["restant_date"],
                str(item["restant_qte"]) if item["restant_qte"] else "—",
                fmt(item["restant_pu"]) if item["restant_pu"] else "—",
                fmt(item["restant_pt"]) if item["restant_pt"] else "—",
            ])

        # Largeurs (total ~19.2 cm)
        col_widths = [
            3.4 * cm,                                  # ARTICLE
            1.5 * cm, 1.0 * cm, 1.4 * cm, 1.5 * cm,    # ENTRÉE
            1.5 * cm, 1.0 * cm, 1.4 * cm, 1.5 * cm,    # SORTIE
            1.5 * cm, 1.0 * cm, 1.4 * cm, 1.5 * cm,    # RESTANT
        ]

        tbl = Table(rows, colWidths=col_widths, repeatRows=2)

        style_cmds = [
            # Fusion des en-têtes
            ("SPAN", (0, 0), (0, 1)),      # ARTICLE
            ("SPAN", (1, 0), (4, 0)),      # DATE ENTREE
            ("SPAN", (5, 0), (8, 0)),      # SORTIE
            ("SPAN", (9, 0), (12, 0)),     # STOCK RESTANT

            # Style des en-têtes
            ("BACKGROUND", (0, 0), (-1, 1),
             colors.HexColor("#d0d0d0")),
            ("FONTNAME", (0, 0), (-1, 1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 1), 7),
            ("ALIGN", (0, 0), (-1, 1), "CENTER"),
            ("VALIGN", (0, 0), (-1, 1), "MIDDLE"),

            # Style des données
            ("FONTSIZE", (0, 2), (-1, -1), 7),
            ("ALIGN", (1, 2), (-1, -1), "CENTER"),
            ("VALIGN", (0, 2), (-1, -1), "MIDDLE"),

            # Grille
            ("GRID", (0, 0), (-1, -1), 0.3,
             colors.HexColor("#888888")),

            # Padding
            ("LEFTPADDING", (0, 0), (-1, -1), 2),
            ("RIGHTPADDING", (0, 0), (-1, -1), 2),
            ("TOPPADDING", (0, 0), (-1, -1), 2),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ]

        # Alternance des lignes
        for i in range(2, len(rows)):
            if i % 2 == 0:
                style_cmds.append(
                    ("BACKGROUND", (0, i), (-1, i),
                     colors.HexColor("#f9f9f9")))

        tbl.setStyle(TableStyle(style_cmds))
        elements.append(tbl)

        # ─── Pied ───
        elements.append(Spacer(1, 10))
        elements.append(Paragraph(
            f"Document généré le "
            f"{datetime.now().strftime('%d/%m/%Y à %H:%M')}",
            ParagraphStyle("f", fontSize=8, textColor=GREY,
                           alignment=TA_CENTER)))

        doc.build(elements)
        logger.info("PDF évaluation stock généré : %s", path)
        return True

    except Exception:
        logger.exception("Erreur export PDF évaluation stock")
        return False