<h1 align="center">Deck Controller</h1>

<p align="center">
  Usa tu Steam Deck como control Xbox Bluetooth nativo y mouse para Windows. Sin Decky Loader.
</p>

<p align="center">
  <a href="README.md">English</a> · <a href="README.es.md">Español</a> · <a href="#instalación">Instalar</a> · <a href="#instalar-con-un-llm">Instalar con IA</a> · <a href="docs/preview.mp4">Video HD</a>
</p>

<p align="center">
  <a href="docs/preview.mp4">
    <img src="docs/images/preview.gif" alt="Deck Controller Preview" width="100%" />
  </a>
</p>

<br />

## Instalación

**1. Instala en tu Steam Deck** — entra a **Modo Escritorio**, abre **Konsole** y ejecuta:

```bash
curl -fsSL https://raw.githubusercontent.com/yeguacelestial/deck-controller/main/install.sh | bash
```

<sub>Requiere contraseña en SteamOS (ejecuta <code>passwd</code> en Konsole si nunca la configuraste). Al terminar vuelve a <strong>Gaming Mode</strong>.</sub>

<br />

**2. Empareja una sola vez**

- Abre **`⋯` → Quick Settings (⚙) → Emparejar dispositivo**.
- En Windows, ve a **Bluetooth y dispositivos → Agregar dispositivo → `Xbox Wireless Controller`**.

<br />

**3. Juega**

- Activa **`Modo control`** — se conecta automático y atenúa la pantalla.
- Mantén **`⋯`** durante **2 segundos** cuando quieras salir.

<br />

**Opcional — Portadas de juegos de PC en la pantalla atenuada** (PowerShell en Windows, Python 3.10+):

```powershell
git clone https://github.com/yeguacelestial/deck-controller.git
cd deck-controller\windows
powershell -ExecutionPolicy Bypass -File .\install-cover-sync.ps1
```

<sub>Desinstalar del Steam Deck: <code>curl -fsSL https://raw.githubusercontent.com/yeguacelestial/deck-controller/main/uninstall.sh | bash</code></sub>

<br />

## Instalar con un LLM

Copia y pega este prompt en Claude Code, Cursor, Antigravity, Codex o tu agente favorito:

```text
Instala Deck Controller desde https://github.com/yeguacelestial/deck-controller en mi Steam Deck (sin Decky Loader).

1. Conéctate a mi Steam Deck por SSH (pídeme la IP y contraseña si las necesitas) o guíame para ejecutar en Konsole (Modo Escritorio):
   curl -fsSL https://raw.githubusercontent.com/yeguacelestial/deck-controller/main/install.sh | bash
2. Verifica que `xbox-link.service` quede activo y que la integración nativa en Quick Settings y Settings → Bluetooth esté instalada.
3. Pregúntame si también quiero las portadas de juegos de PC en la pantalla atenuada; si digo que sí, ejecuta `windows/install-cover-sync.ps1` en mi PC con Windows.
4. Guíame para emparejar `Xbox Wireless Controller` en el Bluetooth de Windows y confirma que Modo control funcione.
```

<br />

## Capturas

<br />

<p align="center">
  <img src="docs/images/quick-settings.png" alt="Quick Settings" width="380" />
</p>
<p align="center">
  <sub>Quick Settings (<code>⋯</code> → ⚙)</sub>
</p>

<br /><br />

<p align="center">
  <img src="docs/images/settings-bluetooth.png" alt="STEAM Settings Bluetooth" width="760" />
</p>
<p align="center">
  <sub>STEAM → Settings → Bluetooth</sub>
</p>

<br /><br />

<p align="center">
  <img src="docs/images/dimmed-aod.png" alt="Pantalla atenuada con aro de batería y portada" width="760" />
</p>
<p align="center">
  <sub>Pantalla atenuada automática con aro de batería, portada del juego en PC y hint de salida</sub>
</p>

<br />

---

<p align="center">
  <sub>Licencia MIT · Basado en <a href="https://github.com/jmedina21/deck-as-controller">deck-as-controller</a> y <a href="https://github.com/atar-axis/xpadneo">xpadneo</a></sub>
</p>
