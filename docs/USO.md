# Uso do plugin

Passo a passo do algoritmo **Padronizar curvas de nível (simbologia e labels)**, com base no vídeo de demonstração gravado no QGIS 3.40.6.

## Vídeo de demonstração

<video controls preload="metadata" playsinline poster="../assets/img/uso/poster.jpg" style="width:100%;border-radius:12px">
  <source src="../media/demo_curvas_de_nivel.mp4" type="video/mp4">
  Seu navegador não reproduz vídeo. Baixe o arquivo <a href="../media/demo_curvas_de_nivel.mp4">demo_curvas_de_nivel.mp4</a>.
</video>

Duração: 47 s, sem narração. Gravado com a versão 1.1.2: os parâmetros de casas decimais e separador, da 1.2.0, não aparecem no diálogo do vídeo. Se o vídeo não abrir no GitHub, baixe [`media/demo_curvas_de_nivel.mp4`](../media/demo_curvas_de_nivel.mp4) ou assista no [site do projeto](https://erisonbarros.github.io/Plugin-Estilodecurvadenivel/docs/USO.html).

## Roteiro do vídeo

| Tempo | Etapa | O que aparece |
|---|---|---|
| 00:00 | Projeto de partida | Curvas geradas do MDT, área de trabalho (KML) e imagem de satélite. Todas as curvas com o mesmo estilo, sem cotas |
| 00:03 | Caixa de Ferramentas | Lista de provedores de Processamento |
| 00:08 | Localizar o algoritmo | **Curvas de Nível – Padrão Topográfico → Cartografia → Padronizar curvas de nível** |
| 00:11 | Diálogo do algoritmo | Parâmetros com os valores padrão e o texto de ajuda à direita |
| 00:31 | Parâmetros definidos | Campo de altitude `ELEV`, intervalo 5, rotulagem "Somente curvas mestras". Clique em **Executar** |
| 00:36 | Resultado sobre a imagem | Mestras mais espessas e cotadas, com buffer branco legível sobre o satélite |
| 00:38 | Resultado sem fundo | Imagem desligada: hierarquia mestras × intermediárias em leitura de planta |
| 00:41 | Detalhe | Cotas 105 m, 110 m, 115 m e 120 m acompanhando a curvatura das linhas |

## Passo a passo

### 1. Preparar a camada de curvas

O algoritmo trabalha sobre uma camada de **linhas** com um campo **numérico** de altitude, já carregada no projeto. No vídeo, a camada `CURVAS DE NÍVEL — contornos` (GeoPackage, EPSG:31985) foi gerada a partir de um MDT.

Se as curvas ainda não existem, elas podem ser geradas do MDT com o algoritmo **Raster → Extração → Contorno** do QGIS ou com o GDAL:

```bash
gdal_contour -a ELEV -i 1.0 mdt.tif "curvas_de_nivel.gpkg" -nln contornos
```

`-a ELEV` define o nome do campo de cota, e `-i 1.0` a equidistância vertical (1 m).

![Projeto de partida: curvas sem hierarquia sobre a imagem de satélite (quadro em 00:00)](../assets/img/uso/quadro_00-00.jpg)

### 2. Abrir o algoritmo

Abra a Caixa de Ferramentas (**Processamento → Caixa de Ferramentas** ou `Ctrl+Alt+T`) e expanda **Curvas de Nível – Padrão Topográfico → Cartografia**. Dê duplo clique em **Padronizar curvas de nível (simbologia e labels)**.

![Algoritmo na Caixa de Ferramentas de Processamento (quadro em 00:08)](../assets/img/uso/quadro_00-08.jpg)

### 3. Preencher os parâmetros

| Campo do diálogo | Valor no vídeo | Como escolher |
|---|---|---|
| Camada de curvas de nível | `CURVAS DE NÍVEL — contornos [EPSG:31985]` | Selecione da lista (camada do projeto) |
| Campo numérico de altitude | `ELEV` | O diálogo abre com `fid`: troque para o campo de cota |
| Intervalo das curvas mestras | 5,0 | Equidistância × 5 |
| Rotulagem | Somente curvas mestras | Recomendado para plantas |
| Tamanho do texto | 8 pt | Aumente em escalas menores |
| Espessura das mestras | 0,35 mm | — |
| Espessura das intermediárias | 0,15 mm | Aproximadamente metade da mestra |
| Sufixo do rótulo | ` m` | Note o espaço antes do `m` |
| Buffer nos rótulos | Sim | Necessário sobre imagens |
| Casas decimais da cota | Automático | Intervalo 5 → `105 m`; intervalo 2,5 → `102,5 m` |
| Separador decimal | Vírgula | Ponto, se o produto exigir |

> O diálogo abre com o campo `fid` sugerido. Se ele não for trocado, o algoritmo usa o identificador da feição como cota e o resultado não terá sentido. Confira esse campo antes de executar.

![Parâmetros preenchidos, com o campo ELEV (quadro em 00:31)](../assets/img/uso/quadro_00-31.jpg)

### 4. Executar e conferir

Clique em **Executar**. O algoritmo termina em menos de um segundo e informa no *Log*: `Estilo e rotulagem aplicados à camada: …`. No painel de camadas, a camada passa a ter duas classes, **Curvas mestras** e **Curvas intermediárias**.

![Resultado sobre a imagem de satélite (quadro em 00:36)](../assets/img/uso/quadro_00-36.jpg)

![Resultado sem a imagem: hierarquia das curvas e cotas (quadro em 00:41)](../assets/img/uso/quadro_00-41.jpg)

### 5. Guardar o estilo

O estilo é aplicado à camada **do projeto**. Para reaproveitá-lo:

- salve o projeto (`.qgz`); ou
- em **Propriedades da camada → Estilo → Salvar estilo…**, grave um `.qml` ou grave o estilo dentro do próprio GeoPackage (opção "No banco de dados").

## Ajustes depois da execução

O resultado é um estilo comum do QGIS e pode ser refinado em **Propriedades da camada**:

- **Simbologia:** cores e espessuras de cada regra.
- **Rótulos:** fonte, distância de repetição e prioridade.
- **Expressão de rótulo:** a expressão gerada pelo plugin pode ser editada em **Rótulos → Valor → ε**. Para mudar só o número de casas ou o separador, é mais simples executar o algoritmo de novo.
