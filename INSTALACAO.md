# Instalação do plugin – Curvas de Nível – Padrão Topográfico

Instruções para instalar, atualizar e remover o plugin **Curvas de Nível – Padrão Topográfico** (versão 1.2.0) no QGIS.

> O plugin ainda não está publicado no repositório oficial de complementos do QGIS. A instalação é feita a partir do arquivo ZIP ou da cópia manual da pasta.

## 1. Requisitos

| Item | Requisito |
|---|---|
| QGIS | 3.22 ou superior, série 3.x (declarado em `metadata.txt`). Testado no 3.40.6. |
| Sistema operacional | Windows, Linux ou macOS |
| Dependências externas | Nenhuma. O plugin usa apenas PyQGIS e Qt, que já vêm com o QGIS. |
| Dados de entrada | Camada de **linhas** com campo **numérico** de altitude, carregada no projeto |

> **QGIS 4.x (Qt6):** a versão 1.2.0 não declara compatibilidade com Qt6 e não foi testada no QGIS 4. Use o QGIS 3.x.

## 2. Obter o pacote

Baixe **`curvas_padrao_qgis.zip`** na raiz deste repositório (abra o arquivo no GitHub e clique em **Download raw file**). Não extraia o ZIP para instalar pelo método A.

Estrutura esperada:

```text
curvas_padrao_qgis.zip
└── curvas_padrao/
    ├── __init__.py
    ├── curvas_padrao.py
    ├── provider.py
    ├── algorithm.py
    ├── metadata.txt
    └── icon.svg
```

## 3. Método A – Instalar a partir do ZIP (recomendado)

1. Abra o QGIS.
2. Acesse **Complementos → Gerenciar e instalar complementos…**
3. Clique em **Instalar a partir do ZIP**.
4. Selecione `curvas_padrao_qgis.zip` e clique em **Instalar complemento**.
5. Confirme o aviso de segurança apenas se o arquivo veio deste repositório.

## 4. Método B – Instalação manual

1. Feche o QGIS.
2. Copie a pasta `curvas_padrao/` para a pasta de complementos do perfil:

| Sistema | Caminho padrão (perfil `default`) |
|---|---|
| Windows | `%APPDATA%\QGIS\QGIS3\profiles\default\python\plugins\` |
| Linux | `~/.local/share/QGIS/QGIS3/profiles/default/python/plugins/` |
| macOS | `~/Library/Application Support/QGIS/QGIS3/profiles/default/python/plugins/` |

3. Abra o QGIS e ative o complemento em **Complementos → Gerenciar e instalar complementos… → Instalados**.

## 5. Verificar a instalação

Abra **Processamento → Caixa de Ferramentas** (`Ctrl+Alt+T`). O provedor **Curvas de Nível – Padrão Topográfico** deve aparecer na lista, com o grupo **Cartografia** e o algoritmo **Padronizar curvas de nível (simbologia e labels)**. Também é possível buscar por "curvas" no campo de pesquisa da Caixa de Ferramentas.

## 6. Atualizar

1. Desinstale a versão anterior em **Complementos → Gerenciar e instalar complementos… → Instalados → Desinstalar complemento**.
2. **Reinicie o QGIS.** O Python mantém o módulo antigo em memória, e sem reiniciar o erro corrigido pode continuar aparecendo.
3. Instale o novo ZIP (método A).

## 7. Remover

Em **Complementos → Gerenciar e instalar complementos… → Instalados**, selecione o plugin e clique em **Desinstalar complemento**. No método B, basta apagar a pasta `curvas_padrao/` com o QGIS fechado.

## 8. Solução de problemas

| Sintoma | Causa provável | Solução |
|---|---|---|
| `TypeError: QgsProcessingAlgorithm.parameterAsBool(): not enough arguments` | Versão 1.1.0 ou 1.1.1 ainda carregada | Instale a versão atual e reinicie o QGIS |
| "A camada não foi localizada no projeto" | A camada foi escolhida pelo botão `…` (arquivo) e não está no painel de camadas | Carregue a camada no projeto e selecione-a na lista |
| "O campo de altitude precisa ser numérico" | Campo de cota gravado como texto | Crie um campo decimal com `to_real("campo")` na calculadora de campos |
| Nenhuma curva aparece como mestra | Intervalo incompatível com as cotas (ex.: cotas 101, 103… e intervalo 5) | Confira a equidistância e use intervalo = equidistância × 5 |
| Estilo some ao reabrir | O estilo fica no projeto, não no arquivo | Salve o projeto (`.qgz`) ou exporte o estilo (`.qml`) |
| Plugin não aparece na Caixa de Ferramentas | Complemento instalado mas desativado | Ative-o na aba **Instalados** |
