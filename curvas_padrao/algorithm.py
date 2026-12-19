# -*- coding: utf-8 -*-
from qgis.PyQt.QtGui import QColor, QFont
from qgis.core import (
    QgsProcessing, QgsProcessingAlgorithm, QgsProcessingParameterFeatureSource,
    QgsProcessingParameterField, QgsProcessingParameterNumber,
    QgsProcessingParameterEnum, QgsProcessingParameterString,
    QgsProcessingParameterBoolean, QgsProcessingOutputVectorLayer,
    QgsProcessingException, QgsWkbTypes, QgsRuleBasedRenderer, QgsLineSymbol,
    QgsPalLayerSettings, QgsTextFormat, QgsTextBufferSettings,
    QgsVectorLayerSimpleLabeling, QgsProcessingUtils, QgsProject, Qgis,
    QgsProcessingFeatureSourceDefinition, QgsVectorLayer
)
import os


def _casas_decimais(valor, maximo=3):
    """Menor número de casas decimais (0..maximo) que representa o valor."""
    for casas in range(maximo + 1):
        escalado = abs(valor) * (10 ** casas)
        if abs(escalado - round(escalado)) < 1e-6:
            return casas
    return maximo


def _expressao_cota(campo, casas, separador):
    """Expressão QGIS que formata a cota com casas fixas, sem separador de
    milhar e com o separador decimal escolhido (independe do idioma do QGIS).

    Usa aritmética inteira: n = round(|z| * 10^casas); parte inteira = floor(n / 10^casas);
    parte decimal = n % 10^casas, completada com zeros à esquerda.
    """
    k = 10 ** casas
    n = "round(abs({f}) * {k}, 0)".format(f=campo, k=k)
    sinal = "CASE WHEN {n} > 0 AND {f} < 0 THEN '-' ELSE '' END".format(n=n, f=campo)
    inteiro = "to_string(to_int(floor({n} / {k})))".format(n=n, k=k)
    if casas == 0:
        return "{s} || {i}".format(s=sinal, i=inteiro)
    frac = "lpad(to_string(to_int({n} % {k})), {c}, '0')".format(n=n, k=k, c=casas)
    return "{s} || {i} || '{sep}' || {fr}".format(s=sinal, i=inteiro, sep=separador, fr=frac)


def _normalizar_fonte(fonte):
    """Normaliza o caminho da fonte para comparação (barras, caixa, espaços)."""
    if not fonte:
        return ""
    partes = str(fonte).split("|")
    caminho = os.path.normcase(os.path.normpath(partes[0].strip()))
    resto = [x.strip().lower() for x in partes[1:]]
    return "|".join([caminho] + resto)


class PadronizarCurvasAlgorithm(QgsProcessingAlgorithm):
    INPUT = "INPUT"
    FIELD = "FIELD"
    INDEX_INTERVAL = "INDEX_INTERVAL"
    LABEL_MODE = "LABEL_MODE"
    FONT_SIZE = "FONT_SIZE"
    MASTER_WIDTH = "MASTER_WIDTH"
    MINOR_WIDTH = "MINOR_WIDTH"
    UNIT = "UNIT"
    BUFFER = "BUFFER"
    DECIMALS = "DECIMALS"
    DECIMAL_SEP = "DECIMAL_SEP"
    OUTPUT = "OUTPUT"

    def name(self):
        return "padronizar_curvas_de_nivel"

    def displayName(self):
        return "Padronizar curvas de nível (simbologia e labels)"

    def group(self):
        return "Cartografia"

    def groupId(self):
        return "cartografia"

    def shortHelpString(self):
        return (
            "Aplica simbologia diferenciada para curvas mestras e intermediárias "
            "e configura rótulos curvos com buffer. O algoritmo altera o estilo "
            "da camada de entrada no projeto; não modifica a geometria nem os dados."
        )

    def createInstance(self):
        return PadronizarCurvasAlgorithm()

    def flags(self):
        # O algoritmo altera estilo de camadas do projeto (objetos da GUI);
        # por isso deve rodar na thread principal.
        try:
            return super().flags() | QgsProcessingAlgorithm.FlagNoThreading
        except AttributeError:
            return super().flags() | Qgis.ProcessingAlgorithmFlag.NoThreading

    def _localizar_camada_projeto(self, valor, context):
        """Encontra a camada carregada no projeto (por ID, nome ou fonte)."""
        if isinstance(valor, QgsProcessingFeatureSourceDefinition):
            valor = valor.source.staticValue()
        if isinstance(valor, QgsVectorLayer):
            return valor
        valor = str(valor) if valor is not None else ""
        projeto = context.project() or QgsProject.instance()

        camada = projeto.mapLayer(valor)
        if isinstance(camada, QgsVectorLayer):
            return camada

        alvo = _normalizar_fonte(valor)
        for camada in projeto.mapLayers().values():
            if not isinstance(camada, QgsVectorLayer):
                continue
            if camada.name() == valor or _normalizar_fonte(camada.source()) == alvo:
                return camada
        return None

    def initAlgorithm(self, config=None):
        self.addParameter(QgsProcessingParameterFeatureSource(
            self.INPUT, "Camada de curvas de nível",
            [QgsProcessing.TypeVectorLine]
        ))
        self.addParameter(QgsProcessingParameterField(
            self.FIELD, "Campo numérico de altitude",
            parentLayerParameterName=self.INPUT,
            type=QgsProcessingParameterField.Numeric,
            defaultValue=None
        ))
        self.addParameter(QgsProcessingParameterNumber(
            self.INDEX_INTERVAL, "Intervalo das curvas mestras (unidade do campo)",
            type=QgsProcessingParameterNumber.Double, defaultValue=5.0,
            minValue=0.000001
        ))
        self.addParameter(QgsProcessingParameterEnum(
            self.LABEL_MODE, "Rotulagem",
            options=["Somente curvas mestras", "Todas as curvas"],
            defaultValue=0
        ))
        self.addParameter(QgsProcessingParameterNumber(
            self.FONT_SIZE, "Tamanho do texto (pt)",
            type=QgsProcessingParameterNumber.Double, defaultValue=8.0,
            minValue=4, maxValue=30
        ))
        self.addParameter(QgsProcessingParameterNumber(
            self.MASTER_WIDTH, "Espessura das curvas mestras (mm)",
            type=QgsProcessingParameterNumber.Double, defaultValue=0.35,
            minValue=0.05, maxValue=2.0
        ))
        self.addParameter(QgsProcessingParameterNumber(
            self.MINOR_WIDTH, "Espessura das curvas intermediárias (mm)",
            type=QgsProcessingParameterNumber.Double, defaultValue=0.15,
            minValue=0.05, maxValue=2.0
        ))
        self.addParameter(QgsProcessingParameterString(
            self.UNIT, "Sufixo do rótulo", defaultValue=" m"
        ))
        self.addParameter(QgsProcessingParameterBoolean(
            self.BUFFER, "Aplicar buffer branco aos rótulos", defaultValue=True
        ))
        self.addParameter(QgsProcessingParameterEnum(
            self.DECIMALS, "Casas decimais da cota",
            options=["Automático (pelo intervalo)", "0", "1", "2", "3"],
            defaultValue=0
        ))
        self.addParameter(QgsProcessingParameterEnum(
            self.DECIMAL_SEP, "Separador decimal",
            options=["Vírgula (105,5 m)", "Ponto (105.5 m)"],
            defaultValue=0
        ))
        self.addOutput(QgsProcessingOutputVectorLayer(
            self.OUTPUT, "Camada estilizada (mesma camada de entrada)"
        ))

    def processAlgorithm(self, parameters, context, feedback):
        source = self.parameterAsSource(parameters, self.INPUT, context)
        if source is None:
            raise QgsProcessingException("Não foi possível acessar a camada de entrada.")
        if QgsWkbTypes.geometryType(source.wkbType()) != QgsWkbTypes.LineGeometry:
            raise QgsProcessingException("A camada selecionada precisa ser do tipo linha.")

        field = self.parameterAsString(parameters, self.FIELD, context)
        field_idx = source.fields().indexFromName(field)
        if field_idx < 0:
            raise QgsProcessingException("Campo de altitude não encontrado.")
        if not source.fields()[field_idx].isNumeric():
            raise QgsProcessingException("O campo de altitude precisa ser numérico.")

        interval = self.parameterAsDouble(parameters, self.INDEX_INTERVAL, context)
        if interval <= 0:
            raise QgsProcessingException("O intervalo das curvas mestras deve ser maior que zero.")

        label_mode = self.parameterAsEnum(parameters, self.LABEL_MODE, context)
        font_size = self.parameterAsDouble(parameters, self.FONT_SIZE, context)
        master_width = self.parameterAsDouble(parameters, self.MASTER_WIDTH, context)
        minor_width = self.parameterAsDouble(parameters, self.MINOR_WIDTH, context)
        suffix = self.parameterAsString(parameters, self.UNIT, context).replace("'", "''")
        use_buffer = self.parameterAsBool(parameters, self.BUFFER, context)
        decimals_opt = self.parameterAsEnum(parameters, self.DECIMALS, context)
        sep = "," if self.parameterAsEnum(parameters, self.DECIMAL_SEP, context) == 0 else "."

        # Casas decimais da cota. No modo automático, vêm do intervalo das mestras
        # (só mestras) ou da equidistância presumida, intervalo / 5 (todas as curvas).
        if decimals_opt == 0:
            base = interval if label_mode == 0 else interval / 5.0
            decimals = _casas_decimais(base)
        else:
            decimals = decimals_opt - 1

        # Obter a camada original do projeto para aplicar a simbologia nela
        # (e não numa cópia temporária carregada a partir do arquivo).
        layer = self._localizar_camada_projeto(parameters[self.INPUT], context)
        if layer is None:
            raise QgsProcessingException(
                "A camada não foi localizada no projeto. Carregue a camada de "
                "curvas no QGIS e selecione-a na lista do algoritmo."
            )

        field_q = '"' + field.replace('"', '""') + '"'
        master_filter = (
            'abs(abs({f}) - round(abs({f}) / {i}, 0) * {i}) < 0.001'
        ).format(f=field_q, i=interval)

        root = QgsRuleBasedRenderer.Rule(None)
        master_symbol = QgsLineSymbol.createSimple({
            "line_color": "115,75,43,255",
            "line_width": str(master_width),
            "line_width_unit": "MM",
            "line_style": "solid"
        })
        minor_symbol = QgsLineSymbol.createSimple({
            "line_color": "166,126,88,255",
            "line_width": str(minor_width),
            "line_width_unit": "MM",
            "line_style": "solid"
        })

        master_rule = QgsRuleBasedRenderer.Rule(master_symbol)
        master_rule.setLabel("Curvas mestras")
        master_rule.setFilterExpression(master_filter)
        minor_rule = QgsRuleBasedRenderer.Rule(minor_symbol)
        minor_rule.setLabel("Curvas intermediárias")
        minor_rule.setFilterExpression("NOT ({})".format(master_filter))
        root.appendChild(master_rule)
        root.appendChild(minor_rule)
        layer.setRenderer(QgsRuleBasedRenderer(root))

        settings = QgsPalLayerSettings()
        cota = _expressao_cota(field_q, decimals, sep)
        if label_mode == 0:
            settings.fieldName = (
                "CASE WHEN ({f}) IS NOT NULL AND ({test}) "
                "THEN {c} || '{s}' END"
            ).format(f=field_q, test=master_filter, c=cota, s=suffix)
        else:
            settings.fieldName = (
                "CASE WHEN ({f}) IS NOT NULL "
                "THEN {c} || '{s}' END"
            ).format(f=field_q, c=cota, s=suffix)
        settings.isExpression = True

        if hasattr(Qgis, "LabelPlacement"):
            settings.placement = Qgis.LabelPlacement.Curved
        else:
            settings.placement = QgsPalLayerSettings.Curved

        text_format = QgsTextFormat()
        font = QFont("Arial")
        font.setPointSizeF(font_size)
        text_format.setFont(font)
        text_format.setSize(font_size)
        text_format.setColor(QColor(75, 55, 38))

        buffer = QgsTextBufferSettings()
        buffer.setEnabled(use_buffer)
        buffer.setSize(0.8)
        buffer.setColor(QColor(255, 255, 255))
        text_format.setBuffer(buffer)
        settings.setFormat(text_format)

        try:
            settings.repeatDistance = 80
        except Exception:
            pass

        layer.setLabeling(QgsVectorLayerSimpleLabeling(settings))
        layer.setLabelsEnabled(True)
        layer.triggerRepaint()
        feedback.pushInfo("Estilo e rotulagem aplicados à camada: {}".format(layer.name()))

        return {self.OUTPUT: layer.id()}
