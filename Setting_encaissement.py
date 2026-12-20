#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Setting_encaissement.py — Dialogue de paiement (reçu / rendu).
==============================================================
S'ouvre AVANT la création de la facture.
Retourne un dict {devise, montant_recu, result} si Accepté.

🔒 Protection anti-double-validation :
   - Flag `_validated` : tout appel supplémentaire est ignoré
   - Enter → un seul chemin d'appel (bouton par défaut)
   - Confirmation QMessageBox avec focus sur « Oui, valider »

🎨 UI :
   - Spinbox sans flèches (style champ numérique pur)
   - Combobox avec chevron personnalisé (chevron-down.svg du RCC)
"""

import logging

from PySide6 import QtCore, QtGui, QtWidgets
from PySide6.QtCore import Qt

from Database import db, encaissement

logger = logging.getLogger(__name__)


class Setting_encaissement(QtWidgets.QDialog):
    """Dialogue de paiement avec protection anti-double-soumission."""

    def __init__(self, parent=None,
                 montant_facture: float = 0,
                 devise: str = "FC"):
        super().__init__(parent)

        self.montant_facture = float(montant_facture or 0)
        self.devise = devise or "FC"
        self.taux = float(db.get_config("taux_change", 2800.0))

        self._result = None

        # ─── 🔒 Flags anti-double-validation ───
        self._validating = False
        self._validated = False

        self.setWindowTitle("Encaissement")
        self.setModal(True)
        self.setMinimumWidth(560)
        self._build_ui()
        self._recalc()

        # ─── Focus sur la spinbox dès l'ouverture ───
        QtCore.QTimer.singleShot(0, self._focus_amount_input)

    # ══════════════════════════════════════════════════════════════
    def _focus_amount_input(self):
        """Place le focus + sélectionne le texte dans la spinbox."""
        try:
            self.input_recu.setFocus()
            self.input_recu.selectAll()
        except Exception:
            pass

    # ══════════════════════════════════════════════════════════════
    def _build_ui(self):
        self.setStyleSheet("""
            QDialog { background: #f0f4f8; }
            QLabel { color: #334155; background: transparent; font-size: 13px; }
            QLabel#lbl_big {
                color: #0f172a; font-size: 26px; font-weight: 800;
                letter-spacing: -0.5px;
            }
            QLabel#lbl_rendu {
                color: #16A34A; font-size: 24px; font-weight: 800;
            }
            QLabel#lbl_manque {
                color: #DC2626; font-size: 15px; font-weight: 700;
            }
            QFrame#card {
                background: #ffffff; border: 1px solid #e2e8f0;
                border-radius: 12px;
            }
            QFrame#rendu_card_ok {
                background: #dcfce7; border: 1.5px solid #86efac;
                border-radius: 12px;
            }
            QFrame#rendu_card_err {
                background: #fee2e2; border: 1.5px solid #fecaca;
                border-radius: 12px;
            }

            /* ══════════ CHAMPS ══════════ */
            QLineEdit, QSpinBox, QDoubleSpinBox {
                background: #f8fafc; border: 1.5px solid #e2e8f0;
                border-radius: 10px; padding: 10px 14px;
                font-size: 15px; color: #0f172a; min-height: 26px;
            }
            QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus {
                background: #ffffff; border: 2px solid #00B4D8;
            }
            QDoubleSpinBox {
                font-size: 18px; font-weight: 700;
                qproperty-alignment: AlignRight;
            }

            /* ─── Retire les flèches natives des spinbox ─── */
            QSpinBox::up-button, QSpinBox::down-button,
            QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {
                width: 0px; height: 0px;
                border: none; background: transparent;
                margin: 0; padding: 0;
            }
            QSpinBox::up-arrow, QSpinBox::down-arrow,
            QDoubleSpinBox::up-arrow, QDoubleSpinBox::down-arrow {
                width: 0px; height: 0px;
                image: none;
            }

            /* ══════════ COMBOBOX ══════════ */
            QComboBox {
                background: #f8fafc; border: 1.5px solid #e2e8f0;
                border-radius: 10px; padding: 10px 14px;
                font-size: 15px; color: #0f172a; min-height: 26px;
                padding-right: 34px;   /* espace pour le chevron */
            }
            QComboBox:hover { border-color: #cbd5e1; }
            QComboBox:focus {
                background: #ffffff; border: 2px solid #00B4D8;
            }

            /* ─── Chevron personnalisé (depuis le RCC) ─── */
            QComboBox::drop-down {
                border: none;
                width: 32px;
                subcontrol-origin: padding;
                subcontrol-position: right center;
            }
            QComboBox::down-arrow {
                image: url(:/Icon/Icons/chevron-down.svg);
                width: 14px;
                height: 14px;
            }

            /* ─── Liste déroulante ─── */
            QComboBox QAbstractItemView {
                background: #ffffff;
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                padding: 4px;
                outline: none;
                selection-background-color: #eff6ff;
                selection-color: #023E8A;
                font-size: 14px;
            }
            QComboBox QAbstractItemView::item {
                padding: 8px 12px;
                border-radius: 6px;
                min-height: 24px;
            }
            QComboBox QAbstractItemView::item:hover {
                background: #f1f5f9;
            }

            /* ══════════ BOUTONS ══════════ */
            QPushButton {
                background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
                    stop:0 #0077B6, stop:1 #023E8A);
                color: white; border: none; border-radius: 10px;
                padding: 12px 28px; font-weight: 700; font-size: 13px;
                min-width: 150px;
            }
            QPushButton:hover { background: #023E8A; }
            QPushButton:pressed { background: #012c5e; }
            QPushButton:disabled {
                background: #cbd5e1; color: #94a3b8;
            }
            QPushButton#btn_cancel {
                background: transparent; color: #64748b;
                border: 1.5px solid #e2e8f0;
            }
            QPushButton#btn_cancel:hover {
                background: #fef2f2; color: #dc2626; border-color: #fecaca;
            }
        """)

        root = QtWidgets.QVBoxLayout(self)
        root.setContentsMargins(22, 22, 22, 22)
        root.setSpacing(16)

        # ─── Header ───
        h = QtWidgets.QHBoxLayout()
        h.setSpacing(14)

        # ─── Icône (depuis le RCC) ───
        ico = QtWidgets.QLabel()
        ico.setFixedSize(48, 48)
        ico.setAlignment(Qt.AlignCenter)
        ico.setStyleSheet("""
            QLabel {
                background: #e0f2fe;
                border: 1px solid #bae6fd;
                border-radius: 12px;
            }
        """)
        pix = QtGui.QPixmap(":/Icon/Icons/currency-dollar-circle-svgrepo-com.svg")
        if not pix.isNull():
            ico.setPixmap(pix.scaled(
                28, 28,
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation))
        else:
            # Fallback si l'icône manque : fond bleu + lettre F (pour "Facture")
            ico.setText("F")
            ico.setStyleSheet("""
                QLabel {
                    background: #e0f2fe;
                    border: 1px solid #bae6fd;
                    border-radius: 12px;
                    color: #023E8A;
                    font-size: 20px;
                    font-weight: 800;
                }
            """)
        h.addWidget(ico)

        v = QtWidgets.QVBoxLayout()
        v.setSpacing(2)
        t1 = QtWidgets.QLabel("Encaissement")
        t1.setStyleSheet(
            "font-size: 20px; font-weight: 800; color: #023E8A;")
        v.addWidget(t1)
        t2 = QtWidgets.QLabel("Saisissez le montant reçu du client")
        t2.setStyleSheet("color: #64748b; font-size: 12px;")
        v.addWidget(t2)
        h.addLayout(v)
        h.addStretch()
        root.addLayout(h)

        # ─── Carte total ───
        total_card = QtWidgets.QFrame()
        total_card.setObjectName("card")
        tv = QtWidgets.QVBoxLayout(total_card)
        tv.setContentsMargins(22, 18, 22, 18)
        tv.setSpacing(6)

        lbl_total_titre = QtWidgets.QLabel("MONTANT À PAYER")
        lbl_total_titre.setStyleSheet(
            "color: #94a3b8; font-size: 10px; font-weight: 800; "
            "letter-spacing: 1.5px;")
        tv.addWidget(lbl_total_titre)

        self.lbl_total = QtWidgets.QLabel("0 FC")
        self.lbl_total.setObjectName("lbl_big")
        tv.addWidget(self.lbl_total)

        self.lbl_total_usd = QtWidgets.QLabel("")
        self.lbl_total_usd.setStyleSheet(
            "color: #64748b; font-size: 12px; font-weight: 600;")
        tv.addWidget(self.lbl_total_usd)

        root.addWidget(total_card)

        # ─── Carte saisie ───
        saisie_card = QtWidgets.QFrame()
        saisie_card.setObjectName("card")
        sv = QtWidgets.QFormLayout(saisie_card)
        sv.setContentsMargins(22, 18, 22, 18)
        sv.setSpacing(14)
        sv.setLabelAlignment(Qt.AlignRight | Qt.AlignVCenter)

        # ─── Devise (combobox avec chevron custom) ───
        lbl_dev = QtWidgets.QLabel("Devise")
        lbl_dev.setStyleSheet(
            "color: #64748b; font-size: 12px; font-weight: 600;")

        self.combo_devise = QtWidgets.QComboBox()
        self.combo_devise.addItems(["FC", "USD"])
        self.combo_devise.currentTextChanged.connect(self._recalc)
        sv.addRow(lbl_dev, self.combo_devise)

        # ─── Montant reçu (spinbox SANS flèches) ───
        lbl_recu = QtWidgets.QLabel("Montant reçu")
        lbl_recu.setStyleSheet(
            "color: #0f172a; font-size: 13px; font-weight: 700;")

        self.input_recu = QtWidgets.QDoubleSpinBox()
        self.input_recu.setRange(0, 999_999_999.99)
        self.input_recu.setDecimals(2)
        self.input_recu.setSuffix(" " + self.devise)
        self.input_recu.setValue(self.montant_facture)
        # ⬇️ Retire les boutons ▲▼
        self.input_recu.setButtonSymbols(
            QtWidgets.QAbstractSpinBox.ButtonSymbols.NoButtons)
        self.input_recu.valueChanged.connect(self._recalc)
        # ⚠️ NE PAS connecter editingFinished → _on_valider
        # (c'était la cause du double appel)
        sv.addRow(lbl_recu, self.input_recu)

        # Équivalent FC (si USD)
        self.lbl_equiv = QtWidgets.QLabel("")
        self.lbl_equiv.setStyleSheet(
            "color: #64748b; font-size: 11px; font-weight: 600;")
        sv.addRow("", self.lbl_equiv)

        root.addWidget(saisie_card)

        # ─── Carte rendu ───
        self.rendu_card = QtWidgets.QFrame()
        self.rendu_card.setObjectName("rendu_card_ok")
        rv = QtWidgets.QVBoxLayout(self.rendu_card)
        rv.setContentsMargins(22, 18, 22, 18)
        rv.setSpacing(6)

        lbl_rendu_titre = QtWidgets.QLabel("RENDU À DONNER")
        lbl_rendu_titre.setStyleSheet(
            "color: #15803d; font-size: 10px; font-weight: 800; "
            "letter-spacing: 1.5px;")
        rv.addWidget(lbl_rendu_titre)

        self.lbl_rendu = QtWidgets.QLabel("0 FC")
        self.lbl_rendu.setObjectName("lbl_rendu")
        rv.addWidget(self.lbl_rendu)

        self.lbl_manque = QtWidgets.QLabel("")
        self.lbl_manque.setObjectName("lbl_manque")
        rv.addWidget(self.lbl_manque)

        root.addWidget(self.rendu_card)

        # ─── Hint raccourci clavier ───
        hint = QtWidgets.QLabel(
            "Astuce : appuyez sur <b>Entrée</b> pour valider • "
            "<b>Échap</b> pour annuler")
        hint.setStyleSheet(
            "color: #94a3b8; font-size: 10px; font-weight: 500; "
            "background: transparent;")
        hint.setAlignment(Qt.AlignCenter)
        root.addWidget(hint)

        # ─── Footer ───
        hf = QtWidgets.QHBoxLayout()
        hf.addStretch()

        self.btn_cancel = QtWidgets.QPushButton("Annuler  (Échap)")
        self.btn_cancel.setObjectName("btn_cancel")
        self.btn_cancel.setAutoDefault(False)
        self.btn_cancel.setDefault(False)
        self.btn_cancel.clicked.connect(self.reject)
        hf.addWidget(self.btn_cancel)

        self.btn_valider = QtWidgets.QPushButton("Valider  (Entrée)")
        self.btn_valider.setDefault(True)
        self.btn_valider.setAutoDefault(True)
        self.btn_valider.clicked.connect(self._on_valider)
        hf.addWidget(self.btn_valider)

        root.addLayout(hf)

    # ══════════════════════════════════════════════════════════════
    def _recalc(self):
        """Recalcule le rendu en temps réel."""
        devise = self.combo_devise.currentText()
        recu = self.input_recu.value()

        # Adapte le suffixe et la valeur par défaut selon la devise
        if devise == "USD":
            total_usd = self.montant_facture / self.taux
            self.input_recu.setSuffix(" $")
            if self.input_recu.property("last_devise") != "USD":
                self.input_recu.blockSignals(True)
                self.input_recu.setValue(total_usd)
                self.input_recu.blockSignals(False)
            self.input_recu.setProperty("last_devise", "USD")
        else:
            self.input_recu.setSuffix(" FC")
            if self.input_recu.property("last_devise") != "FC":
                self.input_recu.blockSignals(True)
                self.input_recu.setValue(self.montant_facture)
                self.input_recu.blockSignals(False)
            self.input_recu.setProperty("last_devise", "FC")

        recu = self.input_recu.value()

        result = encaissement.compute_rendu(
            self.montant_facture, devise, recu, self.taux)
        self._result = result

        # Affichage total
        self.lbl_total.setText(
            f"{self.montant_facture:,.0f} FC".replace(",", " "))
        total_usd = self.montant_facture / self.taux if self.taux > 0 else 0
        self.lbl_total_usd.setText(
            f"Équivalent : $ {total_usd:,.2f}".replace(",", " "))

        # Équivalent FC si paiement USD
        if devise == "USD":
            self.lbl_equiv.setText(
                f"Équivalent FC : {result['montant_recu_fc']:,.0f} FC"
                .replace(",", " "))
        else:
            self.lbl_equiv.setText("")

        # Rendu
        if result["suffisant"]:
            self.rendu_card.setObjectName("rendu_card_ok")
            self.lbl_rendu.setStyleSheet(
                "color: #16A34A; font-size: 24px; font-weight: 800;")
            self.lbl_rendu.setText(
                f"{result['montant_rendu']:,.0f} FC".replace(",", " "))
            self.lbl_manque.setText("")
            self.btn_valider.setEnabled(True)
        else:
            self.rendu_card.setObjectName("rendu_card_err")
            self.lbl_rendu.setStyleSheet(
                "color: #DC2626; font-size: 24px; font-weight: 800;")
            self.lbl_rendu.setText("Montant insuffisant")
            self.lbl_manque.setText(
                f"Manque : {result['manque']:,.0f} FC".replace(",", " "))
            self.btn_valider.setEnabled(False)

        self.rendu_card.style().unpolish(self.rendu_card)
        self.rendu_card.style().polish(self.rendu_card)

    # ══════════════════════════════════════════════════════════════
    def _on_valider(self, *_):
        """Slot unique pour la validation — PROTÉGÉ contre le double appel."""
        if self._validated:
            logger.debug("_on_valider ignoré : déjà validé")
            return
        if self._validating:
            logger.debug("_on_valider ignoré : confirmation en cours")
            return
        if not self._result or not self._result["suffisant"]:
            return

        self._validating = True
        try:
            if not self._confirmer():
                return
            self._validated = True
            self.accept()
        finally:
            self._validating = False

    # ══════════════════════════════════════════════════════════════
    def _confirmer(self) -> bool:
        """Boîte de confirmation avec focus sur « Oui, valider »."""
        box = QtWidgets.QMessageBox(self)
        box.setIcon(QtWidgets.QMessageBox.Question)
        box.setWindowTitle("Confirmer l'encaissement")
        box.setText("<b>Valider la vente ?</b>")
        box.setInformativeText(
            f"Total : <b>{self.montant_facture:,.0f} FC</b><br>"
            f"Reçu : <b>{self._result['montant_recu']:,.2f} "
            f"{self._result['devise_paiement']}</b><br>"
            f"Rendu : <b>{self._result['montant_rendu']:,.0f} FC</b>"
            .replace(",", " "))

        btn_oui = box.addButton("Oui, valider",
                                QtWidgets.QMessageBox.YesRole)
        btn_oui.setDefault(True)
        btn_oui.setAutoDefault(True)

        btn_non = box.addButton("Annuler",
                                QtWidgets.QMessageBox.NoRole)
        btn_non.setAutoDefault(False)

        box.setDefaultButton(btn_oui)
        box.setEscapeButton(btn_non)
        box.setFocusProxy(btn_oui)

        box.exec()
        return box.clickedButton() is btn_oui

    # ══════════════════════════════════════════════════════════════
    def get_result(self) -> dict:
        """Retourne le dict {devise, montant_recu, result}."""
        if not self._result:
            return None
        return {
            "devise": self._result["devise_paiement"],
            "montant_recu": self._result["montant_recu"],
            "result": self._result,
        }

    # ══════════════════════════════════════════════════════════════
    def keyPressEvent(self, event):
        """Échap → annuler. Entrée → déléguée au bouton par défaut."""
        if event.key() == Qt.Key_Escape:
            self.reject()
            return
        super().keyPressEvent(event)


if __name__ == "__main__":
    app = QtWidgets.QApplication()
    win = Setting_encaissement(montant_facture=15000)
    win.show()
    app.exec()