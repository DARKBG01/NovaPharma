#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Setting_blf_detail.py — Détail d'un BLF + validation + annulation + impression
===============================================================================
Utilise Interface_blf_detail.py (généré depuis Setting_blf_detail.ui)
"""

import logging
import os
from datetime import datetime

from PySide6 import QtWidgets, QtGui, QtCore
from PySide6.QtCore import Qt

from Client.api_singleton import get_api, is_client_mode
from Database import db
from Interface_blf_detail import Ui_Dialog
from Ui_helpers import setup_blf_detail_table

logger = logging.getLogger(__name__)


class Setting_blf_detail(QtWidgets.QDialog, Ui_Dialog):

    blf_updated = QtCore.Signal(str)  # blf_id

    def __init__(self, parent=None, blf_id: str = None,
                 user_id: str = None, user_name: str = "",
                 role: str = "ADMIN"):
        super().__init__(parent)
        self.setupUi(self)

        setup_blf_detail_table(self.table_lignes)

        self.blf_id = blf_id
        self.user_id = user_id
        self.user_name = user_name or "Utilisateur"
        self.role = (role or "UTILISATEUR").upper()

        self._blf = None
        self._lignes = []

        # Signaux
        self.btn_close.clicked.connect(self.reject)
        self.btn_validate_blf.clicked.connect(self._on_validate_blf)
        self.btn_cancel_blf.clicked.connect(self._on_cancel_blf)
        self.btn_print_blf.clicked.connect(self._on_print_blf)

        # Charge et affiche
        self._load_data()
        self._refresh()

    # ══════════════════════════════════════════════════════════════
    def _load_data(self):
        try:
            if is_client_mode():
                api = get_api()
                if api is None:
                    self._blf = None
                    return
                data = api.get_blf(self.blf_id)
                self._blf = data
                self._lignes = data.get("lignes", []) or []
                return
            # ─── Mode local ───
            row = db.query_one(
                "SELECT * FROM BonLivraison WHERE id = ? LIMIT 1",
                (self.blf_id,))
            self._blf = dict(row) if row else None

            if self._blf:
                rows = db.query(
                    """SELECT * FROM LigneBonLivraison
                       WHERE blf_id = ? ORDER BY rowid ASC""",
                    (self.blf_id,))
                self._lignes = [dict(r) for r in rows]
        except Exception:
            logger.exception("Erreur chargement BLF")

    def _refresh(self):
        if not self._blf:
            self.header_numero.setText("BLF introuvable")
            self.header_sub.setText("—")
            self.btn_validate_blf.setEnabled(False)
            self.btn_cancel_blf.setEnabled(False)
            self.btn_print_blf.setEnabled(False)
            return

        blf = self._blf

        # Header
        self.header_numero.setText(f"BLF {blf['numero_blf']}")
        four = blf.get("fournisseur_nom") or "Sans fournisseur"
        self.header_sub.setText(
            f"{four} · {blf.get('date_livraison', '—')}")

        # Statut badge
        statut = blf["statut"]
        if statut == "VALIDEE":
            self.statut_badge.setText("✓ VALIDÉE")
            self.statut_badge.setStyleSheet("""
                background-color: #dcfce7;
                color: #15803d;
                font-size: 11px;
                font-weight: 800;
                letter-spacing: 1px;
                border-radius: 10px;
                padding: 8px 16px;
            """)
        elif statut == "ANNULEE":
            self.statut_badge.setText("✗ ANNULÉE")
            self.statut_badge.setStyleSheet("""
                background-color: #fee2e2;
                color: #991b1b;
                font-size: 11px;
                font-weight: 800;
                letter-spacing: 1px;
                border-radius: 10px;
                padding: 8px 16px;
            """)
        else:
            self.statut_badge.setText("● BROUILLON")
            self.statut_badge.setStyleSheet("""
                background-color: #fef3c7;
                color: #92400e;
                font-size: 11px;
                font-weight: 800;
                letter-spacing: 1px;
                border-radius: 10px;
                padding: 8px 16px;
            """)

        # Métadonnées
        self.val_fournisseur.setText(four)
        self.val_ref_ext.setText(blf.get("reference_externe") or "—")
        self.val_date.setText(blf.get("date_livraison") or "—")
        self.val_created.setText(
            f"{blf.get('created_by_name') or '—'} · "
            f"{blf.get('created_at') or '—'}")
        self.val_validated.setText(
            f"{blf.get('validated_by_name') or '—'} · "
            f"{blf.get('validated_at') or '—'}"
            if blf.get('validated_at') else "—")
        self.val_cancelled.setText(
            f"{blf.get('cancelled_by_name') or '—'} · "
            f"{blf.get('cancelled_at') or '—'}"
            if blf.get('cancelled_at') else "—")

        # Lignes
        self._populate_lignes()

        # Totaux
        self.val_nb_articles.setText(f"{blf['nb_articles']} article(s)")
        self.val_nb_unites.setText(f"{blf['nb_unites']} unité(s)")
        self.total_value.setText(
            f"{blf['total_achat']:,.0f} FC".replace(",", " "))

        # Notes
        if blf.get("notes"):
            self.notes_text.setText(blf["notes"])
            self.notes_wrap.setVisible(True)
        else:
            self.notes_wrap.setVisible(False)

        # Motif annulation
        if blf.get("motif_annulation"):
            self.motif_text.setText(blf["motif_annulation"])
            self.motif_wrap.setVisible(True)
        else:
            self.motif_wrap.setVisible(False)

        # Boutons selon statut + rôle
        can_validate = (statut == "BROUILLON" and self.role == "ADMIN")
        can_cancel = (statut == "VALIDEE" and self.role == "ADMIN")

        self.btn_validate_blf.setVisible(can_validate)
        self.btn_cancel_blf.setVisible(can_cancel)

        # Impression toujours disponible (y compris BLF annulé)
        self.btn_print_blf.setEnabled(True)

    def _populate_lignes(self):
        t = self.table_lignes
        t.setRowCount(0)
        t.setRowCount(len(self._lignes))

        font_bold = QtGui.QFont("Segoe UI", 10, QtGui.QFont.Bold)
        font_mono = QtGui.QFont("Courier New", 9)

        for i, l in enumerate(self._lignes):
            # Code
            item0 = QtWidgets.QTableWidgetItem(l["produit_id"] or "—")
            item0.setFont(font_mono)
            item0.setForeground(QtGui.QColor("#94a3b8"))
            t.setItem(i, 0, item0)

            # Nom
            item1 = QtWidgets.QTableWidgetItem(l["produit_nom"])
            item1.setFont(font_bold)
            t.setItem(i, 1, item1)

            # Qté
            item2 = QtWidgets.QTableWidgetItem(str(l["quantite"]))
            item2.setForeground(QtGui.QColor("#0077B6"))
            item2.setFont(font_bold)
            item2.setTextAlignment(Qt.AlignCenter)
            t.setItem(i, 2, item2)

            # Prix achat
            item3 = QtWidgets.QTableWidgetItem(
                f"{float(l['prix_achat_unitaire'] or 0):.2f} FC")
            item3.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            t.setItem(i, 3, item3)

            # Prix vente
            item4 = QtWidgets.QTableWidgetItem(
                f"{float(l['prix_vente_unitaire'] or 0):.2f} FC")
            item4.setForeground(QtGui.QColor("#16A34A"))
            item4.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            t.setItem(i, 4, item4)

            # Total
            item5 = QtWidgets.QTableWidgetItem(
                f"{float(l['total_ligne'] or 0):,.2f} FC".replace(",", " "))
            item5.setForeground(QtGui.QColor("#023E8A"))
            item5.setFont(font_bold)
            item5.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            t.setItem(i, 5, item5)

            # Stock avant → après
            sa = l.get("stock_avant")
            sp = l.get("stock_apres")
            if sa is not None and sp is not None and sa != sp:
                txt = f"{sa} → {sp}"
                color = "#16A34A" if sp > sa else "#DC2626"
            else:
                txt = "—"
                color = "#94a3b8"
            item6 = QtWidgets.QTableWidgetItem(txt)
            item6.setForeground(QtGui.QColor(color))
            item6.setFont(font_bold)
            item6.setTextAlignment(Qt.AlignCenter)
            t.setItem(i, 6, item6)

        setup_blf_detail_table(t)

    # ══════════════════════════════════════════════════════════════
    # IMPRESSION DU BLF
    # ══════════════════════════════════════════════════════════════
    def _on_print_blf(self, *_):
        """Génère le PDF du BLF et l'envoie à l'imprimante 'report'."""
        if not self._blf:
            return

        try:
            from Database import printer_manager

            pdf_path = self._generate_blf_pdf()
            if not pdf_path or not os.path.isfile(pdf_path):
                QtWidgets.QMessageBox.warning(
                    self, "Impression",
                    "Impossible de générer le PDF du BLF.")
                return

            ok = printer_manager.print_pdf_silent(pdf_path, kind="report")
            if ok:
                logger.info(
                    "BLF imprimé : %s → %s",
                    self._blf["numero_blf"], pdf_path)
                QtWidgets.QMessageBox.information(
                    self, "Impression",
                    "Le BLF a été envoyé à l'imprimante.\n\n"
                    f"Fichier : {pdf_path}")
            else:
                QtWidgets.QMessageBox.warning(
                    self, "Impression",
                    "L'impression a échoué.\n\n"
                    "Vérifiez qu'une imprimante A4 est configurée "
                    "dans les paramètres (rapports).\n\n"
                    f"PDF conservé : {pdf_path}")
        except Exception as e:
            logger.exception("Erreur impression BLF")
            QtWidgets.QMessageBox.critical(
                self, "Erreur",
                f"Erreur lors de l'impression :\n{e}")

    def _generate_blf_pdf(self) -> str:
        """Génère un PDF A4 stylisé du BLF et retourne son chemin."""
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.units import mm
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.platypus import (
            SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        )
        from reportlab.lib.enums import TA_RIGHT, TA_CENTER

        if not self._blf:
            return ""

        blf = self._blf

        # Dossier de sortie : ~/NovaPharma/prints
        out_dir = os.path.join(
            os.path.expanduser("~"), "NovaPharma", "prints")
        os.makedirs(out_dir, exist_ok=True)

        safe_num = (blf.get("numero_blf") or "BLF")\
            .replace("/", "_").replace("\\", "_")
        pdf_path = os.path.join(out_dir, f"BLF_{safe_num}.pdf")

        doc = SimpleDocTemplate(
            pdf_path, pagesize=A4,
            leftMargin=15 * mm, rightMargin=15 * mm,
            topMargin=15 * mm, bottomMargin=15 * mm,
            title=f"BLF {blf.get('numero_blf', '')}",
            author="NovaPharma",
        )

        styles = getSampleStyleSheet()
        story = []

        # ─── Styles ───
        h_title = ParagraphStyle(
            'hTitle', parent=styles['Normal'], fontSize=16,
            textColor=colors.white, fontName='Helvetica-Bold')
        h_sub = ParagraphStyle(
            'hSub', parent=styles['Normal'], fontSize=9,
            textColor=colors.HexColor("#CAF0F8"))
        h_num = ParagraphStyle(
            'hNum', parent=styles['Normal'], fontSize=16,
            textColor=colors.white, fontName='Helvetica-Bold',
            alignment=TA_RIGHT)
        h_date = ParagraphStyle(
            'hDate', parent=styles['Normal'], fontSize=9,
            textColor=colors.HexColor("#CAF0F8"), alignment=TA_RIGHT)

        key_style = ParagraphStyle(
            'key', parent=styles['Normal'], fontSize=7,
            textColor=colors.HexColor("#94a3b8"),
            fontName='Helvetica-Bold')
        val_style = ParagraphStyle(
            'val', parent=styles['Normal'], fontSize=10,
            textColor=colors.HexColor("#0f172a"),
            fontName='Helvetica-Bold')

        th_style = ParagraphStyle(
            'th', parent=styles['Normal'], fontSize=7,
            textColor=colors.HexColor("#94a3b8"),
            fontName='Helvetica-Bold')
        td_style = ParagraphStyle(
            'td', parent=styles['Normal'], fontSize=8,
            textColor=colors.HexColor("#334155"))
        td_bold = ParagraphStyle(
            'tdB', parent=td_style, fontName='Helvetica-Bold')

        info_style = ParagraphStyle(
            'info', parent=styles['Normal'], fontSize=9,
            textColor=colors.HexColor("#1e40af"),
            fontName='Helvetica-Bold')
        total_style = ParagraphStyle(
            'total', parent=styles['Normal'], fontSize=14,
            textColor=colors.HexColor("#023E8A"),
            fontName='Helvetica-Bold', alignment=TA_RIGHT)

        footer_style = ParagraphStyle(
            'footer', parent=styles['Normal'], fontSize=7,
            textColor=colors.HexColor("#94a3b8"), alignment=TA_CENTER)

        # ─── Bandeau header ───
        header_data = [
            [Paragraph("NOVA PHARMA", h_title),
             Paragraph(f"BLF {blf.get('numero_blf', '—')}", h_num)],
            [Paragraph("Gestion Pharmaceutique", h_sub),
             Paragraph(str(blf.get('date_livraison') or '—'), h_date)],
        ]
        header_tbl = Table(header_data, colWidths=[100 * mm, 80 * mm])
        header_tbl.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#0077B6")),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('LEFTPADDING', (0, 0), (-1, -1), 10),
            ('RIGHTPADDING', (0, 0), (-1, -1), 10),
            ('TOPPADDING', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 2),
            ('TOPPADDING', (0, 1), (-1, 1), 2),
            ('BOTTOMPADDING', (0, 1), (-1, 1), 10),
        ]))
        story.append(header_tbl)
        story.append(Spacer(1, 4 * mm))

        # ─── Badge statut ───
        statut = blf.get("statut", "BROUILLON")
        if statut == "VALIDEE":
            badge_txt, badge_color = "✓ VALIDÉE", "#dcfce7"
            badge_fg = colors.HexColor("#15803d")
        elif statut == "ANNULEE":
            badge_txt, badge_color = "✗ ANNULÉE", "#fee2e2"
            badge_fg = colors.HexColor("#991b1b")
        else:
            badge_txt, badge_color = "● BROUILLON", "#fef3c7"
            badge_fg = colors.HexColor("#92400e")

        badge_style = ParagraphStyle(
            'badge', parent=styles['Normal'], fontSize=10,
            textColor=badge_fg, fontName='Helvetica-Bold',
            alignment=TA_CENTER)
        badge_data = [[Paragraph(badge_txt, badge_style)]]
        badge_tbl = Table(badge_data, colWidths=[45 * mm], hAlign='LEFT')
        badge_tbl.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor(badge_color)),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ]))
        story.append(badge_tbl)
        story.append(Spacer(1, 4 * mm))

        # ─── Métadonnées ───
        meta_data = [
            [Paragraph("FOURNISSEUR", key_style),
             Paragraph("RÉFÉRENCE EXTERNE", key_style),
             Paragraph("DATE DE LIVRAISON", key_style)],
            [Paragraph(str(blf.get('fournisseur_nom') or "—"), val_style),
             Paragraph(str(blf.get('reference_externe') or "—"), val_style),
             Paragraph(str(blf.get('date_livraison') or "—"), val_style)],
            [Paragraph("CRÉÉ PAR", key_style),
             Paragraph("VALIDÉ PAR", key_style),
             Paragraph("ANNULÉ PAR", key_style)],
            [Paragraph(
                f"{blf.get('created_by_name') or '—'} · "
                f"{blf.get('created_at') or '—'}"
                if blf.get('created_at') else "—", td_style),
             Paragraph(
                f"{blf.get('validated_by_name') or '—'} · "
                f"{blf.get('validated_at') or '—'}"
                if blf.get('validated_at') else "—", td_style),
             Paragraph(
                f"{blf.get('cancelled_by_name') or '—'} · "
                f"{blf.get('cancelled_at') or '—'}"
                if blf.get('cancelled_at') else "—", td_style)],
        ]
        meta_tbl = Table(meta_data, colWidths=[60 * mm, 60 * mm, 60 * mm])
        meta_tbl.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 2),
            ('RIGHTPADDING', (0, 0), (-1, -1), 2),
            ('TOPPADDING', (0, 0), (-1, 0), 2),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 1),
            ('TOPPADDING', (0, 2), (-1, 2), 6),
            ('BOTTOMPADDING', (0, 2), (-1, 2), 1),
        ]))
        story.append(meta_tbl)
        story.append(Spacer(1, 5 * mm))

        # ─── Titre section lignes ───
        sec_style = ParagraphStyle(
            'sec', parent=styles['Normal'], fontSize=10,
            textColor=colors.HexColor("#334155"),
            fontName='Helvetica-Bold')
        story.append(Paragraph("DÉTAIL DES PRODUITS", sec_style))
        story.append(Spacer(1, 2 * mm))

        # ─── Tableau des lignes ───
        rows = [[
            Paragraph("CODE", th_style),
            Paragraph("PRODUIT", th_style),
            Paragraph("QTÉ", th_style),
            Paragraph("P. ACHAT", th_style),
            Paragraph("P. VENTE", th_style),
            Paragraph("TOTAL", th_style),
            Paragraph("STOCK", th_style),
        ]]

        for l in self._lignes:
            sa = l.get("stock_avant")
            sp = l.get("stock_apres")
            if sa is not None and sp is not None and sa != sp:
                stock_txt = f"{sa} → {sp}"
            else:
                stock_txt = "—"

            rows.append([
                Paragraph(str(l.get("produit_id") or "—"), td_style),
                Paragraph(str(l.get("produit_nom") or "—"), td_bold),
                Paragraph(str(l.get("quantite") or 0), td_bold),
                Paragraph(
                    f"{float(l.get('prix_achat_unitaire') or 0):,.0f} FC"
                    .replace(",", " "), td_style),
                Paragraph(
                    f"{float(l.get('prix_vente_unitaire') or 0):,.0f} FC"
                    .replace(",", " "), td_style),
                Paragraph(
                    f"{float(l.get('total_ligne') or 0):,.0f} FC"
                    .replace(",", " "), td_bold),
                Paragraph(stock_txt, td_style),
            ])

        col_widths = [
            18 * mm, 52 * mm, 12 * mm, 22 * mm,
            22 * mm, 24 * mm, 24 * mm]
        tbl = Table(rows, colWidths=col_widths, repeatRows=1)
        tbl.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0),
             colors.HexColor("#f8fafc")),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ALIGN', (2, 1), (5, -1), 'RIGHT'),
            ('ALIGN', (6, 1), (6, -1), 'CENTER'),
            ('LEFTPADDING', (0, 0), (-1, -1), 4),
            ('RIGHTPADDING', (0, 0), (-1, -1), 4),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('LINEBELOW', (0, 0), (-1, 0), 0.6,
             colors.HexColor("#e6ebf2")),
            ('LINEBELOW', (0, 1), (-1, -1), 0.25,
             colors.HexColor("#f1f5f9")),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#fbfcfe")]),
        ]))
        story.append(tbl)
        story.append(Spacer(1, 4 * mm))

        # ─── Totaux ───
        total_achat = float(blf.get("total_achat") or 0)
        totals_data = [[
            Paragraph(
                f"{blf.get('nb_articles', 0)} article(s) · "
                f"{blf.get('nb_unites', 0)} unité(s)", info_style),
            Paragraph(
                f"TOTAL ACHAT : {total_achat:,.0f} FC".replace(",", " "),
                total_style),
        ]]
        totals_tbl = Table(totals_data, colWidths=[90 * mm, 90 * mm])
        totals_tbl.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1),
             colors.HexColor("#eff6ff")),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        story.append(totals_tbl)

        # ─── Notes ───
        if blf.get("notes"):
            story.append(Spacer(1, 3 * mm))
            notes_style = ParagraphStyle(
                'notes', parent=styles['Normal'], fontSize=9,
                textColor=colors.HexColor("#854d0e"))
            notes_tbl = Table(
                [[Paragraph(
                    f"<b>Notes :</b> {blf['notes']}", notes_style)]],
                colWidths=[180 * mm])
            notes_tbl.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1),
                 colors.HexColor("#fefce8")),
                ('LEFTPADDING', (0, 0), (-1, -1), 8),
                ('RIGHTPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ]))
            story.append(notes_tbl)

        # ─── Motif annulation ───
        if blf.get("motif_annulation"):
            story.append(Spacer(1, 3 * mm))
            motif_style = ParagraphStyle(
                'motif', parent=styles['Normal'], fontSize=9,
                textColor=colors.HexColor("#991b1b"))
            motif_tbl = Table(
                [[Paragraph(
                    f"<b>Motif d'annulation :</b> "
                    f"{blf['motif_annulation']}", motif_style)]],
                colWidths=[180 * mm])
            motif_tbl.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1),
                 colors.HexColor("#fef2f2")),
                ('LEFTPADDING', (0, 0), (-1, -1), 8),
                ('RIGHTPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ]))
            story.append(motif_tbl)

        # ─── Footer ───
        story.append(Spacer(1, 10 * mm))
        story.append(Paragraph(
            f"Document généré le "
            f"{datetime.now().strftime('%d/%m/%Y à %H:%M')} "
            f"par {self.user_name} — NovaPharma",
            footer_style))

        doc.build(story)
        return pdf_path

    # ══════════════════════════════════════════════════════════════
    def _on_validate_blf(self):
        """Valide un BLF en brouillon."""
        if not self._blf:
            return

        rep = QtWidgets.QMessageBox.question(
            self, "Validation du BLF",
            f"Valider le BLF <b>{self._blf['numero_blf']}</b> ?<br><br>"
            f"Cette action va <b>ajouter</b> {self._blf['nb_unites']} "
            "unité(s) au stock.<br>"
            "<b>Action réversible</b> (annulation possible).",
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
            QtWidgets.QMessageBox.No)

        if rep != QtWidgets.QMessageBox.Yes:
            return

        # ═══════════════════════════════════════════════════════════
        # MODE CLIENT → API
        # ═══════════════════════════════════════════════════════════
        if is_client_mode():
            try:
                api = get_api()
                if api is None:
                    raise RuntimeError("API non initialisée")

                api.valider_blf(self.blf_id)
                logger.info(
                    "BLF validé (API) : %s",
                    self._blf["numero_blf"])
                QtWidgets.QMessageBox.information(
                    self, "BLF validé",
                    "Le BLF a été validé et le stock mis à jour.")
                self.blf_updated.emit(self.blf_id)
                self._load_data()
                self._refresh()
                return
            except Exception as e:
                logger.exception("Erreur validation BLF (API)")
                QtWidgets.QMessageBox.critical(
                    self, "Erreur",
                    f"Impossible de valider le BLF :\n{e}")
                return

        # ═══ MODE AUTONOME / SERVEUR → DB locale ═══
        from Database import audit
        try:
            avant_blf = audit.snapshot(
                "BonLivraison", "id", self.blf_id)

            with db.transaction():
                now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                db.execute("""
                    UPDATE BonLivraison
                    SET statut = 'VALIDEE',
                        validated_by = ?,
                        validated_by_name = ?,
                        validated_at = ?
                    WHERE id = ? AND statut = 'BROUILLON'
                """, (self.user_id, self.user_name, now, self.blf_id))

                lignes_db = db.query(
                    """SELECT * FROM LigneBonLivraison
                       WHERE blf_id = ?""",
                    (self.blf_id,))

                for l in lignes_db:
                    code_ref = l["produit_id"]
                    if not code_ref:
                        continue

                    row_p = db.query_one(
                        "SELECT Quantite FROM produits "
                        "WHERE Code_reference = ? LIMIT 1",
                        (code_ref,))
                    if not row_p:
                        continue

                    stock_avant = int(row_p["Quantite"] or 0)
                    stock_apres = stock_avant + l["quantite"]

                    db.execute("""
                        UPDATE LigneBonLivraison
                        SET stock_avant = ?, stock_apres = ?
                        WHERE id = ?
                    """, (stock_avant, stock_apres, l["id"]))

                    db.execute("""
                        UPDATE produits
                        SET Quantite = ?, Prix_achat = ?,
                            Prix_vente = ?, Prix_unitaire = ?
                        WHERE Code_reference = ?
                    """, (stock_apres,
                          float(l["prix_achat_unitaire"] or 0),
                          float(l["prix_vente_unitaire"] or 0),
                          float(l["prix_vente_unitaire"] or 0),
                          code_ref))

                    uid_valide = None
                    if self.user_id:
                        try:
                            if db.query_one(
                                    "SELECT 1 FROM Utilisateur "
                                    "WHERE id = ? LIMIT 1",
                                    (self.user_id,)
                            ):
                                uid_valide = self.user_id
                        except Exception:
                            pass

                    db.execute("""
                        INSERT INTO MouvementStock
                        (id, produit_id, type, quantite,
                         stock_avant, stock_apres, motif, utilisateur_id)
                        VALUES (?,?,?,?,?,?,?,?)
                    """, (db.new_id(), code_ref, "ENTREE",
                          l["quantite"], stock_avant, stock_apres,
                          f"BLF {self._blf['numero_blf']} (validation)",
                          uid_valide))

            # ═══ AUDIT VALIDATION ═══
            try:
                apres_blf = audit.snapshot(
                    "BonLivraison", "id", self.blf_id)

                audit.log(
                    audit.ACTION_VALIDATION_BLF,
                    utilisateur_id=self.user_id,
                    utilisateur_name=self.user_name,
                    cible_type="BonLivraison",
                    cible_id=self.blf_id,
                    cible_nom=self._blf["numero_blf"],
                    details={
                        "nb_articles": self._blf.get("nb_articles", 0),
                        "nb_unites": self._blf.get("nb_unites", 0),
                        "total_achat": self._blf.get("total_achat", 0),
                    },
                    avant=avant_blf,
                    apres=apres_blf,
                )
            except Exception:
                logger.exception("Erreur audit validation BLF")

            logger.info("BLF validé : %s", self._blf["numero_blf"])
            QtWidgets.QMessageBox.information(
                self, "BLF validé",
                "Le BLF a été validé et le stock mis à jour.")

            self.blf_updated.emit(self.blf_id)
            self._load_data()
            self._refresh()

        except Exception as e:
            logger.exception("Erreur validation BLF")
            QtWidgets.QMessageBox.critical(
                self, "Erreur",
                f"Impossible de valider le BLF :\n{e}")

    def _on_cancel_blf(self):
        """Annule un BLF validé → rollback stock."""
        if not self._blf:
            return

        motif, ok = QtWidgets.QInputDialog.getText(
            self, "Annulation du BLF",
            "Motif de l'annulation (obligatoire) :",
            QtWidgets.QLineEdit.Normal,
            "")

        if not ok or not motif.strip():
            if ok:
                QtWidgets.QMessageBox.warning(
                    self, "Motif requis",
                    "Le motif d'annulation est obligatoire.")
            return

        motif = motif.strip()

        msg = (
            f"<b>Annuler le BLF {self._blf['numero_blf']} ?</b><br><br>"
            f"Cette action va <b>retirer</b> "
            f"{self._blf['nb_unites']} unité(s) du stock.<br><br>"
            f"<b>Motif :</b> {motif}<br><br>"
            "⚠ Cette action est <b>définitive</b>."
        )
        rep = QtWidgets.QMessageBox.question(
            self, "Confirmation", msg,
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
            QtWidgets.QMessageBox.No)

        if rep != QtWidgets.QMessageBox.Yes:
            return

        # ═══════════════════════════════════════════════════════════
        # MODE CLIENT → API
        # ═══════════════════════════════════════════════════════════
        if is_client_mode():
            try:
                api = get_api()
                if api is None:
                    raise RuntimeError("API non initialisée")

                api.annuler_blf(self.blf_id, motif)
                logger.info(
                    "BLF annulé (API) : %s — motif : %s",
                    self._blf["numero_blf"], motif)
                QtWidgets.QMessageBox.information(
                    self, "BLF annulé",
                    "Le BLF a été annulé et le stock a été restauré.")
                self.blf_updated.emit(self.blf_id)
                self._load_data()
                self._refresh()
                return
            except Exception as e:
                logger.exception("Erreur annulation BLF (API)")
                QtWidgets.QMessageBox.critical(
                    self, "Erreur",
                    f"Impossible d'annuler le BLF :\n{e}")
                return

        # ═══ MODE AUTONOME / SERVEUR → DB locale ═══
        from Database import audit
        try:
            avant_blf = audit.snapshot(
                "BonLivraison", "id", self.blf_id)

            with db.transaction():
                now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                db.execute("""
                    UPDATE BonLivraison
                    SET statut = 'ANNULEE',
                        cancelled_by = ?,
                        cancelled_by_name = ?,
                        cancelled_at = ?,
                        motif_annulation = ?
                    WHERE id = ? AND statut = 'VALIDEE'
                """, (self.user_id, self.user_name, now, motif,
                      self.blf_id))

                lignes_db = db.query(
                    """SELECT * FROM LigneBonLivraison
                       WHERE blf_id = ?""",
                    (self.blf_id,))

                for l in lignes_db:
                    code_ref = l["produit_id"]
                    if not code_ref:
                        continue

                    row_p = db.query_one(
                        "SELECT Quantite FROM produits "
                        "WHERE Code_reference = ? LIMIT 1",
                        (code_ref,))
                    if not row_p:
                        continue

                    stock_avant = int(row_p["Quantite"] or 0)
                    stock_apres = max(
                        0, stock_avant - l["quantite"])

                    db.execute("""
                        UPDATE produits SET Quantite = ?
                        WHERE Code_reference = ?
                    """, (stock_apres, code_ref))

                    uid_valide = None
                    if self.user_id:
                        try:
                            if db.query_one(
                                    "SELECT 1 FROM Utilisateur "
                                    "WHERE id = ? LIMIT 1",
                                    (self.user_id,)
                            ):
                                uid_valide = self.user_id
                        except Exception:
                            pass

                    db.execute("""
                        INSERT INTO MouvementStock
                        (id, produit_id, type, quantite,
                         stock_avant, stock_apres, motif, utilisateur_id)
                        VALUES (?,?,?,?,?,?,?,?)
                    """, (db.new_id(), code_ref, "ANNULATION",
                          -l["quantite"], stock_avant, stock_apres,
                          f"Annulation BLF {self._blf['numero_blf']} — "
                          f"{motif}",
                          uid_valide))

                    db.execute("""
                        INSERT INTO AjustementStock
                        (id, Code_reference, Nom_produit,
                         stock_avant, stock_apres, difference,
                         motif, utilisateur_id)
                        VALUES (?,?,?,?,?,?,?,?)
                    """, (db.new_id(), code_ref, l["produit_nom"],
                          stock_avant, stock_apres, -l["quantite"],
                          f"Annulation BLF {self._blf['numero_blf']}",
                          uid_valide))

            # ═══ AUDIT ANNULATION ═══
            try:
                apres_blf = audit.snapshot(
                    "BonLivraison", "id", self.blf_id)

                audit.log(
                    audit.ACTION_ANNULATION_BLF,
                    utilisateur_id=self.user_id,
                    utilisateur_name=self.user_name,
                    cible_type="BonLivraison",
                    cible_id=self.blf_id,
                    cible_nom=self._blf["numero_blf"],
                    details={
                        "motif": motif,
                        "stock_retire": self._blf.get("nb_unites", 0),
                    },
                    avant=avant_blf,
                    apres=apres_blf,
                )
            except Exception:
                logger.exception("Erreur audit annulation BLF")

            logger.info("BLF annulé : %s (motif: %s)",
                        self._blf["numero_blf"], motif)
            QtWidgets.QMessageBox.information(
                self, "BLF annulé",
                "Le BLF a été annulé et le stock a été restauré.")

            self.blf_updated.emit(self.blf_id)
            self._load_data()
            self._refresh()

        except Exception as e:
            logger.exception("Erreur annulation BLF")
            QtWidgets.QMessageBox.critical(
                self, "Erreur",
                f"Impossible d'annuler le BLF :\n{e}")