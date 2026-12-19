# Arquitetura do código

Como o plugin está organizado e quais recursos do PyQGIS ele usa. Os conceitos cartográficos estão em [Conceitos](CONCEITOS.md).

## 1. Estrutura do pacote

```text
curvas_padrao/
├── __init__.py        # classFactory(iface): ponto de entrada exigido pelo QGIS
├── curvas_padrao.py   # CurvasPadraoPlugin: registra e remove o provedor
├── provider.py        # CurvasPadraoProvider: provedor de Processamento
├── algorithm.py       # PadronizarCurvasAlgorithm: o algoritmo
├── metadata.txt       # nome, versão, QGIS mínimo, autor, links
└── icon.svg
```

Fluxo de carregamento:

```text
QGIS inicia
 └─ __init__.classFactory(iface)
     └─ CurvasPadraoPlugin.initGui()
         └─ processingRegistry().addProvider(CurvasPadraoProvider)
             └─ loadAlgorithms() → PadronizarCurvasAlgorithm
```

O plugin não cria menus nem barras de ferramentas: toda a interação ocorre pela **Caixa de Ferramentas de Processamento**. Com isso, o algoritmo ganha de graça o diálogo de parâmetros, a execução em lote, o uso no Model Designer e a chamada por `processing.run()`.

## 2. Processing Framework

### Provedor

`QgsProcessingProvider` agrupa algoritmos sob um identificador (`curvas_padrao`). O ID completo do algoritmo é `provedor:algoritmo`, ou seja, `curvas_padrao:padronizar_curvas_de_nivel`.

### Algoritmo

`QgsProcessingAlgorithm` define:

| Método | Função |
|---|---|
| `name()`, `displayName()`, `group()`, `groupId()` | Identificação e posição na Caixa de Ferramentas |
| `shortHelpString()` | Texto de ajuda exibido à direita do diálogo |
| `initAlgorithm()` | Declaração dos parâmetros e saídas |
| `flags()` | Comportamento de execução (item 3) |
| `processAlgorithm()` | Execução |
| `createInstance()` | Nova instância para cada execução |

### Parâmetros e leitura com `context`

Os parâmetros são declarados com classes `QgsProcessingParameter*` (`FeatureSource`, `Field`, `Number`, `Enum`, `String`, `Boolean`) e lidos com os métodos `parameterAs*`. **Todos** recebem o `QgsProcessingContext`, porque o valor pode ser uma expressão ou depender do projeto:

```python
use_buffer = self.parameterAsBool(parameters, self.BUFFER, context)
```

Na versão 1.1.1, `parameterAsBool` era chamado sem o `context`, o que gerava `TypeError: QgsProcessingAlgorithm.parameterAsBool(): not enough arguments`. A versão 1.1.2 passa o `context` como terceiro argumento.

## 3. *Threading*: por que `FlagNoThreading`

Por padrão, o QGIS executa `processAlgorithm()` numa **thread de segundo plano**. Este algoritmo, porém, não cria uma camada nova: ele altera o renderizador e a rotulagem de uma camada **que já está no projeto**, objeto ligado à interface gráfica (Qt). Alterar objetos da GUI fora da thread principal pode travar ou fechar o QGIS.

```python
def flags(self):
    return super().flags() | QgsProcessingAlgorithm.FlagNoThreading
```

Com essa flag, o algoritmo roda na thread principal. O custo é desprezível, porque ele não percorre feições: só cria objetos de estilo.

## 4. Localização da camada do projeto

O parâmetro `INPUT` pode chegar como ID da camada, nome, caminho da fonte (`C:/…/CURVAS DE NÍVEL.gpkg|layername=contornos`) ou `QgsProcessingFeatureSourceDefinition` (quando "Apenas feições selecionadas" está marcado). Para um caminho, `QgsProcessingUtils.mapLayerFromString()` pode **carregar uma cópia temporária** da camada. O estilo seria aplicado a essa cópia, e nada mudaria na tela.

A função `_localizar_camada_projeto()` resolve isso procurando, nesta ordem:

1. a definição de fonte, de onde extrai o valor estático;
2. o **ID** da camada no projeto;
3. o **nome** ou a **fonte normalizada** (barras, maiúsculas e minúsculas, sufixos `|layername=`) entre as camadas vetoriais do projeto.

Se nada for encontrado, o algoritmo para com a mensagem "A camada não foi localizada no projeto".

## 5. Simbologia por regras

`QgsRuleBasedRenderer` recebe uma regra raiz sem símbolo e duas regras filhas:

| Regra | Filtro | Símbolo |
|---|---|---|
| Curvas mestras | `abs(abs("ELEV") - round(abs("ELEV") / 5, 0) * 5) < 0.001` | `QgsLineSymbol` 0,35 mm, `115,75,43` |
| Curvas intermediárias | `NOT ( … mesmo filtro … )` | `QgsLineSymbol` 0,15 mm, `166,126,88` |

O nome do campo entra entre aspas duplas (`"ELEV"`), com aspas internas duplicadas, para aceitar nomes com espaços ou acentos. O `abs()` torna o critério válido também para cotas negativas (batimetria, por exemplo).

As duas regras são mutuamente exclusivas e cobrem todas as feições, exceto as de cota nula, que não satisfazem nenhum filtro e ficam sem símbolo.

## 6. Rotulagem (PAL)

`QgsPalLayerSettings` com:

| Propriedade | Valor |
|---|---|
| `fieldName` + `isExpression = True` | Expressão `CASE … END` que devolve a cota formatada ou `NULL` |
| `placement` | `Qgis.LabelPlacement.Curved`, quando existe; senão `QgsPalLayerSettings.Curved` (versões anteriores) |
| `QgsTextFormat` | Arial, tamanho em pt, cor `75,55,38` |
| `QgsTextBufferSettings` | Ativado conforme `BUFFER`, 0,8 mm, branco |
| `repeatDistance` | 80, para repetir a cota em linhas longas |

Expressão no modo "Somente curvas mestras", com intervalo 2,5 m (uma casa decimal) e vírgula:

```text
CASE WHEN ("ELEV") IS NOT NULL AND (<filtro da mestra>)
     THEN CASE WHEN round(abs("ELEV") * 10, 0) > 0 AND "ELEV" < 0 THEN '-' ELSE '' END
       || to_string(to_int(floor(round(abs("ELEV") * 10, 0) / 10)))
       || ',' || lpad(to_string(to_int(round(abs("ELEV") * 10, 0) % 10)), 1, '0')
       || ' m' END
```

### Formatação da cota (desde a 1.2.0)

A cota é montada por **aritmética inteira**, e não com `format_number()`, por dois motivos:

- `format_number()` usa o separador de milhar do idioma do QGIS (`1.050 m` em português);
- o número de casas era fixo (0 para mestras), e com intervalo de 2,5 m a mestra 102,5 aparecia como `103 m`.

Com *c* casas e *k* = 10^*c*:

```text
n            = round(|z| · k)               inteiro, já arredondado
parte inteira = floor(n / k)
parte decimal = n mod k, com zeros à esquerda até c dígitos
cota          = [sinal] parte inteira [separador parte decimal]
```

No modo automático, *c* é o menor número de casas (até 3) que representa exatamente o intervalo das mestras (modo "só mestras") ou intervalo ÷ 5, a equidistância presumida (modo "todas"). Exemplos: 5 → 0 casas; 2,5 → 1 casa; 0,25 → 2 casas. O resultado independe do idioma do QGIS.

Quando a expressão devolve `NULL`, a feição não recebe rótulo. É assim que as intermediárias ficam sem cota sem precisar de rotulagem por regras.

O sufixo digitado pelo usuário tem os apóstrofos duplicados (`'` → `''`) antes de entrar na expressão, para não quebrar a string.

## 7. Saída

O algoritmo devolve `{"OUTPUT": layer.id()}`, declarada como `QgsProcessingOutputVectorLayer`. Isso permite encadeá-lo em modelos do Model Designer, embora a camada devolvida seja a própria camada de entrada.

## 8. Melhorias planejadas

- Opção de curvas auxiliares (meia equidistância, tracejadas).
- Opção de orientar os rótulos no sentido do aclive.
- Testes automatizados com `qgis.testing` em CI.
