<p align="center">
  <img src="docs/images/banner.jpg" alt="Deck Controller Banner" width="100%" />
</p>

<h1 align="center">Deck Controller</h1>

<p align="center">
  <strong>Convierte tu Steam Deck en un control Xbox Bluetooth nativo de latencia ultrabaja + mouse con ambos trackpads para PC Windows — directo desde Quick Settings y Configuración de Bluetooth en SteamOS, SIN Decky Loader.</strong>
</p>

<p align="center">
  <a href="README.md">English</a> · <a href="README.es.md">Español</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/SteamOS-LCD%20%26%20OLED-1a9fff?style=flat-square" alt="SteamOS" />
  <img src="https://img.shields.io/badge/Decky%20Loader-No%20Requerido-10e88a?style=flat-square" alt="Sin Decky Loader" />
  <img src="https://img.shields.io/badge/Windows%2011-XInput%20Nativo%20%2B%20Vibraci%C3%B3n-0078d4?style=flat-square" alt="Windows XInput" />
  <img src="https://img.shields.io/badge/Licencia-MIT-blue?style=flat-square" alt="Licencia MIT" />
</p>

---

## Características principales

- **Sin Decky Loader** — Funciona únicamente con Python 3 nativo de SteamOS + `systemd --user`, instalado en `/var/lib/deck-controller` y `~/.local/share/deck-controller` para sobrevivir a las actualizaciones de SteamOS.
- **Integración nativa en SteamOS (100% navegable con controles)** — Vive dentro de **Quick Settings (`⋯` → ⚙)** y **`STEAM` → Settings → Bluetooth** como filas nativas de SteamOS. Todo es navegable con cruceta/stick y botón **`A`** (sin necesidad de tocar la pantalla) y cambia de idioma automáticamente según el idioma del Steam Deck (**español, inglés, francés, alemán, portugués e italiano**).
- **XInput nativo en Windows + Vibración graduada Plug-and-Play** — Usa el descriptor Bluetooth oficial modo Windows de Xbox One S (`045E:02FD`), enlazándose de forma nativa con `xinputhid.sys` / `GameInput` (`IG_00`) con vibración graduada en ambos motores hápticos + Impulse Triggers integrados. **Sin drivers extra en Windows.**
- **Ambos Trackpads simultáneos (Mouse y Scroll Plug-and-Play)** — Expone una segunda colección HID (`Report ID 0x05`) para que Windows detecte un mouse HID nativo al mismo tiempo que el control Xbox:
  - **Trackpad derecho**: cursor fluido + clic izquierdo al presionar
  - **Trackpad izquierdo**: scroll vertical/horizontal con feedback háptico + clic derecho al presionar
  - **Botones traseros**: `R4 = A`, `R5 = B`, `L4 = X`, `L5 = Y` · **`STEAM`** = Botón Guía Xbox
- **Latencia tipo cable + Máximo ahorro de batería** — Cola Bluetooth `MAX_IN_FLIGHT = 1`, prioridad `nice -15`, enlace activo sin sniff, límite `TDP 4W`, GPU fija a `200 MHz`, CPU limitada a `2.4 GHz` sin picos de boost y `balance_power` EPP — restaurando automáticamente todos los valores originales de fábrica al salir.
- **Pantalla atenuada (AOD) + Portada Hero universal del juego en PC** — Atenúa automáticamente la pantalla ~1.5 s después de conectar para mostrar un anillo neon tenue con el `%` de batería, el hint de salida `Mantén (•••) 2s para salir de modo control`, y (con el complemento opcional para Windows) la portada Hero HD en pantalla completa de **cualquier** juego abierto en tu PC (Steam, Xbox/Game Pass, Epic, GOG, carpetas sueltas, emuladores) con color neon reactivo que se limpia automáticamente al cerrar el juego.

---

## Capturas reales

<table>
  <tr>
    <td width="38%" align="center">
      <img src="docs/images/quick-settings.png" alt="Integración en Quick Settings" />
      <br /><sub><strong>Quick Settings (<code>⋯</code> → ⚙)</strong> — Opciones nativas navegables con D-pad</sub>
    </td>
    <td width="62%" align="center">
      <img src="docs/images/settings-bluetooth.png" alt="Integración en Configuración de Bluetooth" />
      <br /><sub><strong>STEAM → Settings → Bluetooth</strong> — Switches nativos de SteamOS</sub>
    </td>
  </tr>
  <tr>
    <td colspan="2" align="center">
      <img src="docs/images/dimmed-aod.png" alt="Pantalla atenuada AOD con anillo de batería y portada del juego" width="82%" />
      <br /><sub><strong>Pantalla atenuada (AOD)</strong> — Anillo neon reactivo de batería, portada Hero atenuada y hint de salida</sub>
    </td>
  </tr>
</table>

---

## Instalación en Steam Deck (sin Decky Loader)

> **Requisito previo:** Tener una contraseña de usuario configurada en SteamOS (si nunca la has creado, ejecuta `passwd` en Konsole una vez).

### Opción 1 — Instalación en 1 línea (Recomendada)

Cambia a **Modo Escritorio (Desktop Mode)**, abre **Konsole** y ejecuta:

```bash
curl -fsSL https://raw.githubusercontent.com/yeguacelestial/deck-controller/main/install.sh | bash
```

### Opción 2 — Clonar e instalar

```bash
git clone https://github.com/yeguacelestial/deck-controller.git
cd deck-controller
./install.sh
```

> **Nota de primera vez:** Si es la primera vez que se habilita `.cef-enable-remote-debugging`, regresa a **Gaming Mode** (o reinicia una vez) para que aparezcan los switches nativos en Steam.

---

## Emparejamiento inicial con Windows

1. En **Gaming Mode**, abre **`⋯` → Quick Settings (⚙)** (o **`STEAM` → Settings → Bluetooth**).
2. Baja con la cruceta a **`Pair new device` / `Emparejar dispositivo`** y presiona **`A`** (visible durante 3 minutos).
3. En Windows 11/10, abre **Configuración → Bluetooth y dispositivos → Agregar dispositivo → Bluetooth**.
4. Selecciona **`Xbox Wireless Controller`**.
5. ¡Listo! A partir de ahí solo activa **`Controller mode` / `Modo control`** y se conectará automáticamente a tu PC entrando en pantalla atenuada.

---

## Controles y cómo salir

| Acción | Control |
| --- | --- |
| **Encender / Apagar Modo control** | Switch **`Controller mode` / `Modo control`** en `⋯ → ⚙` o `STEAM → Settings → Bluetooth` |
| **Salir al instante y volver al Steam Deck** | **Mantén presionado `⋯` durante 2 segundos** |
| **Despertar pantalla atenuada (7s)** | Toca la pantalla atenuada (o toque corto en `⋯`) |
| **Botón Guía Xbox** | Botón `STEAM` |
| **Botones traseros** | `R4 = A` · `R5 = B` · `L4 = X` · `L5 = Y` |
| **Cursor + Clic izquierdo** | Trackpad derecho |
| **Scroll vertical/horizontal + Clic derecho** | Trackpad izquierdo |

---

## Opcional: Sincronizar portadas de juegos desde Windows

Para que la pantalla atenuada muestre automáticamente la portada Hero HD de cualquier juego que abras en Windows (y la quite al cerrarlo), ejecuta en PowerShell en tu PC (requiere Python 3.10+):

```powershell
git clone https://github.com/yeguacelestial/deck-controller.git
cd deck-controller\windows
powershell -ExecutionPolicy Bypass -File .\install-cover-sync.ps1
```

- Descubre automáticamente la IP de tu Steam Deck en tu red local (o puedes pasar `-DeckIP 192.168.x.x`).
- Se ejecuta en silencio al iniciar sesión sin dependencias externas y ~0% de CPU.
- Para desinstalar en Windows: `powershell -ExecutionPolicy Bypass -File .\uninstall-cover-sync.ps1`.

---

## Desinstalación (Steam Deck)

```bash
curl -fsSL https://raw.githubusercontent.com/yeguacelestial/deck-controller/main/uninstall.sh | bash
```

Elimina todos los archivos y restaura tu Steam Deck a su configuración original de fábrica.

---

## Créditos y Licencia

- Basado en el demonio `sdcd` de [`jmedina21/deck-as-controller`](https://github.com/jmedina21/deck-as-controller) (Licencia MIT), ampliado con descriptor Bluetooth modo Windows Xbox One S (`045E:02FD`), doble trackpad HID (`Report ID 0x05`), baja latencia `MAX_IN_FLIGHT = 1`, auto-trust BlueZ, ahorro energético de hardware, integración nativa sin Decky Loader y sincronización universal de portadas Hero.
- Descriptor Bluetooth Xbox One S modo Windows basado en documentación de [`atar-axis/xpadneo`](https://github.com/atar-axis/xpadneo).
- Distribuido bajo **Licencia MIT** — ver [LICENSE](LICENSE).
