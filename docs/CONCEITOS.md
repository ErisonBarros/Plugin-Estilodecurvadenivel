# Conceitos cartográficos

Fundamentos usados pelo plugin para representar o relevo por curvas de nível. A parte de implementação em PyQGIS está em [Arquitetura do código](ARQUITETURA.md).

> Esta página distingue **definições e práticas consolidadas** da literatura de topografia e cartografia, **interpretações técnicas** do autor e **escolhas do plugin**. As escolhas do plugin (cores, espessuras, tamanho de texto) são valores padrão ajustáveis, não exigências normativas.

## 1. Curva de nível

Uma **curva de nível** (isoípsa) é a linha que une pontos do terreno de mesma altitude, projetada sobre o plano da planta. É o resultado da interseção do terreno com uma série de planos horizontais igualmente espaçados.

Propriedades usadas na leitura e na verificação de uma planta:

| Propriedade | Consequência |
|---|---|
| Toda curva é fechada (dentro ou fora da área representada) | Curvas abertas só ocorrem no limite do recorte |
| Curvas não se cruzam nem se tocam | Exceção apenas em paredes verticais ou negativas, tratadas com símbolo próprio |
| A linha de maior declive é perpendicular às curvas | Base para traçar drenagens e perfis |
| Curvas próximas indicam terreno íngreme; afastadas, suave | Base do cálculo de declividade (item 4) |
| Em vales (talvegues), as curvas formam "V" com o vértice voltado para montante | Diferencia vale de crista |
| Em divisores (espigões), o "V" aponta para jusante | — |
| Curvas fechadas concêntricas indicam topo ou depressão | A cota (ou o símbolo de depressão) desfaz a ambiguidade |

## 2. Equidistância vertical

A **equidistância** (*e*) é a diferença de altitude constante entre duas curvas consecutivas. Ela é escolhida em função de:

- **escala** da planta (curvas muito próximas no papel ficam ilegíveis);
- **relevo** da área (terreno plano pede equidistância menor);
- **qualidade altimétrica** dos dados de origem (item 6);
- **finalidade** do produto (projeto de terraplenagem, drenagem, cadastro, planejamento).

Uma regra prática encontrada em textos didáticos de topografia relaciona a equidistância ao denominador da escala *M* por *e ≈ M / 2000* (por exemplo, 1 m em 1:2.000 e 0,5 m em 1:1.000). Essa relação é apenas um ponto de partida: a equidistância de cada trabalho deve seguir o termo de referência ou as especificações do contratante.

No mapeamento sistemático brasileiro, as cartas na escala 1:50.000 usam equidistância de 20 m, com curvas mestras a cada 100 m.

## 3. Curvas mestras e intermediárias

Para facilitar a contagem e a leitura, as curvas são hierarquizadas:

| Tipo | Definição usual | Representação usual |
|---|---|---|
| **Mestra** (ou principal, *index contour*) | Uma a cada cinco curvas, ou seja, cotas múltiplas de 5·*e* | Traço mais espesso, sempre cotada |
| **Intermediária** | As demais | Traço fino, em geral sem cota |
| **Auxiliar** | Meia equidistância, só em áreas muito planas | Traço tracejado ou pontilhado |

Daí a regra usada no plugin: **intervalo das mestras = 5 × equidistância**.

| Equidistância (*e*) | Mestras nas cotas múltiplas de | Parâmetro `INDEX_INTERVAL` |
|---|---|---|
| 0,5 m | 2,5 m | 2,5 |
| 1 m | 5 m | 5 |
| 2 m | 10 m | 10 |
| 5 m | 25 m | 25 |
| 20 m | 100 m | 100 |

O plugin não trata curvas auxiliares.

### Como o plugin decide se uma curva é mestra

Uma curva de cota *z* é mestra quando *z* é múltiplo do intervalo *I*:

```text
| |z| − round(|z| / I) · I | < 0,001
```

A tolerância de 0,001 (na unidade do campo) evita que erros de representação em ponto flutuante classifiquem errado cotas como 105,00000000001. Por isso a comparação não usa o operador de resto (`%`) com igualdade exata.

Exemplo com *I* = 5: 110 → 110/5 = 22 → 22·5 = 110 → diferença 0 → **mestra**. Para 111 → round(22,2) = 22 → 110 → diferença 1 → **intermediária**.

## 4. Declividade a partir das curvas

Entre duas curvas consecutivas, separadas pela distância horizontal *d* no terreno:

```text
d = distância medida na planta × M
i (%) = e / d × 100
θ = arctan(e / d)
```

**Exemplo.** Planta em 1:2.000, *e* = 1 m, curvas a 4 mm uma da outra:
*d* = 0,004 m × 2.000 = 8 m → *i* = 1 / 8 × 100 = **12,5 %** → θ = arctan(0,125) ≈ **7,1°**.

A hierarquia mestras × intermediárias torna essa leitura mais rápida: entre duas mestras consecutivas há exatamente 5·*e* de desnível.

### Cota de um ponto entre curvas

Por interpolação linear ao longo da linha de maior declive:

```text
z_P = z_1 + e · (d_1P / d_12)
```

onde *z₁* é a cota da curva inferior, *d₁P* a distância do ponto à curva inferior e *d₁₂* a distância entre as duas curvas, todas medidas na mesma linha.

## 5. Cotagem e legibilidade

Práticas usuais de cotagem, com o que o plugin faz em cada uma:

| Prática | No plugin |
|---|---|
| Cotar todas as mestras; intermediárias só quando necessário | Modo "Somente curvas mestras" (padrão) |
| Texto acompanhando a curvatura da linha | Posicionamento **curvo** (`Qgis.LabelPlacement.Curved`) |
| Texto não sobreposto ao traço (curva interrompida ou com halo) | **Buffer** branco de 0,8 mm em torno do texto |
| Repetir a cota em curvas longas | Repetição ao longo da linha (`repeatDistance`) |
| Unidade explícita | Sufixo configurável (` m`) |
| Texto lido no sentido do aclive | **Não garantido**: o QGIS escolhe a orientação mais legível |

O buffer é o recurso que permite ler as cotas sobre imagens de satélite ou ortofotos, como mostra o [vídeo de uso](USO.md).

### Cor

O relevo (hipsografia) é tradicionalmente representado em tons de **sépia ou marrom**, separado da hidrografia (azul) e da vegetação (verde). O plugin segue essa tradição com duas tonalidades: a mestra mais escura (RGB 115, 75, 43) e a intermediária mais clara (RGB 166, 126, 88), reforçando a hierarquia também pela cor. Esses valores são **escolhas do plugin**.

## 6. Curvas geradas de MDT e qualidade altimétrica

Curvas obtidas automaticamente de um Modelo Digital do Terreno (por exemplo, com `gdal_contour`, que percorre a grade e interpola as isolinhas célula a célula) herdam as características do MDT:

- **resolução da grade** baixa produz curvas angulosas;
- **ruído** do MDT (vegetação mal filtrada, artefatos de fotogrametria) produz curvas serrilhadas e pequenas curvas fechadas espúrias;
- **equidistância menor que a qualidade vertical do MDT** representa ruído como se fosse relevo.

No Brasil, a exatidão altimétrica é relacionada à equidistância por dois padrões que não devem ser confundidos. No Padrão de Exatidão Cartográfica do Decreto nº 89.817/1984, a classe A altimétrica tem PEC de metade da equidistância e erro-padrão de um terço dela. Já a Especificação Técnica para Controle de Qualidade de Dados Geoespaciais (ET-CQDG, DSG, 2016) adota o PEC-PCD, mais rigoroso para produtos cartográficos digitais: na classe A altimétrica, o PEC é 0,27 vez a equidistância e o erro-padrão, um sexto dela — ou seja, os limites da classe A do decreto correspondem à classe B do PEC-PCD. Confira a versão vigente da ET-CQDG e qual padrão o contrato exige antes de aplicar esses limites.

**Interpretação técnica.** Antes de padronizar o estilo, avalie se a equidistância escolhida é compatível com a qualidade do MDT. O plugin melhora a **representação**; ele não melhora a **qualidade** das curvas.

## 7. Referências

As referências abaixo são citadas a partir do conhecimento do autor da documentação e devem ser conferidas quanto à edição vigente.

- ASSOCIAÇÃO BRASILEIRA DE NORMAS TÉCNICAS. **NBR 13133**: Execução de levantamento topográfico – Procedimento. Rio de Janeiro: ABNT, 2021.
- BRASIL. **Decreto nº 89.817, de 20 de junho de 1984**. Estabelece as Instruções Reguladoras das Normas Técnicas da Cartografia Nacional.
- DIRETORIA DE SERVIÇO GEOGRÁFICO (DSG). **Especificação Técnica para Controle de Qualidade de Dados Geoespaciais (ET-CQDG)**. 1ª edição. Brasília: Exército Brasileiro, 2016.
- IBGE. **Noções básicas de cartografia**. Rio de Janeiro: IBGE, 1999. (Manuais técnicos em geociências, n. 8).
- GDAL. **gdal_contour**. Documentação oficial: <https://gdal.org/programs/gdal_contour.html>.
- QGIS. **PyQGIS Developer Cookbook**. Documentação oficial: <https://docs.qgis.org/latest/en/docs/pyqgis_developer_cookbook/>.
