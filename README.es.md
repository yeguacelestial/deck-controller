<h1 align="center">Deck Controller</h1>

<p align="center">
  <strong>Usa tu Steam Deck como control Xbox Bluetooth nativo y mouse para Windows — directo desde Quick Settings, sin Decky Loader.</strong>
</p>

<p align="center">
  <a href="README.md">English</a> · <a href="README.es.md">Español</a> · <a href="#instalación">Instalar</a> · <a href="#capturas">Capturas</a> · <a href="docs/preview.mp4">Video HD 60fps</a>
</p>

<p align="center">
  <a href="docs/preview.mp4">
    <img src="docs/images/preview.gif" alt="Deck Controller Preview" width="100%" />
  </a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/SteamOS-LCD%20%26%20OLED-1a9fff?style=flat-square" alt="SteamOS" />
  <img src="https://img.shields.io/badge/Decky%20Loader-No%20Requerido-10e88a?style=flat-square" alt="Sin Decky Loader" />
  <img src="https://img.shields.io/badge/Windows%2011%20%2F%2010-XInput%20Nativo-0078d4?style=flat-square" alt="Windows XInput" />
  <img src="https://img.shields.io/badge/Licencia-MIT-blue?style=flat-square" alt="MIT" />
</p>

---

### Qué hace

- **Sin Decky Loader** — Vive de forma nativa en **Quick Settings (`⋯` → ⚙)** y **`STEAM` → Settings → Bluetooth**, sobrevive a actualizaciones de SteamOS y se navega 100% con la cruceta y **`A`**.
- **Plug & Play real en Windows** — Se detecta como un **Xbox Wireless Controller** nativo (XInput + vibración graduada) *y* un **mouse con ambos trackpads** (derecho = cursor + clic izquierdo, izquierdo = scroll + clic derecho), sin instalar drivers en Windows.
- **Latencia tipo cable, máxima batería** — Cola Bluetooth de un solo paquete, límite de `4W` TDP y GPU a `200 MHz` mientras juegas — restaura todo automáticamente al salir.
- **Pantalla atenuada inteligente (AOD)** — Al conectar atenúa la pantalla y muestra un anillo neon tenue de batería, la portada HD del juego abierto en tu PC y el hint `Mantén (•••) 2s para salir`.
- **En tu idioma** — Se adapta automáticamente al idioma del Steam Deck (ES, EN, FR, DE, PT, IT).

---

## Instalación

Cambia tu Steam Deck a **Modo Escritorio**, abre **Konsole** y ejecuta:

```bash
curl -fsSL https://raw.githubusercontent.com/yeguacelestial/deck-controller/main/install.sh | bash
```

> Asegúrate de tener contraseña en SteamOS (`passwd` en Konsole si nunca la configuraste). Al terminar, vuelve a **Gaming Mode** (o reinicia una vez si es la primera vez que se activa el puente CEF local).

### Empareja una vez y listo

1. Abre **`⋯` → Quick Settings (⚙)** → selecciona **`Emparejar dispositivo`** (`Pair new device`).
2. En Windows, ve a **Configuración → Bluetooth y dispositivos → Agregar dispositivo → `Xbox Wireless Controller`**.
3. Después solo enciende **`Modo control`** (`Controller mode`) — se conecta solo y atenúa la pantalla.
4. ¿Terminaste de jugar? **Mantén `⋯` durante 2 segundos** para volver a usar tu Steam Deck.

---

## Capturas

<table>
  <tr>
    <td width="35%" align="center">
      <img src="docs/images/quick-settings.png" alt="Quick Settings" />
      <br /><sub><strong>Quick Settings (<code>⋯</code> → ⚙)</strong></sub>
    </td>
    <td width="65%" align="center">
      <img src="docs/images/settings-bluetooth.png" alt="Settings Bluetooth" />
      <br /><sub><strong>STEAM → Settings → Bluetooth</strong></sub>
    </td>
  </tr>
  <tr>
    <td colspan="2" align="center">
      <img src="docs/images/dimmed-aod.png" alt="Pantalla atenuada AOD con portada" width="84%" />
      <br /><sub><strong>Pantalla atenuada (AOD)</strong> — Anillo reactivo de batería y portada del juego en PC</sub>
    </td>
  </tr>
</table>

---

## Opcional: Portadas de juegos de PC en la pantalla atenuada

Para ver la portada HD de **cualquier** juego que abras en Windows (Steam, Game Pass, Epic, GOG, carpetas sueltas o emuladores), ejecuta en PowerShell en tu PC (requiere Python 3.10+):

```powershell
git clone https://github.com/yeguacelestial/deck-controller.git
cd deck-controller\windows
powershell -ExecutionPolicy Bypass -File .\install-cover-sync.ps1
```

Encuentra tu Steam Deck automáticamente en la red Wi-Fi, corre en silencio (~0% CPU) y limpia la portada al cerrar el juego.

---

<details>
<summary><strong>Controles y mapeo de botones</strong></summary>

| Control | Acción |
| --- | --- |
| **Mantener `⋯` (2s)** | Salir de Modo control y volver al Steam Deck |
| **Tocar pantalla atenuada** | Despertar pantalla temporalmente (7s) |
| **Botón `STEAM`** | Botón Guía Xbox |
| **`R4 / R5 / L4 / L5`** | `A / B / X / Y` |
| **Trackpad derecho** | Cursor + Clic izquierdo |
| **Trackpad izquierdo** | Scroll (con vibración háptica) + Clic derecho |

</details>

<details>
<summary><strong>Desinstalar</strong></summary>

**Steam Deck:**
```bash
curl -fsSL https://raw.githubusercontent.com/yeguacelestial/deck-controller/main/uninstall.sh | bash
```

**Sincronizador de portadas en Windows:**
```powershell
powershell -ExecutionPolicy Bypass -File .\windows\uninstall-cover-sync.ps1
```

</details>

---

<sub>Licencia MIT · Basado en [`jmedina21/deck-as-controller`](https://github.com/jmedina21/deck-as-controller) con referencia del descriptor Xbox One S modo Windows de [`atar-axis/xpadneo`](https://github.com/atar-axis/xpadneo).</sub>
