# -*- coding: utf-8 -*-
import os
from qgis.PyQt.QtGui import QIcon
from qgis.core import QgsProcessingProvider
from .algorithm import PadronizarCurvasAlgorithm


class CurvasPadraoProvider(QgsProcessingProvider):
    def loadAlgorithms(self):
        self.addAlgorithm(PadronizarCurvasAlgorithm())

    def id(self):
        return "curvas_padrao"

    def name(self):
        return "Curvas de Nível - Padrão Topográfico"

    def longName(self):
        return self.name()

    def icon(self):
        return QIcon(os.path.join(os.path.dirname(__file__), "icon.svg"))
