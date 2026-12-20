<div align="center">

<img src="gcp_capture_studio/assets/logo.svg" width="128" alt="GCP Capture Studio" />

# GCP Capture Studio

**Gravador de tela com desenhos, lupa, zoom e efeitos do mouse em tempo real — e a gravação já chega pronta na linha do tempo do editor de vídeo.**

Livre · Gratuito · Sem cadastro · Linux, Windows e macOS

[![Última versão](https://img.shields.io/github/v/release/cliqueprojeto/GCP-Capture-Studio-Desktop?label=vers%C3%A3o&color=8b5cf6)](https://github.com/cliqueprojeto/GCP-Capture-Studio-Desktop/releases/latest)
[![Downloads](https://img.shields.io/github/downloads/cliqueprojeto/GCP-Capture-Studio-Desktop/total?color=4cc3f5)](https://github.com/cliqueprojeto/GCP-Capture-Studio-Desktop/releases)
[![Licença](https://img.shields.io/badge/licen%C3%A7a-GPL--3.0-34d399)](LICENSE)
![Plataformas](https://img.shields.io/badge/Linux%20%C2%B7%20Windows%20%C2%B7%20macOS-ec4899)

**[⬇️ Baixar](#️-download-e-instalação)** · **[✨ Recursos](#-recursos)** · **[⌨️ Atalhos](#️-atalhos)** · **[🖼️ Telas](#️-telas)** · **[🔐 Privacidade](#-segurança-e-privacidade)** · **[📜 Versões](HISTORICO.md)** · **[❤️ Apoie](#️-apoie-o-projeto)**

🇧🇷 Português · [🇺🇸 English](#-english) · [🇪🇸 Español](#-español)

<img src="docs/screenshots/01-inicio.png" width="900" alt="Tela inicial do GCP Capture Studio" />

</div>

---

## Sobre

O **GCP Capture Studio** faz parte da série de aplicativos **GCP** da [Gestão Cultural Pro](https://www.gestaoculturalpro.com.br). Foi feito para quem grava **aulas, tutoriais e apresentações**:

- **Grave** a tela inteira, uma janela ou uma região, com microfone e som do sistema ao mesmo tempo.
- **Anote ao vivo** enquanto fala — caneta, setas, formas, texto, desfoque, lupa, holofote, zoom acompanhando o mouse e teclas na tela. Tudo entra no vídeo na hora, sem pós-produção.
- **Edite em seguida**: ao parar, abra a gravação no **[GCP-Video Editor](https://github.com/cliqueprojeto/GCP-Video_Editor)**, já na linha do tempo, ou em **Abrir com…** no editor de sua preferência.

Sem cadastro, sem anúncios e com os seus vídeos sempre no seu computador.

## 🆕 Novidades recentes

| Versão | Destaques |
|---|---|
| **1.6.0** | **macOS para Intel e Apple Silicon**, com captura nativa, som do sistema sem programas extras, permissões guiadas e atalhos adaptados; **GCP-Video Editor** como editor padrão e janela **Abrir com…** ao terminar; **atualização aplicada pelo próprio programa** no Mac e no Windows; suporte ao **Hyprland (Omarchy)** na versão principal |
| **1.5.0** | **Nova versão para macOS** (Apple Silicon), com codificação por GPU, atalhos globais, efeitos e envio ao editor |
| **1.4.0** | Editores instalados por **Snap, Flatpak e AppImage** encontrados; **Shotcut e OpenShot** recebem a gravação já na linha do tempo; escolha de qualquer outro editor |
| **1.3.1** | **Windows testado em uso real**: gravações salvas em MP4 e enviadas ao Kdenlive; tema escuro em todas as listas e menus |
| **1.3.0** | **Atualizações pelo GitHub** dentro do programa; novos instaladores `.deb`, `.rpm` e Windows |

O histórico completo está em [HISTORICO.md](HISTORICO.md).

## ✨ Recursos

### 🎬 Gravar e áudio

| | Recurso | Detalhes |
|---|---|---|
| 🖥️ | **Área de gravação** | Tela inteira, janela ou região, com seleção em todos os monitores ao mesmo tempo (cada um identificado pelo nome) |
| ⏯️ | **Controle** | Contagem regressiva configurável, **pausar e retomar** sem perder a gravação e opção de descartar |
| ⚡ | **Aceleração por GPU** | VA-API (AMD/Intel), NVENC, Quick Sync, Media Foundation e VideoToolbox, com queda automática para CPU e teste de desempenho |
| 🎞️ | **Qualidade** | 15, 24, 30 ou 60 quadros por segundo, quatro níveis de qualidade, **MP4 (H.264 + AAC)** e resolução real em monitores com escala |
| 🎙️ | **Áudio** | **Microfone e som do sistema** ao mesmo tempo, com volume próprio; headsets e interfaces USB; medidor de nível e **teste de microfone** |

### ✏️ Anotar em tempo real

- Caneta, marca-texto, seta, linha, retângulo, elipse, **texto** e **desfoque** de áreas sensíveis, com cores, espessura, desfazer, refazer e limpar.
- Tudo o que é desenhado **entra no vídeo na hora**.
- A **barra de ferramentas nunca aparece no vídeo**: um widget discreto que você arrasta para qualquer canto e só expande quando quer, com nome e atalho de cada ferramenta.
- Com mais de um monitor, ela pode ficar em outra tela, como **controle separado** da gravação (macOS e Hyprland).

### 🖱️ Efeitos do mouse

| | Efeito | Detalhes |
|---|---|---|
| 🔴 | **Clique e destaque** | Cores diferentes para os botões esquerdo e direito e destaque do cursor |
| 🔦 | **Holofote** | Escurece a tela e ilumina a região do ponteiro |
| 🔍 | **Lupa** | Centrada exatamente no ponteiro, com tamanho e ampliação ajustáveis |
| 🎯 | **Zoom acompanhando o mouse** | O vídeo aproxima e desliza suavemente para manter em foco o que está perto do ponteiro; moldura e miniatura ao vivo ficam fora do vídeo |
| ⌨️ | **Teclas na tela** | Combinações como `Ctrl + V` aparecem em teclas animadas, com estilo, tamanho e duração ajustáveis; digitação comum (inclusive senhas) nunca é exibida |

### 📷 Webcam e ✂️ edição

- **Webcam** flutuante em círculo, oval, quadrado ou 16:9, com moldura, espelhamento, arrastar para mover e rolar para redimensionar.
- Ao parar, uma janela oferece **abrir no GCP-Video Editor** (editor padrão, com a gravação já na linha do tempo), **Abrir com…** outro programa ou mostrar o arquivo na pasta. Se o editor não estiver instalado, o próprio programa baixa a última versão.
- **Kdenlive**, **Shotcut** e **OpenShot** também recebem a gravação na linha do tempo.
- Editores encontrados mesmo instalados por Snap, Flatpak ou AppImage; "Escolher outro editor…" aceita qualquer programa ou atalho (`.desktop`, AppImage, `.exe`, `.lnk`, `.app`).

### 🔄 Atualizações

O programa verifica versões novas no GitHub ao abrir (frequência em **Configurações › Geral › Atualizações**), mostra as novidades, avisa por notificação, baixa o pacote do seu sistema, **confere o SHA-256** e instala. No Windows e no macOS, o programa é atualizado e reaberto sozinho, sem desinstalar nada; no Linux, o sistema pede a sua senha.

## ⌨️ Atalhos

Todos os atalhos são **globais** (funcionam com qualquer janela em foco), personalizáveis em **Configurações › Atalhos** e podem ser restaurados para o padrão.

| Ação | Atalho padrão |
|---|---|
| Iniciar, pausar e retomar | `F9` |
| Parar e enviar ao editor | `F10` |
| Abrir ou recolher a barra de ferramentas | `Ctrl+Alt+D` |
| Cursor, caneta, marca-texto, seta, linha, retângulo, elipse, texto, desfoque | `Alt+1` … `Alt+9` |
| Limpar desenhos · desfazer · refazer | `Alt+0` · `Ctrl+Alt+Z` · `Ctrl+Alt+Y` |
| Lupa · holofote · destaque · clique · teclas | `Ctrl+Alt+L` · `S` · `H` · `C` · `K` |
| Zoom acompanhando o mouse · aumentar · diminuir | `Ctrl+Alt+X` · `Ctrl+Alt+=` · `Ctrl+Alt+-` |

No macOS, as teclas são as mesmas: **Alt** é a **⌥ Option** e **Ctrl** é a **⌃ Control** (por exemplo, `⌥1` e `⌃⌥D`). Se F9 e F10 controlarem mídia no seu teclado, use `⌃⌥R` para iniciar ou pausar e `⌃⌥P` para parar.

## ⬇️ Download e instalação

Baixe o arquivo do seu sistema na [página da última versão](https://github.com/cliqueprojeto/GCP-Capture-Studio-Desktop/releases/latest).

| Sistema | Arquivo | Como instalar |
|---|---|---|
| **BigLinux, Manjaro, Arch, Omarchy** | `gcp-capture-studio-x.y.z-1-any.pkg.tar.zst` | Abra pelo gerenciador de arquivos (Pamac) e confirme. |
| **Debian 13, Ubuntu 25.04+** | `GCP-Capture-Studio-x.y.z-linux-all.deb` | Dê dois cliques e escolha **Instalar** (precisa dos pacotes do PySide6, que o Ubuntu 24.04 não traz). |
| **Fedora e compatíveis** | `GCP-Capture-Studio-x.y.z-linux-noarch.rpm` | Dê dois cliques e escolha **Instalar**. |
| **Windows 10 (2004+) e 11** | `GCP-Capture-Studio-x.y.z-Windows-x64.exe` | Dê dois cliques e avance. |
| **macOS 13+ Intel** | `GCP-Capture-Studio-x.y.z-Intel-macOS.dmg` | Abra o DMG e arraste o **GCP Capture Studio** para **Aplicativos**. |
| **macOS 13+ Apple Silicon** | `GCP-Capture-Studio-x.y.z-macOS-arm64.dmg` | Abra o DMG e arraste o **GCP Capture Studio** para **Aplicativos**. |

Para saber qual é o seu Mac, abra **menu Apple › Sobre Este Mac**: "Processador Intel" ou "Chip Apple". O GCP-Video Editor pode ser instalado pelo próprio programa.

<details>
<summary><b>Instalar pelo terminal (Linux)</b></summary>

```bash
# BigLinux / Manjaro / Arch
sudo pacman -U ./gcp-capture-studio-*-1-any.pkg.tar.zst

# Debian / Ubuntu
sudo apt install ./GCP-Capture-Studio-*-linux-all.deb

# Fedora
sudo dnf install ./GCP-Capture-Studio-*-linux-noarch.rpm
```
</details>

<details>
<summary><b>Primeiro uso no Windows e no macOS</b></summary>

- **Windows:** o instalador não tem assinatura digital de código; se aparecer "O Windows protegeu o computador", clique em **Mais informações → Executar assim mesmo**.
- **macOS:** o aplicativo não é autenticado pela Apple. Na primeira vez, abra **Ajustes do Sistema › Privacidade e Segurança** e clique em **Abrir Mesmo Assim**. Em seguida, o programa mostra as permissões necessárias, com um botão **Permitir** para cada uma: gravação de tela, microfone, câmera e teclas na tela.
</details>

<details>
<summary><b>Requisitos e limites de cada sistema</b></summary>

**Linux** — funciona melhor no **KDE Plasma 6 (Wayland)**, onde a barra, a lupa e a moldura do zoom ficam fora do vídeo e os atalhos são globais. Em outros ambientes Wayland (GNOME), a gravação usa o portal do sistema e a lupa e o zoom aparecem só no vídeo. Para os efeitos de clique e de teclas, o usuário precisa estar no grupo `input` (padrão no BigLinux e no Manjaro). No **Hyprland** (Omarchy), o programa registra as próprias regras de janela e, com mais de um monitor, a barra fica no que não está sendo gravado.

**Windows** — tela inteira e região (a gravação por janela usa a seleção por região); microfone e som do sistema usam os dispositivos padrão; a exclusão da barra e da lupa do vídeo requer Windows 10 versão 2004 ou mais nova.

**macOS** — macOS 13 ou mais novo, em Intel e Apple Silicon; tela inteira, janela (a área em que ela está) e região. O som do sistema é gravado sem programas extras. A codificação por GPU depende do modelo do Mac; sem ela, o programa usa a CPU.

**Situação dos testes** — desenvolvido e testado no BigLinux com KDE Plasma (Wayland), no Hyprland e em uso real no Windows 11 e no macOS 15 com processador Intel. A versão para Apple Silicon é conferida automaticamente na geração do instalador. Os pacotes `.deb` e `.rpm` têm as dependências conferidas automaticamente, mas ainda não foram testados em uso real nessas distribuições. Relatos são bem-vindos na aba [Issues](https://github.com/cliqueprojeto/GCP-Capture-Studio-Desktop/issues).
</details>

<details>
<summary><b>Verificar a integridade do download</b></summary>

Os hashes SHA-256 de todos os arquivos ficam em `SHA256SUMS.txt`, na própria versão:

```bash
sha256sum -c SHA256SUMS.txt --ignore-missing
```
</details>

## 🖼️ Telas

| Anotar ao vivo | Lupa |
|---|---|
| <img src="docs/screenshots/02-anotacoes.png" alt="Anotações em tempo real" /> | <img src="docs/screenshots/04-lupa.png" alt="Lupa" /> |
| **Teclas e holofote** | **Contagem regressiva** |
| <img src="docs/screenshots/05-teclas.png" alt="Combinações de teclas" /> | <img src="docs/screenshots/03-contagem.png" alt="Contagem regressiva" /> |
| **Efeitos do mouse** | **Atalhos personalizáveis** |
| <img src="docs/screenshots/08-config-efeitos.png" alt="Efeitos do mouse" /> | <img src="docs/screenshots/09-config-atalhos.png" alt="Atalhos" /> |
| **Webcam** | **Configurações gerais** |
| <img src="docs/screenshots/07-config-webcam.png" alt="Webcam" /> | <img src="docs/screenshots/06-config-geral.png" alt="Configurações gerais" /> |
| **Atualizações** | **Aviso de nova versão** |
| <img src="docs/screenshots/11-atualizacoes.png" alt="Atualizações" /> | <img src="docs/screenshots/12-nova-versao.png" alt="Aviso de nova versão" /> |
| **Permissões guiadas (macOS)** | **Gravação pronta** |
| <img src="docs/screenshots/13-permissoes-mac.png" alt="Permissões no macOS" /> | <img src="docs/screenshots/14-gravacao-pronta.png" alt="Gravação pronta" /> |

## 🔐 Segurança e privacidade

- **As gravações ficam no seu computador**: o programa não exige conta e não envia vídeos, áudio nem dados de uso para servidores.
- **Teclas na tela sem risco**: só combinações com Ctrl, Alt ou Super e teclas especiais são lidas; digitação comum e senhas nunca aparecem, e nada é armazenado.
- **Desfoque** para esconder dados sensíveis durante a gravação.
- A internet só é usada para consultar e baixar atualizações no GitHub (pode ser desligada) e abrir os links que você escolher; cada atualização é conferida pelo **SHA-256**.

## 🛠️ Desenvolvimento

```bash
git clone https://github.com/cliqueprojeto/GCP-Capture-Studio-Desktop.git
cd GCP-Capture-Studio-Desktop
python3 -m gcp_capture_studio            # roda a partir do código
python3 -m gcp_capture_studio --selftest # confere captura, codificadores e efeitos
sh packaging/build-pkg.sh                # .pkg.tar.zst (Arch/Manjaro/BigLinux)
sh packaging/build-linux.sh              # .deb e .rpm
sh packaging/macos/build.sh              # .app e .dmg (no macOS, com packaging/macos/requirements.txt em um venv)
```

Estrutura: `gcp_capture_studio/engine` (portal/PipeWire, pipeline GStreamer, codificadores, áudio e efeitos), `ui` (telas, anotações, webcam, configurações), `platform` (atalhos globais, ponteiro, cliques e teclas em cada sistema), `editor` (envio ao GCP-Video Editor e projetos do Kdenlive, Shotcut e OpenShot), `updater.py` e `packaging`. Os instaladores são gerados pelo workflow [Instaladores](.github/workflows/release.yml) a cada tag `vX.Y.Z`, com o `.deb` e o `.rpm` instalados em contêineres para conferir as dependências.

**Tecnologias:** Python · Qt 6 (PySide6) · GStreamer · PipeWire e portal de desktop (Linux) · Direct3D 11 e WASAPI (Windows) · ScreenCaptureKit (macOS).

Sugestões e problemas: aba [Issues](https://github.com/cliqueprojeto/GCP-Capture-Studio-Desktop/issues).

## ❤️ Apoie o projeto

O GCP Capture Studio é gratuito e sem anúncios. Se ele ajuda no seu trabalho, considere apoiar o desenvolvimento — também pelo botão **Apoie o projeto** dentro do programa:

| PIX (Brasil) | Stripe (internacional) |
|---|---|
| <img src="docs/pix-qrcode.png" width="200" alt="QR Code PIX" /> | [**Contribuir via Stripe →**](https://donate.stripe.com/fZu4gzeBSfhbd7451F6Ri00) |
| <details><summary>Código PIX copia e cola</summary><code>00020126850014br.gov.bcb.pix0136e474b71b-7491-4eac-992f-632652e5a4eb0223DEV GESTAO CULTURAL PRO5204000053039865802BR5915BRUNO ALBERTINI6006BRASIL62200516ChromeExtensions63042B27</code></details> | Qualquer valor, checkout seguro. |

O apoio é voluntário: todas as funções estão disponíveis sem contribuição.

## 📄 Licença

**Software livre** sob a [GNU General Public License v3.0](LICENSE) ou posterior: você pode redistribuí-lo e modificá-lo nesses termos. Ele é distribuído na esperança de ser útil, mas **sem nenhuma garantia**. Qt, GStreamer, FFmpeg, x264 e Kdenlive são projetos de terceiros e mantêm suas próprias licenças.

Desenvolvido por **Bruno Albertini** · [Gestão Cultural Pro](https://www.gestaoculturalpro.com.br).

---

## 🇺🇸 English

**GCP Capture Studio** is a screen recorder for lessons, tutorials and presentations, with live drawing, magnifier, zoom and mouse effects — and the recording lands ready on your video editor's timeline. For Linux, Windows and macOS; no account, no ads, your videos stay on your computer.

- **Record:** full screen, window or region across all monitors; countdown, pause/resume; GPU encoding (VA-API, NVENC, Quick Sync, Media Foundation, VideoToolbox) with CPU fallback; 15–60 fps; MP4 (H.264 + AAC).
- **Audio:** microphone and system sound at the same time, each with its own volume; level meter and mic test.
- **Live annotations:** pen, highlighter, arrow, shapes, text and blur — burned into the video instantly, while the toolbar never shows up in the recording.
- **Mouse effects:** click rings, cursor highlight, spotlight, magnifier, zoom that follows the pointer and on-screen key combos (regular typing and passwords are never shown).
- **Webcam:** circle, oval, square or 16:9 overlay with frame and mirroring.
- **Edit:** when you stop, open the recording on the **GCP-Video Editor** timeline or pick another editor with **Open with…** (Kdenlive, Shotcut, OpenShot or any program).
- **macOS:** installers for Intel and Apple Silicon (macOS 13+), native capture, system sound with no extra drivers.
- **Global, customizable shortcuts** and in-app updates from GitHub with SHA-256 verification.

Download the installer for your system from the [latest release](https://github.com/cliqueprojeto/GCP-Capture-Studio-Desktop/releases/latest). Interface in Portuguese. Free software under the [GPL-3.0](LICENSE). Developed by **Bruno Albertini** · [Gestão Cultural Pro](https://www.gestaoculturalpro.com.br).

## 🇪🇸 Español

**GCP Capture Studio** es un grabador de pantalla para clases, tutoriales y presentaciones, con dibujos, lupa, zoom y efectos del ratón en tiempo real — y la grabación llega lista a la línea de tiempo de tu editor de vídeo. Para Linux, Windows y macOS; sin registro, sin anuncios y con tus vídeos en tu ordenador.

- **Grabar:** pantalla completa, ventana o región en todos los monitores; cuenta regresiva, pausa y reanudar; codificación por GPU con respaldo en CPU; 15–60 fps; MP4 (H.264 + AAC).
- **Audio:** micrófono y sonido del sistema a la vez, cada uno con su volumen; medidor de nivel y prueba de micrófono.
- **Anotaciones en vivo:** bolígrafo, resaltador, flecha, formas, texto y desenfoque — entran en el vídeo al instante, y la barra de herramientas nunca aparece en la grabación.
- **Efectos del ratón:** clics, resaltado del cursor, foco, lupa, zoom que sigue al puntero y combinaciones de teclas en pantalla (la escritura normal y las contraseñas nunca se muestran).
- **Webcam:** círculo, óvalo, cuadrado o 16:9, con marco y espejo.
- **Editar:** al detener, abre la grabación en la línea de tiempo de **GCP-Video Editor** o elige otro editor con **Abrir con…** (Kdenlive, Shotcut, OpenShot o cualquier programa).
- **macOS:** instaladores para Intel y Apple Silicon (macOS 13+), captura nativa y sonido del sistema sin controladores extra.
- **Atajos globales personalizables** y actualizaciones desde GitHub con verificación SHA-256.

Descarga el instalador de tu sistema en la [última versión](https://github.com/cliqueprojeto/GCP-Capture-Studio-Desktop/releases/latest). Interfaz en portugués. Software libre bajo la [GPL-3.0](LICENSE). Desarrollado por **Bruno Albertini** · [Gestão Cultural Pro](https://www.gestaoculturalpro.com.br).

---

<div align="center">

Desenvolvido por **[Bruno Albertini | Gestão Cultural Pro](https://www.gestaoculturalpro.com.br)**

<sub>Série GCP · <a href="https://github.com/cliqueprojeto">github.com/cliqueprojeto</a></sub>

</div>
