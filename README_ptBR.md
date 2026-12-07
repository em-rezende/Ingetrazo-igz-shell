# Concha Paramétrica (`igz_shell`) — Plugin para o IngeTrazo

* **Autor:** Ezequiel M. Rezende
* **Data:** 2026-12-07
* **Versão:** 1.0.0
* **Licença:** [GPL-3.0-or-later](https://www.gnu.org/licenses/gpl-3.0.html) (a mesma do IngeTrazo — consulte [LICENSE](https://github.com/ingelibre/ingetrazo/blob/main/LICENSE))

## Visão Geral

O plugin **Concha Paramétrica (`igz_shell`)** é uma ferramenta de modelagem 3D procedural avançada desenvolvida para o **IngeTrazo**. Ele gera malhas tridimensionais de conchas inspiradas na biologia e com precisão matemática, fundamentadas no modelo morfológico de espiral logarítmica de David M. Raup (parâmetros $W$, $D$, $T$ e $S$).

O plugin oferece controle interativo via painel lateral, validação automática de malhas, alinhamento consistente de normais das faces voltadas para fora, cálculo de espessura de parede sem auto-intersecções internas, alternância da parede interna, suavização configurável de arestas por limite de ângulo diedro, escolha de eixos de enrolamento ($X$, $Y$ ou $Z$), sentido horário ou anti-horário (sinistral ou dextral), barra de progresso em tempo real, integração total com o sistema de desfazer/refazer (`SnapshotImport`), suporte nativo a 7 idiomas e 14 predefinições científicas cobrindo as principais morfologias de conchas naturais.

![Conchas Paramétricas no IngeTrazo](screenshots/igz_shell.png)

## Princípios Matemáticos e Geométricos

A geração procedural da geometria 3D baseia-se na geometria diferencial e na cinemática das espirais logarítmicas.

### 1. A Equação de Crescimento Logarítmico

Na morfogênese de conchas naturais, a abertura geradora expande-se exponencialmente à medida que gira em torno do eixo de enrolamento. O fator de crescimento por revolução é governado pela **Taxa de Expansão da Espira (**$W$**)** de Raup.

Para um ângulo de rotação total $\theta \in [0, \theta_{\max}]$ (onde $\theta_{\max} = 2\pi \times \text{voltas}$), a constante de taxa de crescimento $k$ é calculada por:

$$
k = \frac{\ln(W)}{2\pi}
$$

O fator de escala exponencial $E(\theta)$ no ângulo $\theta$ é dado por:

$$
E(\theta) = e^{k \cdot \vert{}\theta\vert{}}
$$

### 2. Os Parâmetros Morfológicos de Raup

O modelo geométrico de Raup utiliza quatro parâmetros fundamentais para descrever a forma da concha:

1. **Taxa de Expansão (**$W$**):** A razão de qualquer dimensão característica da seção após uma rotação completa de $360^\circ$ ($2\pi$ radianos).

2. **Posição da Espira (**$D$**):** A distância do eixo de enrolamento até a margem interna da curva geradora, expressa em relação à distância do eixo até a margem externa.

3. **Taxa de Translação (**$T$**):** A taxa de deslocamento vertical (axial) da curva geradora ao longo do eixo de enrolamento em relação ao crescimento radial.

4. **Razão de Forma da Curva Geradora (**$S$**):** A proporção geométrica (altura dividida pela largura) da seção transversal da abertura.

### 3. Centro da Abertura e Raios Locais

Em qualquer ponto $\theta$ ao longo do trajeto espiral, o centro da seção geradora nas coordenadas cilíndricas canônicas $(r, z)$ é dado por:

$$
r_{\text{centro}}(\theta) = D \cdot E(\theta)
$$

$$
z_{\text{deslocamento}}(\theta) = T \cdot \left(E(\theta) - 1.0\right)
$$

O raio nominal da abertura $R_{\text{abertura}}(\theta)$ varia proporcionalmente:

$$
\text{denom} = 1.0 + D
$$

$$
\text{razao\\_bruta} =
\begin{cases}
\frac{1.0 - D}{\text{denom}} & \text{se } \text{denom} > 0 \\
0.25 & \text{caso contrário}
\end{cases}
$$

$$
\text{razao} = \max\left(0.18, \vert{}\text{razao\\_bruta}\vert{}\right)
$$

$$
R_{\text{abertura}}(\theta) = \max\left(0.02, E(\theta) \cdot \text{razao}\right)
$$

Para curvas geradoras **circulares**:

$$
r_x = R_{\text{abertura}}(\theta)
$$

$$
r_z = R_{\text{abertura}}(\theta) \cdot S
$$

Para curvas geradoras **elípticas**:

$$
r_x = R_{\text{abertura}}(\theta) \cdot \sqrt{S}
$$

$$
r_z = \frac{R_{\text{abertura}}(\theta)}{\sqrt{S}}
$$

### 4. Algoritmo de Deslocamento da Parede Interna Sem Auto-Interseção

Deslocamentos uniformes de malha frequentemente geram auto-intersecções internas quando as superfícies internas colidem com espiras adjacentes ou colapsam em singularidades de raio zero. Para garantir uma malha sólida e consistente, o `igz_shell` calcula um **deslocamento radial interno em relação ao perfil da seção transversal**.

Dada a espessura de parede $t$ informada pelo usuário:

$$
\text{parede\\_local} = t \cdot E(\theta)
$$

$$
\text{parede\\_max\\_segura} = 0.75 \cdot \min(r_x, r_z)
$$

$$
\text{parede\\_segura} = \min(\text{parede\\_local}, \text{parede\\_max\\_segura})
$$

$$
r_{x,\text{interna}} = \max\left(10^{-4}, r_x - \text{parede\\_segura}\right)
$$

$$
r_{z,\text{interna}} = \max\left(10^{-4}, r_z - \text{parede\\_segura}\right)
$$

Quando a opção **Construir parede interna** está desativada, $r_{x,\text{interna}}$ e $r_{z,\text{interna}}$ não são calculados e nenhuma malha interna é gerada.

### 5. Transformação do Eixo de Enrolamento e Sentido

Seja $\phi \in [0, 2\pi]$ o ângulo do perímetro da seção transversal. As coordenadas canônicas no eixo Z de enrolamento $(X_c, Y_c, Z_c)$ são calculadas por:

$$
X_c = \left(r_{\text{centro}} + r_x \cos\phi\right) \cdot \cos\theta \cdot \text{escala}
$$

$$
Y_c = \left(r_{\text{centro}} + r_x \cos\phi\right) \cdot \sin\theta \cdot \text{escala}
$$

$$
Z_c = \left(z_{\text{deslocamento}} + r_z \sin\phi\right) \cdot \text{escala}
$$

Para enrolamento no sentido **Horário (CW / Sinistral)**, os valores de $\theta$ e $z_{\text{deslocamento}}$ têm seus sinais invertidos por $-1.0$.

Em seguida, as coordenadas canônicas são mapeadas para o sistema do mundo com base no **Eixo de Enrolamento** selecionado ($X$, $Y$ ou $Z$) e somadas às coordenadas da **Origem** $(O_x, O_y, O_z)$:

$$
\begin{aligned}
\text{Eixo } Z: \quad & (X, Y, Z) = (X_c + O_x, Y_c + O_y, Z_c + O_z) \\
\text{Eixo } X: \quad & (X, Y, Z) = (Z_c + O_x, Y_c + O_y, -X_c + O_z) \\
\text{Eixo } Y: \quad & (X, Y, Z) = (X_c + O_x, Z_c + O_y, -Y_c + O_z)
\end{aligned}
$$

### 6. Alinhamento de Normais dos Polígonos e Consistência de Orientação

Para evitar faces invertidas (com sombras escuras ou comportamento incorreto na iluminação do visualizador 3D), a ordem dos vértices dos polígonos é verificada e ajustada dinamicamente com base em um vetor de referência externo (*outward hint*).

Para uma face poligonal formada pelos vértices $\mathbf{p}_0, \mathbf{p}_1, \mathbf{p}_2$, o vetor normal geométrico $\mathbf{n}$ é calculado pelo produto vetorial:

$$
\mathbf{n} = (\mathbf{p}_1 - \mathbf{p}_0) \times (\mathbf{p}_2 - \mathbf{p}_0)
$$

Seja $\mathbf{h}$ o vetor de orientação externo (apontando do centro da seção para fora na parede externa, ou da face para o centro na parede interna):

$$
\text{Se } \mathbf{n} \cdot \mathbf{h} < 0, \quad \text{inverte-se a ordem dos vértices: } (\mathbf{p}_0, \mathbf{p}_n, \dots, \mathbf{p}_1)
$$

Isso garante que todas as faces (parede externa, parede interna e tampas de fechamento) fiquem com a orientação da normal perfeitamente voltada para fora.

### 7. Suavização de Arestas por Ângulo Diedro

Após soldar vértices coincidentes na malha gerada, as arestas compartilhadas por exatamente duas faces adjacentes com normais unitárias $\mathbf{n}_1$ e $\mathbf{n}_2$ podem ser marcadas como suavizadas (*soft*) quando **Suavizar arestas** estiver ativado:

$$
\alpha_{\text{diedro}} = \arccos\left(\text{clamp}(\mathbf{n}_1 \cdot \mathbf{n}_2, -1.0, 1.0)\right) \cdot \frac{180^\circ}{\pi}
$$

As arestas que atendem a $\alpha_{\text{diedro}} \le \alpha_{\max}$ (onde $\alpha_{\max}$ é o ângulo máximo configurado em graus) recebem a flag de suavização na malha (`core.mesh.stamp_edge_flags` e/ou `edge.soft`).

## Interface do Usuário e Controles do Painel Lateral

O painel do `igz_shell` pode ser aberto pela barra de ferramentas do IngeTrazo ou pelo menu do plugin. Ele suporta redimensionamento em tempo real (largura mínima de $180\text{ px}$) e mantém os parâmetros salvos no `QSettings`.

### Seletor de Predefinições

Localizado no topo do painel, o menu **Predefinições** permite aplicar instantaneamente 14 modelos de conchas naturais fundamentados em estudos morfológicos científicos.

### Seção: Parâmetros da Concha

| Nome do Controle | Tipo | Faixa / Opções | Descrição | 
| ----- | ----- | ----- | ----- | 
| **Nome** | `QLineEdit` | Texto | Nome do objeto grupo 3D adicionado à cena (ex.: `Shell_Nautilus`). | 
| **Eixo de Enrolamento** | `QComboBox` | `Eixo Z`, `Eixo X`, `Eixo Y` | Define o eixo longitudinal principal de crescimento da espiral. | 
| **Sentido de Enrolamento** | `QComboBox` | `Anti-horário` (dextral), `Horário` (sinistral) | Inverte o sentido de rotação da espiral e a translação axial. | 
| **Curva Geradora (S)** | `QComboBox` | `Circular`, `Elíptica` | Formato do perfil de corte transversal da abertura. | 
| **Razão de Forma (S)** | `QDoubleSpinBox` | $0.10$ a $10.00$ | Razão de aspecto (altura/largura) do perfil da abertura. | 
| **Taxa de Expansão (W)** | `QDoubleSpinBox` | $1.01$ a $25.00$ | Fator de ampliação da abertura a cada volta completa de $360^\circ$ ($W > 1.0$). | 
| **Posição da Espira (D)** | `QDoubleSpinBox` | $0.00$ a $5.00$ | Distância da borda interna da abertura até o eixo de enrolamento. | 
| **Taxa de Translação (T)** | `QDoubleSpinBox` | $-20.00$ a $50.00$ | Taxa de deslocamento vertical/axial por revolução ao longo do eixo. | 
| **Voltas** | `QDoubleSpinBox` | $0.25$ a $12.00$ | Número total de voltas espirais de $360^\circ$. | 
| **Escala** | `QDoubleSpinBox` | $0.01$ a $100.00$ | Fator multiplicador de escala global para a malha da concha. | 
| **Origem (X, Y, Z)** | $3 \times$ `QDoubleSpinBox` | $-100.000,00$ a $+100.000,00$ | Posição nas coordenadas do mundo $(X, Y, Z)$ para inserção da concha. | 
| **Segmentos da Espiral** | `QSpinBox` | $8$ a $720$ | Número de divisões ao longo do comprimento da curva espiral. | 
| **Segmentos do Perfil** | `QSpinBox` | $6$ a $180$ | Número de divisões em volta do anel da abertura. | 
| **Espessura da Parede** | `QDoubleSpinBox` | $0.000$ a $100.000$ | Espessura da parede da concha ajustada pela abertura local. | 
| **Construir parede interna** | `QCheckBox` | Marcado / Desmarcado | Alterna a geração da geometria oca da parede interna. | 
| **Fechar abertura e ápice** | `QCheckBox` | Marcado / Desmarcado | Cria tampas de fechamento no ápice e na abertura. Desabilitado automaticamente se a parede interna estiver desativada. | 
| **Suavizar arestas** e **Ângulo** | `QCheckBox` + `QDoubleSpinBox` | Marcado / Desmarcado; $0.0^\circ$ a $180.0^\circ$ (padrão $30.0^\circ$) | Marca como suavizadas as arestas entre faces adjacentes dentro do ângulo diedro limite na malha gerada. O campo de ângulo fica habilitado quando **Suavizar arestas** está marcado. | 

### Recursos do Menu do Cabeçalho (`⋮`)

* **Carregar do Grupo Selecionado:** Lê os parâmetros salvos em `group.attrs["igz_shell_params"]` de qualquer concha selecionada na cena, preenchendo automaticamente todos os campos do formulário.

* **Focar Campo Nome (`Ctrl+L`):** Atalho de teclado para focar diretamente na caixa de texto do nome.

* **Restaurar Padrões:** Redefine todos os campos para os valores padrão do plugin.

* **Sobre este painel…:** Exibe informações de versão e resumo dos parâmetros matemáticos.

### Seção: Ações e Registro

* **Gerar (`QPushButton`):** Constrói a malha 3D e adiciona o objeto à cena em uma transação atômica desfazível via `SnapshotImport`.

* **Redefinir (`QPushButton`):** Restaura os valores padrão do formulário.

* **Cancelar (`QPushButton`):** Interrompe imediatamente o processo de geração da malha em andamento.

* **Registro (`QTextEdit` e `QPushButton`):** Log de status com indicação de horário e cores por nível (`info`, `ok`, `warn`, `error`), acompanhado pelo botão **Limpar Registro**.

## Predefinições Biológicas Incluídas

O plugin inclui 14 predefinições biológicas validadas que cobrem diversas famílias de moluscos e cefalópodes:

```
┌───────────────────────────────────────────────────────────────────────────────┐
│                       PREDEFINIÇÕES DE CONCHAS NATURAIS                       │
├─────────────────────────────┬──────────────┬──────┬──────┬──────┬──────┬──────┤
│ Nome da Predefinição        │ Curva (S)    │  S   │  W   │  D   │  T   │Escala│
├─────────────────────────────┼──────────────┼──────┼──────┼──────┼──────┼──────┤
│ Nautilus pompilius          │ Circular     │ 1.15 │ 2.85 │ 0.25 │ 0.05 │  1.0x│
│ Planorbis planorbis         │ Circular     │ 1.00 │ 1.85 │ 0.48 │ 0.00 │  2.0x│
│ Ammonoidea sp. (Evoluta)    │ Circular     │ 1.05 │ 2.10 │ 0.62 │ 0.02 │  1.5x│
│ Spirula spirula (Girocone)  │ Circular     │ 1.00 │ 2.15 │ 0.72 │ 0.00 │  2.0x│
│ Helix pomatia (Caracol)     │ Circular     │ 1.05 │ 2.25 │ 0.35 │ 1.65 │ 1.25x│
│ Architectonica perspectiva  │ Elíptica     │ 1.35 │ 1.95 │ 0.42 │ 0.95 │  1.0x│
│ Turritella communis         │ Circular     │ 1.00 │ 1.45 │ 0.38 │ 2.95 │  1.5x│
│ Epitonium scalare           │ Circular     │ 1.00 │ 1.65 │ 0.52 │ 2.45 │ 1.25x│
│ Conus marmoreus             │ Elíptica     │ 1.55 │ 3.10 │ 0.25 │ 2.55 │ 0.25x│
│ Buccinum undatum (Búzio)    │ Elíptica     │ 1.25 │ 2.15 │ 0.36 │ 2.10 │ 0.70x│
│ Cypraea tigris (Búzio-tigre)│ Elíptica     │ 1.75 │ 2.55 │ 0.18 │ 0.70 │  3.0x│
│ Patella vulgata (Lapa)      │ Elíptica     │ 1.25 │ 4.50 │ 0.15 │ 1.60 │  6.0x│
│ Vermicularia spirata        │ Circular     │ 1.00 │ 1.55 │ 0.65 │ 3.40 │  3.0x│
│ Dentalium entalis (Dente)   │ Circular     │ 1.00 │ 1.35 │ 0.20 │ 2.60 │ 10.0x│
└─────────────────────────────┴──────────────┴──────┴──────┴──────┴──────┴──────┘

```

## Instalação e Estrutura de Pastas

Para instalar o plugin no IngeTrazo:

1. Copie a pasta `igz_shell` para o diretório de plugins do IngeTrazo:

   * **Windows:** `%APPDATA%\IngeTrazo\plugins\igz_shell`

   * **Linux / macOS:** `~/.local/share/ingetrazo/plugins/igz_shell`

2. Verifique se a estrutura de arquivos contém os dicionários de tradução na pasta `i18n/`:

```
igz_shell/
├── __init__.py                # Ponto de entrada do plugin e integração com barra de ferramentas/menu
├── core/
│   ├── __init__.py            # Inicialização do pacote core e resolução do tr()
│   ├── limits.py              # Limites de polígonos e verificação de segurança
│   ├── panel.py               # Interface gráfica em PySide6 do painel lateral
│   └── igz_shell.py           # Motor geométrico e geração de malha
├── i18n/
│   ├── de.json                # Alemão / German (Deutsch)
│   ├── en.json                # Inglês / English (US)
│   ├── es.json                # Espanhol / Spanish (Español)
│   ├── fr.json                # Francês / French (Français)
│   ├── it.json                # Italiano / Italian (Italiano)
│   ├── pt_BR.json             # Português do Brasil (Brazilian Portuguese)
│   └── zh.json                # Chinês Simplificado / Chinese (Simplified)
├── icons/
│   ├── igz_shell.svg          # Ícone da concha e ação de geração
│   └── igz_shell_panel.svg    # Ícone do painel lateral na barra de ferramentas
└── screenshots/
    └── igz_shell.png          # Imagem de apresentação da documentação

```

3. Inicie ou recarregue os plugins no IngeTrazo.

## Arquitetura Técnica e Internacionalização

* **Interface e GUI:** PySide6 (Qt for Python).

* **Internacionalização (i18n):** O módulo `core/__init__.py` detecta a localidade do sistema e carrega dinamicamente o arquivo correspondente na pasta `i18n/` (`de`, `en`, `es`, `fr`, `it`, `pt_BR`, `zh`). Caso a chave de tradução não seja encontrada ou o idioma do sistema não esteja presente na lista, a interface utiliza o texto em inglês como padrão (*fallback*).

* **Sistema de Desfazer/Refazer:** Envolvido em `core.history.SnapshotImport` para garantir transações atômicas na cena.

* **Grafo de Cena:** Instancia objetos `core.group.Group` contendo malhas `core.group.Mesh` com vértices formatados em `QVector3D`.

* **Persistência de Metadados:** Armazena os parâmetros completos de geração em `group.attrs["igz_shell_params"]` para inspeção e recarregamento não destrutivo.

## Licença

GPL-3.0-or-later — a mesma licença do IngeTrazo.
Avisos de terceiros estão registrados em [THIRD-PARTY.md](THIRD-PARTY.md).

Consulte <https://www.gnu.org/licenses/gpl-3.0.html>.

Copyright (C) 2026 Ezequiel M. Rezende.

Este programa é um software livre: você pode redistribuí-lo e/ou modificá-lo
sob os termos da Licença Pública Geral GNU, conforme publicada pela Free
Software Foundation, na versão 3 da licença ou (a seu critério) qualquer
versão posterior.

Este programa é distribuído na esperança de que seja útil, mas
**SEM QUALQUER GARANTIA**; sem mesmo a garantia implícita de
**COMERCIALIZAÇÃO** ou **ADEQUAÇÃO A UM DETERMINADO FIM**. Consulte a
Licença Pública Geral GNU para mais detalhes.