# Changelog

Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) e [Versionamento Semântico](https://semver.org/lang/pt-BR/).

## [1.2.0] - 2026-12-18

### Corrigido
- Com intervalo fracionário das mestras (ex.: 2,5 m), a cota era arredondada para inteiro (`102,5` → `103 m`). Agora as casas decimais acompanham o intervalo.
- Altitudes acima de 999 m saíam com separador de milhar do idioma (`1.050 m`). A cota passou a ser montada por aritmética inteira, sem `format_number()`.

### Adicionado
- Parâmetro `DECIMALS` (Casas decimais da cota): automático pelo intervalo, ou fixo de 0 a 3.
- Parâmetro `DECIMAL_SEP` (Separador decimal): vírgula (padrão) ou ponto.

## [1.1.2] - 2026-12-18

### Corrigido
- `TypeError: QgsProcessingAlgorithm.parameterAsBool(): not enough arguments`: o parâmetro `BUFFER` passou a ser lido com `parameterAsBool(parameters, self.BUFFER, context)`.
- O algoritmo passou a rodar na thread principal (`FlagNoThreading`), porque altera o estilo de camadas do projeto.
- A camada de entrada passou a ser localizada no projeto por ID, nome ou fonte normalizada. Antes, um caminho de arquivo podia carregar uma cópia temporária, e o estilo não aparecia.
- Compatibilidade do posicionamento curvo dos rótulos entre versões do QGIS (`Qgis.LabelPlacement.Curved` ou `QgsPalLayerSettings.Curved`).

### Adicionado
- Ícone do plugin e do provedor de Processamento.
- Metadados de autor, página, *tracker* e repositório em `metadata.txt`.

### Documentação
- README em português e inglês, instalação, uso com vídeo de demonstração, conceitos cartográficos e arquitetura do código.
- Site no GitHub Pages gerado a partir do `README.md`, com atualização automática via GitHub Actions.

## [1.1.0]

### Adicionado
- Algoritmo de Processamento "Padronizar curvas de nível (simbologia e labels)": simbologia por regras para mestras e intermediárias, rótulos curvos com sufixo e buffer.
