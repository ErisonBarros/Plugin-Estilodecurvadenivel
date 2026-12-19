# Curvas de Nível – Padrão Topográfico (QGIS)

**Plugin para QGIS (Processing) que padroniza curvas de nível: separa curvas mestras e intermediárias com simbologia por regras e aplica rótulos curvos com buffer, conforme a convenção topográfica.**

> **Estado:** versão 1.2.0 do plugin (pasta `curvas_padrao/`). O fluxo foi testado manualmente no QGIS 3.40.6 (Windows), conforme o [vídeo de demonstração](docs/USO.md); a formatação de cotas da 1.2.0 foi verificada fora do QGIS e ainda precisa ser conferida no QGIS. Ainda não há testes automatizados nem publicação no repositório oficial de complementos do QGIS.

## Stack Tecnológica

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![PyQGIS](https://img.shields.io/badge/PyQGIS-Processing_Framework-589632?style=for-the-badge&logo=qgis&logoColor=white)](https://docs.qgis.org/latest/en/docs/pyqgis_developer_cookbook/processing.html)
[![QGIS](https://img.shields.io/badge/QGIS-3.22%2B_LTR-589632?style=for-the-badge&logo=qgis&logoColor=white)](https://qgis.org/)
[![Qt](https://img.shields.io/badge/Qt-5.15-41CD52?style=for-the-badge&logo=qt&logoColor=white)](https://www.qt.io/)
[![GDAL](https://img.shields.io/badge/GDAL-gdal__contour-5CAE58?style=for-the-badge)](https://gdal.org/programs/gdal_contour.html)

## Metadados do Repositório

![Status](https://img.shields.io/badge/Status-Active-success?style=for-the-badge)
![Versão](https://img.shields.io/badge/Vers%C3%A3o-1.2.0-176B5B?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)
![Escopo](https://img.shields.io/badge/Escopo-Simbologia_e_R%C3%B3tulos-005A9C?style=for-the-badge)

## Português

### Objetivo

Curvas de nível geradas automaticamente a partir de um MDT (por exemplo, com `gdal_contour`) chegam ao QGIS com um único estilo: todas as linhas iguais e sem cotas. Para que a planta tenha leitura topográfica, é preciso destacar as **curvas mestras**, atenuar as **intermediárias** e cotar as linhas com rótulos legíveis sobre qualquer fundo.

O plugin faz isso numa única execução, pela Caixa de Ferramentas de Processamento, com parâmetros explícitos e reprodutíveis. Ele **altera apenas o estilo** da camada: geometria e atributos não são modificados.

### Demonstração em vídeo

[![Demonstração do plugin no QGIS: curvas de nível padronizadas sobre a imagem de satélite](media/demo_curvas_de_nivel.gif)](https://erisonbarros.github.io/Plugin-Estilodecurvadenivel/docs/USO.html)

O vídeo (47 s, sem áudio) mostra o fluxo completo no QGIS 3.40: abrir o algoritmo na Caixa de Ferramentas, preencher os parâmetros, executar e conferir o resultado com e sem a imagem de fundo. O passo a passo, com a minutagem de cada etapa, está em [Uso do plugin](docs/USO.md). Arquivo do vídeo: [`media/demo_curvas_de_nivel.mp4`](media/demo_curvas_de_nivel.mp4).

### O que o algoritmo faz

| Recurso | Implementação |
|---|---|
| Separação mestras × intermediárias | `QgsRuleBasedRenderer` com duas regras, filtradas por expressão sobre o campo de altitude |
| Critério de curva mestra | Altitude múltipla do intervalo informado, com tolerância de 0,001 (unidade do campo) |
| Simbologia | Mestras: 0,35 mm, cor `#734B2B`. Intermediárias: 0,15 mm, cor `#A67E58` (espessuras ajustáveis) |
| Rótulos | Posicionamento curvo ao longo da linha, sufixo de unidade (` m`), buffer branco de 0,8 mm e repetição em linhas longas |
| Rotulagem | Somente mestras ou todas as curvas |
| Formato da cota | Casas decimais automáticas pelo intervalo (5 m → `105 m`; 2,5 m → `102,5 m`), sem separador de milhar, com vírgula ou ponto decimal |
| Dados preservados | Só o renderizador e a rotulagem da camada mudam. Não há escrita no arquivo de origem |

### Arquitetura

Esquema dos componentes do plugin e de como eles se conectam (clique para abrir a versão interativa):

[![Diagrama de arquitetura do plugin](https://gitdiagram.com/erisonbarros/plugin-estilodecurvadenivel/diagram.png)](https://gitdiagram.com/erisonbarros/plugin-estilodecurvadenivel)

### Uso rápido

1. Instale o plugin pelo ZIP [`curvas_padrao_qgis.zip`](curvas_padrao_qgis.zip) (veja [Instalação](INSTALACAO.md)).
2. Carregue a camada de curvas de nível (linhas) no projeto.
3. Abra **Processamento → Caixa de Ferramentas → Curvas de Nível – Padrão Topográfico → Cartografia → Padronizar curvas de nível (simbologia e labels)**.
4. Escolha a camada, o campo de altitude e o intervalo das mestras, e clique em **Executar**.

Também é possível chamar o algoritmo pelo console Python do QGIS:

```python
import processing

processing.run("curvas_padrao:padronizar_curvas_de_nivel", {
    "INPUT": "contornos",          # nome ou ID da camada carregada no projeto
    "FIELD": "ELEV",               # campo numérico de altitude
    "INDEX_INTERVAL": 5,           # mestras nas cotas múltiplas de 5 m
    "LABEL_MODE": 0,               # 0 = só mestras; 1 = todas
    "FONT_SIZE": 8,
    "MASTER_WIDTH": 0.35,
    "MINOR_WIDTH": 0.15,
    "UNIT": " m",
    "BUFFER": True,
    "DECIMALS": 0,               # 0 = automático; 1..4 = 0 a 3 casas
    "DECIMAL_SEP": 0,            # 0 = vírgula; 1 = ponto
})
```

### Parâmetros

| Parâmetro | Chave | Padrão | Observação |
|---|---|---|---|
| Camada de curvas de nível | `INPUT` | — | Camada de linhas **carregada no projeto** |
| Campo numérico de altitude | `FIELD` | — | Ex.: `ELEV`, gerado pelo `gdal_contour -a ELEV` |
| Intervalo das curvas mestras | `INDEX_INTERVAL` | 5,0 | **Valor de cota**, não número de curvas (veja abaixo) |
| Rotulagem | `LABEL_MODE` | Somente mestras | Ou todas as curvas |
| Tamanho do texto | `FONT_SIZE` | 8 pt | 4 a 30 pt |
| Espessura das mestras | `MASTER_WIDTH` | 0,35 mm | 0,05 a 2,0 mm |
| Espessura das intermediárias | `MINOR_WIDTH` | 0,15 mm | 0,05 a 2,0 mm |
| Sufixo do rótulo | `UNIT` | ` m` | Texto acrescentado à cota |
| Buffer nos rótulos | `BUFFER` | Sim | Halo branco de 0,8 mm |
| Casas decimais da cota | `DECIMALS` | Automático | Automático usa as casas do intervalo (só mestras) ou de intervalo ÷ 5 (todas). Ou fixe 0 a 3 |
| Separador decimal | `DECIMAL_SEP` | Vírgula | Ou ponto. Nunca há separador de milhar |

> **Atenção ao intervalo das mestras.** O parâmetro é a **cota** cujos múltiplos serão mestras. Com equidistância de 1 m e uma mestra a cada cinco curvas, use 5. Com equidistância de 2 m, use 10. Com 0,5 m, use 2,5. A regra geral é: intervalo = equidistância × 5.

### Conceitos

Os fundamentos cartográficos (equidistância, curvas mestras, leitura do relevo, cotagem) e os conceitos de implementação em PyQGIS (Processing, renderizador por regras, expressões, rotulagem PAL, *threading*) estão em [Conceitos](docs/CONCEITOS.md) e [Arquitetura do código](docs/ARQUITETURA.md).

### Limitações conhecidas

| Ponto | Consequência | Situação |
|---|---|---|
| Rótulos seguem o posicionamento curvo do QGIS | A orientação "legível no sentido do aclive" não é garantida | Interpretação técnica. Ajuste manual se exigido |
| O estilo é aplicado à camada do projeto | Não fica salvo no arquivo de dados | Salve o projeto ou exporte o estilo (`.qml`) |
| Sem testes automatizados | — | Planejado |

### Estado do repositório

O pacote `curvas_padrao/` contém `metadata.txt` (versão 1.2.0, QGIS mínimo 3.22), `__init__.py`, `curvas_padrao.py` (classe do plugin), `provider.py` (provedor de Processamento), `algorithm.py` (algoritmo) e `icon.svg`. O ZIP instalável está na raiz: `curvas_padrao_qgis.zip`. Histórico de versões em [`CHANGELOG.md`](CHANGELOG.md).

### Documentação

- Site do projeto: <https://erisonbarros.github.io/Plugin-Estilodecurvadenivel/>
- [Instalação do plugin](INSTALACAO.md)
- [Uso do plugin (com vídeo)](docs/USO.md)
- [Conceitos cartográficos](docs/CONCEITOS.md)
- [Arquitetura do código](docs/ARQUITETURA.md)

### Licença e responsabilidade

Licença: **MIT**. Consulte o arquivo [`LICENSE`](LICENSE).

O plugin padroniza a **representação gráfica** das curvas. A qualidade altimétrica depende do MDT ou do levantamento de origem; a equidistância e o padrão gráfico de cada produto devem seguir as especificações do contrato e as normas aplicáveis.

## English

### Purpose

A QGIS Processing algorithm that standardizes contour-line cartography. It identifies index contours from a user-defined elevation interval, applies rule-based styling (thicker index contours, thinner intermediate contours), and sets curved labels with a unit suffix and a white halo. Only the layer style is changed; geometry and attributes are untouched.

### Quick start

1. Install `curvas_padrao_qgis.zip` via **Plugins → Manage and Install Plugins → Install from ZIP**.
2. Load a line layer of contours with a numeric elevation field.
3. Run **Processing Toolbox → Curvas de Nível – Padrão Topográfico → Cartografia → Padronizar curvas de nível (simbologia e labels)**.

The index interval is an **elevation value**, not a count of lines: with a 1 m contour interval and every fifth line as index, use 5.

### Status and limitations

Version 1.2.0. The workflow was manually tested on QGIS 3.40.6 (Windows). Since 1.2.0, label decimals follow the index interval (2.5 m → `102,5 m`), with no thousands separator and a selectable decimal separator. No automated tests and no release on the official QGIS plugin repository yet.

### Documentation

- Project site: <https://erisonbarros.github.io/Plugin-Estilodecurvadenivel/>
- [Installation (PT-BR)](INSTALACAO.md) · [Usage with video (PT-BR)](docs/USO.md) · [Concepts (PT-BR)](docs/CONCEITOS.md) · [Code architecture (PT-BR)](docs/ARQUITETURA.md)

### License

MIT. See [`LICENSE`](LICENSE).
