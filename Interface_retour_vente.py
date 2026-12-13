# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'Interface_retour_ventevkOicF.ui'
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
from PySide6.QtWidgets import (QApplication, QComboBox, QDialog, QFormLayout,
    QFrame, QHBoxLayout, QHeaderView, QLabel,
    QPlainTextEdit, QPushButton, QScrollArea, QSizePolicy,
    QSpacerItem, QTableWidget, QTableWidgetItem, QVBoxLayout,
    QWidget)
import Icon_rc

class Ui_DialogRetourVente(object):
    def setupUi(self, DialogRetourVente):
        if not DialogRetourVente.objectName():
            DialogRetourVente.setObjectName(u"DialogRetourVente")
        DialogRetourVente.resize(355, 540)
        DialogRetourVente.setStyleSheet(u"QDialog { background: #f0f4f8; }\n"
"QFrame#header { background: qlineargradient(x1:0,y1:0,x2:1,y2:0,\n"
"    stop:0 #991b1b, stop:1 #dc2626); border-top-left-radius:12px;\n"
"    border-top-right-radius:12px; }\n"
"QLabel#header_title { color: white; font-size: 15px; font-weight: 800; }\n"
"QLabel#header_sub { color: #fecaca; font-size: 10px; }\n"
"QFrame#card { background: white; border: 1px solid #e2e8f0;\n"
"    border-radius: 10px; }\n"
"QLabel { color: #334155; font-size: 12px; background: transparent; }\n"
"QLabel#section_title, QLabel#section_title_2, QLabel#section_title_3 {\n"
"    color: #991b1b; font-size: 11px; font-weight: 800; }\n"
"QTableWidget { background: white; border: 1px solid #e2e8f0;\n"
"    border-radius: 8px; gridline-color: #f1f5f9; min-height: 100px; }\n"
"QHeaderView::section { background: #f8fafc; color: #64748b;\n"
"    font-weight: 700; padding: 7px; border: none;\n"
"    border-bottom: 1px solid #e2e8f0; font-size: 10px; letter-spacing: 1px; }\n"
"QComboBox, QLineEdit, QPlainTe"
                        "xtEdit { background: #f8fafc;\n"
"    border: 1.5px solid #e2e8f0; border-radius: 8px;\n"
"    padding: 6px 9px; font-size: 12px; color: #0f172a; min-height: 18px; }\n"
"QComboBox:focus, QLineEdit:focus, QPlainTextEdit:focus {\n"
"    background: white; border-color: #dc2626; }\n"
"QPushButton#btn_primary { background: qlineargradient(x1:0,y1:0,x2:0,y2:1,\n"
"    stop:0 #dc2626, stop:1 #991b1b); color: white; border: none;\n"
"    border-radius: 8px; padding: 7px 18px; font-weight: 800;\n"
"    font-size: 12px; }\n"
"QPushButton#btn_primary:hover { background: #991b1b; }\n"
"QPushButton#btn_secondary { background: transparent;\n"
"    color: #64748b; border: 1.5px solid #e2e8f0;\n"
"    border-radius: 8px; padding: 7px 18px; font-weight: 700; font-size: 12px; }")
        self.root = QVBoxLayout(DialogRetourVente)
        self.root.setSpacing(0)
        self.root.setObjectName(u"root")
        self.root.setContentsMargins(0, 0, 0, 0)
        self.header = QFrame(DialogRetourVente)
        self.header.setObjectName(u"header")
        self.header_layout = QHBoxLayout(self.header)
        self.header_layout.setSpacing(10)
        self.header_layout.setObjectName(u"header_layout")
        self.header_layout.setContentsMargins(16, 10, 16, 10)
        self.header_icon = QLabel(self.header)
        self.header_icon.setObjectName(u"header_icon")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.header_icon.sizePolicy().hasHeightForWidth())
        self.header_icon.setSizePolicy(sizePolicy)
        self.header_icon.setPixmap(QPixmap(u":/Icon/Icons/arrow-left_white.svg"))
        self.header_icon.setScaledContents(True)

        self.header_layout.addWidget(self.header_icon)

        self.header_text_layout = QVBoxLayout()
        self.header_text_layout.setSpacing(2)
        self.header_text_layout.setObjectName(u"header_text_layout")
        self.header_title = QLabel(self.header)
        self.header_title.setObjectName(u"header_title")

        self.header_text_layout.addWidget(self.header_title)

        self.header_sub = QLabel(self.header)
        self.header_sub.setObjectName(u"header_sub")

        self.header_text_layout.addWidget(self.header_sub)


        self.header_layout.addLayout(self.header_text_layout)


        self.root.addWidget(self.header)

        self.scrollArea = QScrollArea(DialogRetourVente)
        self.scrollArea.setObjectName(u"scrollArea")
        self.scrollArea.setFrameShape(QFrame.Shape.NoFrame)
        self.scrollArea.setWidgetResizable(True)
        self.scroll_content = QWidget()
        self.scroll_content.setObjectName(u"scroll_content")
        self.scroll_content.setGeometry(QRect(0, 0, 341, 510))
        self.scroll_content.setStyleSheet(u"background: transparent;")
        self.content_layout = QVBoxLayout(self.scroll_content)
        self.content_layout.setSpacing(10)
        self.content_layout.setObjectName(u"content_layout")
        self.content_layout.setContentsMargins(14, 14, 14, 14)
        self.card = QFrame(self.scroll_content)
        self.card.setObjectName(u"card")
        self.info_layout = QVBoxLayout(self.card)
        self.info_layout.setSpacing(8)
        self.info_layout.setObjectName(u"info_layout")
        self.info_layout.setContentsMargins(14, 12, 14, 12)
        self.section_title = QLabel(self.card)
        self.section_title.setObjectName(u"section_title")

        self.info_layout.addWidget(self.section_title)

        self.form_info = QFormLayout()
        self.form_info.setObjectName(u"form_info")
        self.form_info.setHorizontalSpacing(8)
        self.form_info.setVerticalSpacing(8)
        self.label = QLabel(self.card)
        self.label.setObjectName(u"label")

        self.form_info.setWidget(0, QFormLayout.ItemRole.LabelRole, self.label)

        self.lbl_num_fact = QLabel(self.card)
        self.lbl_num_fact.setObjectName(u"lbl_num_fact")
        self.lbl_num_fact.setStyleSheet(u"font-weight: 800; color: #023E8A;")

        self.form_info.setWidget(0, QFormLayout.ItemRole.FieldRole, self.lbl_num_fact)

        self.label_2 = QLabel(self.card)
        self.label_2.setObjectName(u"label_2")

        self.form_info.setWidget(1, QFormLayout.ItemRole.LabelRole, self.label_2)

        self.lbl_date = QLabel(self.card)
        self.lbl_date.setObjectName(u"lbl_date")

        self.form_info.setWidget(1, QFormLayout.ItemRole.FieldRole, self.lbl_date)

        self.label_3 = QLabel(self.card)
        self.label_3.setObjectName(u"label_3")

        self.form_info.setWidget(2, QFormLayout.ItemRole.LabelRole, self.label_3)

        self.lbl_client = QLabel(self.card)
        self.lbl_client.setObjectName(u"lbl_client")

        self.form_info.setWidget(2, QFormLayout.ItemRole.FieldRole, self.lbl_client)

        self.label_4 = QLabel(self.card)
        self.label_4.setObjectName(u"label_4")

        self.form_info.setWidget(3, QFormLayout.ItemRole.LabelRole, self.label_4)

        self.lbl_montant_initial = QLabel(self.card)
        self.lbl_montant_initial.setObjectName(u"lbl_montant_initial")
        self.lbl_montant_initial.setStyleSheet(u"font-weight: 800; color: #16A34A;")

        self.form_info.setWidget(3, QFormLayout.ItemRole.FieldRole, self.lbl_montant_initial)


        self.info_layout.addLayout(self.form_info)


        self.content_layout.addWidget(self.card)

        self.card_articles = QFrame(self.scroll_content)
        self.card_articles.setObjectName(u"card_articles")
        self.articles_layout = QVBoxLayout(self.card_articles)
        self.articles_layout.setSpacing(8)
        self.articles_layout.setObjectName(u"articles_layout")
        self.articles_layout.setContentsMargins(14, 12, 14, 12)
        self.section_title_2 = QLabel(self.card_articles)
        self.section_title_2.setObjectName(u"section_title_2")

        self.articles_layout.addWidget(self.section_title_2)

        self.table_lignes = QTableWidget(self.card_articles)
        if (self.table_lignes.columnCount() < 6):
            self.table_lignes.setColumnCount(6)
        __qtablewidgetitem = QTableWidgetItem()
        self.table_lignes.setHorizontalHeaderItem(0, __qtablewidgetitem)
        __qtablewidgetitem1 = QTableWidgetItem()
        self.table_lignes.setHorizontalHeaderItem(1, __qtablewidgetitem1)
        __qtablewidgetitem2 = QTableWidgetItem()
        self.table_lignes.setHorizontalHeaderItem(2, __qtablewidgetitem2)
        __qtablewidgetitem3 = QTableWidgetItem()
        self.table_lignes.setHorizontalHeaderItem(3, __qtablewidgetitem3)
        __qtablewidgetitem4 = QTableWidgetItem()
        self.table_lignes.setHorizontalHeaderItem(4, __qtablewidgetitem4)
        __qtablewidgetitem5 = QTableWidgetItem()
        self.table_lignes.setHorizontalHeaderItem(5, __qtablewidgetitem5)
        self.table_lignes.setObjectName(u"table_lignes")
        self.table_lignes.setColumnCount(6)
        self.table_lignes.verticalHeader().setVisible(False)
        self.table_lignes.verticalHeader().setDefaultSectionSize(34)

        self.articles_layout.addWidget(self.table_lignes)


        self.content_layout.addWidget(self.card_articles)

        self.card_motif = QFrame(self.scroll_content)
        self.card_motif.setObjectName(u"card_motif")
        self.motif_layout = QVBoxLayout(self.card_motif)
        self.motif_layout.setSpacing(8)
        self.motif_layout.setObjectName(u"motif_layout")
        self.motif_layout.setContentsMargins(14, 12, 14, 12)
        self.section_title_3 = QLabel(self.card_motif)
        self.section_title_3.setObjectName(u"section_title_3")

        self.motif_layout.addWidget(self.section_title_3)

        self.form_motif = QFormLayout()
        self.form_motif.setObjectName(u"form_motif")
        self.form_motif.setHorizontalSpacing(8)
        self.form_motif.setVerticalSpacing(8)
        self.label_5 = QLabel(self.card_motif)
        self.label_5.setObjectName(u"label_5")

        self.form_motif.setWidget(0, QFormLayout.ItemRole.LabelRole, self.label_5)

        self.combo_motif = QComboBox(self.card_motif)
        self.combo_motif.addItem("")
        self.combo_motif.addItem("")
        self.combo_motif.addItem("")
        self.combo_motif.addItem("")
        self.combo_motif.addItem("")
        self.combo_motif.addItem("")
        self.combo_motif.setObjectName(u"combo_motif")

        self.form_motif.setWidget(0, QFormLayout.ItemRole.FieldRole, self.combo_motif)

        self.label_6 = QLabel(self.card_motif)
        self.label_6.setObjectName(u"label_6")

        self.form_motif.setWidget(1, QFormLayout.ItemRole.LabelRole, self.label_6)

        self.txt_notes = QPlainTextEdit(self.card_motif)
        self.txt_notes.setObjectName(u"txt_notes")

        self.form_motif.setWidget(1, QFormLayout.ItemRole.FieldRole, self.txt_notes)


        self.motif_layout.addLayout(self.form_motif)


        self.content_layout.addWidget(self.card_motif)

        self.card_total = QFrame(self.scroll_content)
        self.card_total.setObjectName(u"card_total")
        self.total_layout = QHBoxLayout(self.card_total)
        self.total_layout.setSpacing(10)
        self.total_layout.setObjectName(u"total_layout")
        self.total_layout.setContentsMargins(14, 12, 14, 12)
        self.label_7 = QLabel(self.card_total)
        self.label_7.setObjectName(u"label_7")
        self.label_7.setStyleSheet(u"font-size: 12px; font-weight: 700;")

        self.total_layout.addWidget(self.label_7)

        self.total_spacer = QSpacerItem(0, 0, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.total_layout.addItem(self.total_spacer)

        self.lbl_total = QLabel(self.card_total)
        self.lbl_total.setObjectName(u"lbl_total")
        self.lbl_total.setStyleSheet(u"font-size: 18px; font-weight: 800; color: #dc2626;")

        self.total_layout.addWidget(self.lbl_total)


        self.content_layout.addWidget(self.card_total)

        self.scrollArea.setWidget(self.scroll_content)

        self.root.addWidget(self.scrollArea)

        self.frame = QFrame(DialogRetourVente)
        self.frame.setObjectName(u"frame")
        self.frame.setStyleSheet(u"QFrame#frame { background: white; border-top: 1px solid #e2e8f0; }")
        self.footer_layout = QHBoxLayout(self.frame)
        self.footer_layout.setSpacing(8)
        self.footer_layout.setObjectName(u"footer_layout")
        self.footer_layout.setContentsMargins(14, 10, 14, 10)
        self.footer_spacer = QSpacerItem(0, 0, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.footer_layout.addItem(self.footer_spacer)

        self.btn_secondary = QPushButton(self.frame)
        self.btn_secondary.setObjectName(u"btn_secondary")

        self.footer_layout.addWidget(self.btn_secondary)

        self.btn_primary = QPushButton(self.frame)
        self.btn_primary.setObjectName(u"btn_primary")

        self.footer_layout.addWidget(self.btn_primary)


        self.root.addWidget(self.frame)


        self.retranslateUi(DialogRetourVente)

        QMetaObject.connectSlotsByName(DialogRetourVente)
    # setupUi

    def retranslateUi(self, DialogRetourVente):
        DialogRetourVente.setWindowTitle(QCoreApplication.translate("DialogRetourVente", u"Retour de vente", None))
        self.header_title.setText(QCoreApplication.translate("DialogRetourVente", u"Retour de vente / Avoir", None))
        self.header_sub.setText(QCoreApplication.translate("DialogRetourVente", u"Facture d'origine : \u2014", None))
        self.section_title.setText(QCoreApplication.translate("DialogRetourVente", u"Informations", None))
        self.label.setText(QCoreApplication.translate("DialogRetourVente", u"Num\u00e9ro facture", None))
        self.lbl_num_fact.setText(QCoreApplication.translate("DialogRetourVente", u"\u2014", None))
        self.label_2.setText(QCoreApplication.translate("DialogRetourVente", u"Date", None))
        self.lbl_date.setText(QCoreApplication.translate("DialogRetourVente", u"\u2014", None))
        self.label_3.setText(QCoreApplication.translate("DialogRetourVente", u"Client", None))
        self.lbl_client.setText(QCoreApplication.translate("DialogRetourVente", u"\u2014", None))
        self.label_4.setText(QCoreApplication.translate("DialogRetourVente", u"Montant initial", None))
        self.lbl_montant_initial.setText(QCoreApplication.translate("DialogRetourVente", u"\u2014", None))
        self.section_title_2.setText(QCoreApplication.translate("DialogRetourVente", u"Articles \u00e0 retourner", None))
        ___qtablewidgetitem = self.table_lignes.horizontalHeaderItem(0)
        ___qtablewidgetitem.setText(QCoreApplication.translate("DialogRetourVente", u"Retour ?", None))
        ___qtablewidgetitem1 = self.table_lignes.horizontalHeaderItem(1)
        ___qtablewidgetitem1.setText(QCoreApplication.translate("DialogRetourVente", u"Article", None))
        ___qtablewidgetitem2 = self.table_lignes.horizontalHeaderItem(2)
        ___qtablewidgetitem2.setText(QCoreApplication.translate("DialogRetourVente", u"Qt\u00e9 factur\u00e9e", None))
        ___qtablewidgetitem3 = self.table_lignes.horizontalHeaderItem(3)
        ___qtablewidgetitem3.setText(QCoreApplication.translate("DialogRetourVente", u"Qt\u00e9 retour", None))
        ___qtablewidgetitem4 = self.table_lignes.horizontalHeaderItem(4)
        ___qtablewidgetitem4.setText(QCoreApplication.translate("DialogRetourVente", u"P.U.", None))
        ___qtablewidgetitem5 = self.table_lignes.horizontalHeaderItem(5)
        ___qtablewidgetitem5.setText(QCoreApplication.translate("DialogRetourVente", u"Total", None))
        self.section_title_3.setText(QCoreApplication.translate("DialogRetourVente", u"Motif du retour", None))
        self.label_5.setText(QCoreApplication.translate("DialogRetourVente", u"Motif", None))
        self.combo_motif.setItemText(0, QCoreApplication.translate("DialogRetourVente", u"Erreur de saisie", None))
        self.combo_motif.setItemText(1, QCoreApplication.translate("DialogRetourVente", u"Client s'est ravis\u00e9", None))
        self.combo_motif.setItemText(2, QCoreApplication.translate("DialogRetourVente", u"Produit d\u00e9fectueux", None))
        self.combo_motif.setItemText(3, QCoreApplication.translate("DialogRetourVente", u"Doublon", None))
        self.combo_motif.setItemText(4, QCoreApplication.translate("DialogRetourVente", u"Prix incorrect", None))
        self.combo_motif.setItemText(5, QCoreApplication.translate("DialogRetourVente", u"Autre", None))

        self.label_6.setText(QCoreApplication.translate("DialogRetourVente", u"Notes", None))
        self.label_7.setText(QCoreApplication.translate("DialogRetourVente", u"Montant \u00e0 rembourser :", None))
        self.lbl_total.setText(QCoreApplication.translate("DialogRetourVente", u"0 FC", None))
        self.btn_secondary.setText(QCoreApplication.translate("DialogRetourVente", u"Annuler", None))
        self.btn_primary.setText(QCoreApplication.translate("DialogRetourVente", u"Valider le retour", None))
    # retranslateUi

