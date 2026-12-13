# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'Interface_rapport_zoxSUCl.ui'
##
## Created by: Qt User Interface Compiler version 6.10.3
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QDateEdit,
    QDialog, QDoubleSpinBox, QFormLayout, QFrame,
    QGridLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QSizePolicy, QSpacerItem, QVBoxLayout,
    QWidget)
import Icon_rc

class Ui_DialogRapportZ(object):
    def setupUi(self, DialogRapportZ):
        if not DialogRapportZ.objectName():
            DialogRapportZ.setObjectName(u"DialogRapportZ")
        DialogRapportZ.resize(594, 544)
        DialogRapportZ.setStyleSheet(u"QDialog { background: #f0f4f8; }\n"
"QFrame#header_z {\n"
"    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,\n"
"        stop:0 #023E8A, stop:0.5 #0077B6, stop:1 #00B4D8);\n"
"    border-top-left-radius: 12px;\n"
"    border-top-right-radius: 12px;\n"
"}\n"
"QFrame#card {\n"
"    background: #ffffff;\n"
"    border: 1px solid #e2e8f0;\n"
"    border-radius: 10px;\n"
"}\n"
"QLabel { color: #334155; font-size: 12px; background: transparent; }\n"
"QLabel#header_title { color: white; font-size: 15px; font-weight: 800; }\n"
"QLabel#header_sub   { color: #CAF0F8; font-size: 10px; }\n"
"QLabel#section_title {\n"
"    color: #023E8A; font-size: 12px; font-weight: 800;\n"
"    background: transparent;\n"
"}\n"
"QLabel#value_big {\n"
"    color: #0f172a; font-size: 18px; font-weight: 800;\n"
"    background: transparent;\n"
"}\n"
"QLabel#value_money {\n"
"    color: #023E8A; font-size: 12px; font-weight: 800;\n"
"    background: transparent;\n"
"}\n"
"QLabel#ecart_ok    { color: #16A34A; font-size: 14px; font-weig"
                        "ht: 800; }\n"
"QLabel#ecart_warn  { color: #F4A261; font-size: 14px; font-weight: 800; }\n"
"QLabel#ecart_danger{ color: #DC2626; font-size: 14px; font-weight: 800; }\n"
"QLineEdit, QComboBox, QDateEdit, QDoubleSpinBox {\n"
"    background: #f8fafc;\n"
"    border: 1.5px solid #e2e8f0;\n"
"    border-radius: 8px;\n"
"    padding: 6px 9px;\n"
"    color: #0f172a;\n"
"    font-size: 12px;\n"
"}\n"
"QLineEdit:focus, QComboBox:focus, QDateEdit:focus, QDoubleSpinBox:focus {\n"
"    background: #ffffff;\n"
"    border-color: #00B4D8;\n"
"}\n"
"QPushButton {\n"
"    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,\n"
"        stop:0 #0077B6, stop:1 #00B4D8);\n"
"    color: white;\n"
"    border: none;\n"
"    border-radius: 8px;\n"
"    padding: 7px 16px;\n"
"    font-size: 12px;\n"
"    font-weight: 700;\n"
"}\n"
"QPushButton:hover {\n"
"    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,\n"
"        stop:0 #023E8A, stop:1 #0077B6);\n"
"}\n"
"QPushButton#btn_secondary {\n"
"    background: transparent;\n"
"  "
                        "  color: #64748b;\n"
"    border: 1.5px solid #e2e8f0;\n"
"}\n"
"QPushButton#btn_secondary:hover {\n"
"    background: #fef2f2;\n"
"    color: #dc2626;\n"
"    border-color: #fecaca;\n"
"}")
        self.root = QVBoxLayout(DialogRapportZ)
        self.root.setSpacing(0)
        self.root.setObjectName(u"root")
        self.root.setContentsMargins(0, 0, 0, 0)
        self.header_z = QFrame(DialogRapportZ)
        self.header_z.setObjectName(u"header_z")
        self.header_layout = QHBoxLayout(self.header_z)
        self.header_layout.setSpacing(10)
        self.header_layout.setObjectName(u"header_layout")
        self.header_layout.setContentsMargins(16, 10, 16, 10)
        self.header_icon = QLabel(self.header_z)
        self.header_icon.setObjectName(u"header_icon")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.header_icon.sizePolicy().hasHeightForWidth())
        self.header_icon.setSizePolicy(sizePolicy)
        self.header_icon.setPixmap(QPixmap(u":/Icon/Icons/receipt_white.svg"))
        self.header_icon.setScaledContents(True)

        self.header_layout.addWidget(self.header_icon)

        self.header_text_layout = QVBoxLayout()
        self.header_text_layout.setSpacing(2)
        self.header_text_layout.setObjectName(u"header_text_layout")
        self.header_title = QLabel(self.header_z)
        self.header_title.setObjectName(u"header_title")

        self.header_text_layout.addWidget(self.header_title)

        self.header_sub = QLabel(self.header_z)
        self.header_sub.setObjectName(u"header_sub")

        self.header_text_layout.addWidget(self.header_sub)


        self.header_layout.addLayout(self.header_text_layout)


        self.root.addWidget(self.header_z)

        self.scroll_area = QScrollArea(DialogRapportZ)
        self.scroll_area.setObjectName(u"scroll_area")
        self.scroll_area.setStyleSheet(u"background: transparent;")
        self.scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll_area.setWidgetResizable(True)
        self.scroll_content = QWidget()
        self.scroll_content.setObjectName(u"scroll_content")
        self.scroll_content.setGeometry(QRect(0, -232, 580, 668))
        self.scroll_content.setStyleSheet(u"background: transparent;")
        self.content_layout = QVBoxLayout(self.scroll_content)
        self.content_layout.setSpacing(10)
        self.content_layout.setObjectName(u"content_layout")
        self.content_layout.setContentsMargins(14, 14, 14, 14)
        self.card = QFrame(self.scroll_content)
        self.card.setObjectName(u"card")
        self.param_layout = QVBoxLayout(self.card)
        self.param_layout.setSpacing(8)
        self.param_layout.setObjectName(u"param_layout")
        self.param_layout.setContentsMargins(14, 12, 14, 12)
        self.section_title = QLabel(self.card)
        self.section_title.setObjectName(u"section_title")

        self.param_layout.addWidget(self.section_title)

        self.form_param = QFormLayout()
        self.form_param.setObjectName(u"form_param")
        self.form_param.setHorizontalSpacing(8)
        self.form_param.setVerticalSpacing(8)
        self.lbl_periode = QLabel(self.card)
        self.lbl_periode.setObjectName(u"lbl_periode")

        self.form_param.setWidget(0, QFormLayout.ItemRole.LabelRole, self.lbl_periode)

        self.combo_periode = QComboBox(self.card)
        self.combo_periode.addItem("")
        self.combo_periode.addItem("")
        self.combo_periode.addItem("")
        self.combo_periode.addItem("")
        self.combo_periode.addItem("")
        self.combo_periode.setObjectName(u"combo_periode")

        self.form_param.setWidget(0, QFormLayout.ItemRole.FieldRole, self.combo_periode)

        self.lbl_du = QLabel(self.card)
        self.lbl_du.setObjectName(u"lbl_du")

        self.form_param.setWidget(1, QFormLayout.ItemRole.LabelRole, self.lbl_du)

        self.date_debut = QDateEdit(self.card)
        self.date_debut.setObjectName(u"date_debut")
        self.date_debut.setCalendarPopup(True)

        self.form_param.setWidget(1, QFormLayout.ItemRole.FieldRole, self.date_debut)

        self.lbl_au = QLabel(self.card)
        self.lbl_au.setObjectName(u"lbl_au")

        self.form_param.setWidget(2, QFormLayout.ItemRole.LabelRole, self.lbl_au)

        self.date_fin = QDateEdit(self.card)
        self.date_fin.setObjectName(u"date_fin")
        self.date_fin.setCalendarPopup(True)

        self.form_param.setWidget(2, QFormLayout.ItemRole.FieldRole, self.date_fin)

        self.lbl_caisse = QLabel(self.card)
        self.lbl_caisse.setObjectName(u"lbl_caisse")

        self.form_param.setWidget(3, QFormLayout.ItemRole.LabelRole, self.lbl_caisse)

        self.combo_caisse = QComboBox(self.card)
        self.combo_caisse.setObjectName(u"combo_caisse")

        self.form_param.setWidget(3, QFormLayout.ItemRole.FieldRole, self.combo_caisse)


        self.param_layout.addLayout(self.form_param)


        self.content_layout.addWidget(self.card)

        self.card_apercu = QFrame(self.scroll_content)
        self.card_apercu.setObjectName(u"card_apercu")
        self.apercu_layout = QVBoxLayout(self.card_apercu)
        self.apercu_layout.setSpacing(8)
        self.apercu_layout.setObjectName(u"apercu_layout")
        self.apercu_layout.setContentsMargins(14, 12, 14, 12)
        self.section_title1 = QLabel(self.card_apercu)
        self.section_title1.setObjectName(u"section_title1")

        self.apercu_layout.addWidget(self.section_title1)

        self.grid_apercu = QGridLayout()
        self.grid_apercu.setObjectName(u"grid_apercu")
        self.grid_apercu.setHorizontalSpacing(12)
        self.grid_apercu.setVerticalSpacing(8)
        self.lbl_factures = QLabel(self.card_apercu)
        self.lbl_factures.setObjectName(u"lbl_factures")

        self.grid_apercu.addWidget(self.lbl_factures, 0, 0, 1, 1)

        self.value_big = QLabel(self.card_apercu)
        self.value_big.setObjectName(u"value_big")

        self.grid_apercu.addWidget(self.value_big, 0, 1, 1, 1)

        self.lbl_articles = QLabel(self.card_apercu)
        self.lbl_articles.setObjectName(u"lbl_articles")

        self.grid_apercu.addWidget(self.lbl_articles, 0, 2, 1, 1)

        self.value_big1 = QLabel(self.card_apercu)
        self.value_big1.setObjectName(u"value_big1")

        self.grid_apercu.addWidget(self.value_big1, 0, 3, 1, 1)

        self.lbl_ca_label = QLabel(self.card_apercu)
        self.lbl_ca_label.setObjectName(u"lbl_ca_label")

        self.grid_apercu.addWidget(self.lbl_ca_label, 1, 0, 1, 1)

        self.value_money = QLabel(self.card_apercu)
        self.value_money.setObjectName(u"value_money")

        self.grid_apercu.addWidget(self.value_money, 1, 1, 1, 1)

        self.lbl_panier_label = QLabel(self.card_apercu)
        self.lbl_panier_label.setObjectName(u"lbl_panier_label")

        self.grid_apercu.addWidget(self.lbl_panier_label, 1, 2, 1, 1)

        self.value_money1 = QLabel(self.card_apercu)
        self.value_money1.setObjectName(u"value_money1")

        self.grid_apercu.addWidget(self.value_money1, 1, 3, 1, 1)

        self.lbl_ident_label = QLabel(self.card_apercu)
        self.lbl_ident_label.setObjectName(u"lbl_ident_label")

        self.grid_apercu.addWidget(self.lbl_ident_label, 2, 0, 1, 1)

        self.value_big2 = QLabel(self.card_apercu)
        self.value_big2.setObjectName(u"value_big2")

        self.grid_apercu.addWidget(self.value_big2, 2, 1, 1, 1)

        self.lbl_anon_label = QLabel(self.card_apercu)
        self.lbl_anon_label.setObjectName(u"lbl_anon_label")

        self.grid_apercu.addWidget(self.lbl_anon_label, 2, 2, 1, 1)

        self.value_big3 = QLabel(self.card_apercu)
        self.value_big3.setObjectName(u"value_big3")

        self.grid_apercu.addWidget(self.value_big3, 2, 3, 1, 1)

        self.lbl_annul_label = QLabel(self.card_apercu)
        self.lbl_annul_label.setObjectName(u"lbl_annul_label")

        self.grid_apercu.addWidget(self.lbl_annul_label, 3, 0, 1, 1)

        self.value_big4 = QLabel(self.card_apercu)
        self.value_big4.setObjectName(u"value_big4")

        self.grid_apercu.addWidget(self.value_big4, 3, 1, 1, 1)

        self.lbl_montant_annul_label = QLabel(self.card_apercu)
        self.lbl_montant_annul_label.setObjectName(u"lbl_montant_annul_label")

        self.grid_apercu.addWidget(self.lbl_montant_annul_label, 3, 2, 1, 1)

        self.value_money2 = QLabel(self.card_apercu)
        self.value_money2.setObjectName(u"value_money2")

        self.grid_apercu.addWidget(self.value_money2, 3, 3, 1, 1)


        self.apercu_layout.addLayout(self.grid_apercu)


        self.content_layout.addWidget(self.card_apercu)

        self.card_controle = QFrame(self.scroll_content)
        self.card_controle.setObjectName(u"card_controle")
        self.controle_layout = QVBoxLayout(self.card_controle)
        self.controle_layout.setSpacing(8)
        self.controle_layout.setObjectName(u"controle_layout")
        self.controle_layout.setContentsMargins(14, 12, 14, 12)
        self.section_title2 = QLabel(self.card_controle)
        self.section_title2.setObjectName(u"section_title2")

        self.controle_layout.addWidget(self.section_title2)

        self.form_controle = QFormLayout()
        self.form_controle.setObjectName(u"form_controle")
        self.form_controle.setHorizontalSpacing(8)
        self.form_controle.setVerticalSpacing(8)
        self.lbl_ca_sys_label = QLabel(self.card_controle)
        self.lbl_ca_sys_label.setObjectName(u"lbl_ca_sys_label")

        self.form_controle.setWidget(0, QFormLayout.ItemRole.LabelRole, self.lbl_ca_sys_label)

        self.value_money3 = QLabel(self.card_controle)
        self.value_money3.setObjectName(u"value_money3")

        self.form_controle.setWidget(0, QFormLayout.ItemRole.FieldRole, self.value_money3)

        self.lbl_compte_label = QLabel(self.card_controle)
        self.lbl_compte_label.setObjectName(u"lbl_compte_label")

        self.form_controle.setWidget(1, QFormLayout.ItemRole.LabelRole, self.lbl_compte_label)

        self.spin_compte = QDoubleSpinBox(self.card_controle)
        self.spin_compte.setObjectName(u"spin_compte")
        self.spin_compte.setMaximumSize(QSize(180, 16777215))
        self.spin_compte.setDecimals(2)
        self.spin_compte.setMaximum(999999999.990000009536743)

        self.form_controle.setWidget(1, QFormLayout.ItemRole.FieldRole, self.spin_compte)


        self.controle_layout.addLayout(self.form_controle)

        self.ecart_ok = QLabel(self.card_controle)
        self.ecart_ok.setObjectName(u"ecart_ok")
        self.ecart_ok.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.controle_layout.addWidget(self.ecart_ok)


        self.content_layout.addWidget(self.card_controle)

        self.card_options = QFrame(self.scroll_content)
        self.card_options.setObjectName(u"card_options")
        self.options_layout = QVBoxLayout(self.card_options)
        self.options_layout.setSpacing(8)
        self.options_layout.setObjectName(u"options_layout")
        self.options_layout.setContentsMargins(14, 12, 14, 12)
        self.section_title3 = QLabel(self.card_options)
        self.section_title3.setObjectName(u"section_title3")

        self.options_layout.addWidget(self.section_title3)

        self.form_options = QFormLayout()
        self.form_options.setObjectName(u"form_options")
        self.form_options.setHorizontalSpacing(8)
        self.form_options.setVerticalSpacing(8)
        self.lbl_format = QLabel(self.card_options)
        self.lbl_format.setObjectName(u"lbl_format")

        self.form_options.setWidget(0, QFormLayout.ItemRole.LabelRole, self.lbl_format)

        self.combo_format = QComboBox(self.card_options)
        self.combo_format.addItem("")
        self.combo_format.addItem("")
        self.combo_format.setObjectName(u"combo_format")

        self.form_options.setWidget(0, QFormLayout.ItemRole.FieldRole, self.combo_format)

        self.lbl_impression = QLabel(self.card_options)
        self.lbl_impression.setObjectName(u"lbl_impression")

        self.form_options.setWidget(1, QFormLayout.ItemRole.LabelRole, self.lbl_impression)

        self.chk_print_auto = QCheckBox(self.card_options)
        self.chk_print_auto.setObjectName(u"chk_print_auto")
        self.chk_print_auto.setChecked(True)

        self.form_options.setWidget(1, QFormLayout.ItemRole.FieldRole, self.chk_print_auto)


        self.options_layout.addLayout(self.form_options)


        self.content_layout.addWidget(self.card_options)

        self.scroll_area.setWidget(self.scroll_content)

        self.root.addWidget(self.scroll_area)

        self.footer_frame = QFrame(DialogRapportZ)
        self.footer_frame.setObjectName(u"footer_frame")
        self.footer_frame.setStyleSheet(u"QFrame#footer_frame { background: #ffffff; border-top: 1px solid #e2e8f0; }")
        self.footer_layout = QHBoxLayout(self.footer_frame)
        self.footer_layout.setSpacing(8)
        self.footer_layout.setObjectName(u"footer_layout")
        self.footer_layout.setContentsMargins(14, 10, 14, 10)
        self.footer_spacer = QSpacerItem(0, 0, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.footer_layout.addItem(self.footer_spacer)

        self.btn_secondary = QPushButton(self.footer_frame)
        self.btn_secondary.setObjectName(u"btn_secondary")

        self.footer_layout.addWidget(self.btn_secondary)

        self.btn_generer = QPushButton(self.footer_frame)
        self.btn_generer.setObjectName(u"btn_generer")

        self.footer_layout.addWidget(self.btn_generer)


        self.root.addWidget(self.footer_frame)


        self.retranslateUi(DialogRapportZ)

        QMetaObject.connectSlotsByName(DialogRapportZ)
    # setupUi

    def retranslateUi(self, DialogRapportZ):
        DialogRapportZ.setWindowTitle(QCoreApplication.translate("DialogRapportZ", u"Cl\u00f4ture de caisse \u2014 Rapport Z", None))
        self.header_title.setText(QCoreApplication.translate("DialogRapportZ", u"Cl\u00f4ture de caisse \u2014 Rapport Z", None))
        self.header_sub.setText(QCoreApplication.translate("DialogRapportZ", u"V\u00e9rifiez votre caisse et imprimez le rapport de fin de p\u00e9riode", None))
        self.section_title.setText(QCoreApplication.translate("DialogRapportZ", u"Param\u00e8tres", None))
        self.lbl_periode.setText(QCoreApplication.translate("DialogRapportZ", u"P\u00e9riode", None))
        self.combo_periode.setItemText(0, QCoreApplication.translate("DialogRapportZ", u"Aujourd'hui", None))
        self.combo_periode.setItemText(1, QCoreApplication.translate("DialogRapportZ", u"Hier", None))
        self.combo_periode.setItemText(2, QCoreApplication.translate("DialogRapportZ", u"Shift en cours", None))
        self.combo_periode.setItemText(3, QCoreApplication.translate("DialogRapportZ", u"7 derniers jours", None))
        self.combo_periode.setItemText(4, QCoreApplication.translate("DialogRapportZ", u"Personnalis\u00e9", None))

        self.lbl_du.setText(QCoreApplication.translate("DialogRapportZ", u"Du", None))
        self.date_debut.setDisplayFormat(QCoreApplication.translate("DialogRapportZ", u"dd/MM/yyyy", None))
        self.lbl_au.setText(QCoreApplication.translate("DialogRapportZ", u"Au", None))
        self.date_fin.setDisplayFormat(QCoreApplication.translate("DialogRapportZ", u"dd/MM/yyyy", None))
        self.lbl_caisse.setText(QCoreApplication.translate("DialogRapportZ", u"Caisse", None))
        self.section_title1.setText(QCoreApplication.translate("DialogRapportZ", u"Aper\u00e7u des ventes", None))
        self.lbl_factures.setText(QCoreApplication.translate("DialogRapportZ", u"Factures", None))
        self.value_big.setText(QCoreApplication.translate("DialogRapportZ", u"0", None))
        self.lbl_articles.setText(QCoreApplication.translate("DialogRapportZ", u"Articles", None))
        self.value_big1.setText(QCoreApplication.translate("DialogRapportZ", u"0", None))
        self.lbl_ca_label.setText(QCoreApplication.translate("DialogRapportZ", u"CA total", None))
        self.value_money.setText(QCoreApplication.translate("DialogRapportZ", u"0 FC", None))
        self.lbl_panier_label.setText(QCoreApplication.translate("DialogRapportZ", u"Panier moyen", None))
        self.value_money1.setText(QCoreApplication.translate("DialogRapportZ", u"0 FC", None))
        self.lbl_ident_label.setText(QCoreApplication.translate("DialogRapportZ", u"Clients identifi\u00e9s", None))
        self.value_big2.setText(QCoreApplication.translate("DialogRapportZ", u"0", None))
        self.lbl_anon_label.setText(QCoreApplication.translate("DialogRapportZ", u"Clients anonymes", None))
        self.value_big3.setText(QCoreApplication.translate("DialogRapportZ", u"0", None))
        self.lbl_annul_label.setText(QCoreApplication.translate("DialogRapportZ", u"Annulations (nb)", None))
        self.value_big4.setText(QCoreApplication.translate("DialogRapportZ", u"0", None))
        self.lbl_montant_annul_label.setText(QCoreApplication.translate("DialogRapportZ", u"Montant annul\u00e9", None))
        self.value_money2.setText(QCoreApplication.translate("DialogRapportZ", u"0 FC", None))
        self.section_title2.setText(QCoreApplication.translate("DialogRapportZ", u"Contr\u00f4le de caisse", None))
        self.lbl_ca_sys_label.setText(QCoreApplication.translate("DialogRapportZ", u"Montant CA syst\u00e8me", None))
        self.value_money3.setText(QCoreApplication.translate("DialogRapportZ", u"0 FC", None))
        self.lbl_compte_label.setText(QCoreApplication.translate("DialogRapportZ", u"Montant compt\u00e9 en caisse", None))
        self.spin_compte.setSuffix(QCoreApplication.translate("DialogRapportZ", u" FC", None))
        self.ecart_ok.setText(QCoreApplication.translate("DialogRapportZ", u"\u00c9cart : 0 FC", None))
        self.section_title3.setText(QCoreApplication.translate("DialogRapportZ", u"Options", None))
        self.lbl_format.setText(QCoreApplication.translate("DialogRapportZ", u"Format PDF", None))
        self.combo_format.setItemText(0, QCoreApplication.translate("DialogRapportZ", u"Ticket 80mm", None))
        self.combo_format.setItemText(1, QCoreApplication.translate("DialogRapportZ", u"Feuille A4", None))

        self.lbl_impression.setText(QCoreApplication.translate("DialogRapportZ", u"Impression", None))
        self.chk_print_auto.setText(QCoreApplication.translate("DialogRapportZ", u"Envoyer automatiquement \u00e0 l'imprimante apr\u00e8s g\u00e9n\u00e9ration", None))
        self.btn_secondary.setText(QCoreApplication.translate("DialogRapportZ", u"Fermer", None))
        self.btn_generer.setText(QCoreApplication.translate("DialogRapportZ", u"G\u00e9n\u00e9rer & Imprimer", None))
    # retranslateUi

