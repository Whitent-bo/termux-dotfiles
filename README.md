# Termux Dotfiles & Dracula Theme 🧛‍♂️📱

Configuración completa, estética y productiva para **Termux** en Android, orientada a desarrollo, redes y terminales interactivas con inteligencia artificial.

Incluye tema **Dracula**, tipografía **Nerd Font**, prompt de dos líneas estilo **Kali Linux**, atajos avanzados de sistema y compatibilidad nativa con **Antigravity CLI (`agy`) / Model Context Protocol (MCP)**.

---

## 🚀 Instalación Rápida

En una instalación limpia de Termux, ejecuta:

```bash
pkg update && pkg install -y git
git clone https://github.com/Whitent-bo/termux-dotfiles.git ~/.termux-dotfiles
cd ~/.termux-dotfiles
./install.sh
```

Al terminar, reinicia Termux o ejecuta `source ~/.bashrc`.

### Instalar OpenCode

Para instalar **OpenCode** (agente de código en terminal) mediante Core-Termux:

```bash
cd ~/.termux-dotfiles
./install-opencode.sh
```

El script instala Core-Termux si no existe y luego ejecuta `core install ai --opencode`. Si aparece un menú, elige la opción **1 (glibc, recomendada)**.

---

## 🎨 Características y Temas

- **Paleta Dracula**: Configurada en `colors.properties`, Neofetch, Bat y el shell.
- **Nerd Font**: Tipografía con soporte para glifos e iconos en terminal (`font.ttf`).
- **Prompt Kali Style (2 líneas)**:
  - Línea 1: `┌──(usuario@host)──[ruta]`
  - Línea 2: `└─❯ comando`
- **Banner Neofetch**: Información de sistema al iniciar con arte ASCII personalizado.
- **Historial Avanzado**: Hasta 50.000 comandos con marca de tiempo precisa (`dd/mm/yyyy hh:mm:ss`) y deduplicación.

---

## 🛠️ Herramientas y Atajos

| Comando | Acción | Herramienta |
| :--- | :--- | :--- |
| `update` | Actualizar paquetes del sistema (`pkg update && pkg upgrade`) | `pkg` |
| `install <paquete>` | Instalar paquetes rápidamente | `pkg` |
| `search <término>` | Buscar paquetes disponibles | `pkg` |
| `ll` / `la` | Listado detallado de archivos con iconos y estado git | `eza` |
| `ccat <archivo>` | Visualización de archivos con resaltado de sintaxis | `bat` |
| `ff <patrón>` | Búsqueda ultrarrápida de archivos | `fd` |
| `ports` | Ver puertos locales y servicios en escucha | `ss` |
| `localip` | Ver la IP local asignada por Android | `ip route` |

---

## 🔒 Gestión Segura de Secretos y GitHub MCP

Este repositorio sigue las mejores prácticas de seguridad para **dotfiles**: **ninguna clave ni token personal se almacena en el control de versiones**.

### Cómo conectar tu Token de GitHub:

Tienes dos métodos compatibles sin tocar el código rastreado por Git:

1. **Método automático con GitHub CLI (Recomendado)**:
   ```bash
   gh auth login
   ```
   Tu `.bashrc` detectará automáticamente tu sesión con `gh auth token` y cargará tus credenciales para herramientas y el servidor MCP.

2. **Método mediante archivo local**:
   Copia la plantilla a tu archivo local privado (el cual está protegido por `.gitignore`):
   ```bash
   cp ~/.secrets.env.example ~/.secrets.env
   nano ~/.secrets.env   # Coloca tu token aquí
   chmod 600 ~/.secrets.env
   ```

---

## 📂 Estructura del Repositorio

```text
├── .bashrc                     # Configuración principal del shell
├── .gitignore                  # Reglas para no subir credenciales ni temporales
├── .secrets.env.example        # Plantilla segura para variables de entorno
├── AGENTS.md                   # Reglas de seguridad para Antigravity
├── install.sh                  # Script de instalación y respaldo automático
├── install-opencode.sh         # Instalador de OpenCode vía Core-Termux
├── README.md                   # Esta documentación
├── .agents/
│   └── skills/
│       └── github-push-protection/ # Auditoría automática de secretos antes de push
├── .termux/
│   ├── colors.properties       # Paleta de colores Dracula
│   ├── termux.properties       # Comportamiento de teclado y pantalla
│   └── font.ttf                # Nerd Font con iconos
├── .config/
│   ├── fish/                   # Configuración de Fish shell
│   ├── neofetch/               # Configuración y banner ASCII Dracula
│   └── glow/                   # Configuración para renderizar Markdown
└── .gemini/
    └── config/
        └── mcp_config.json     # Configuración segura para servidores MCP (GitHub, MarkItDown)
```

---

## 🔄 Desinstalación o Reversión

El script de instalación crea respaldos `.bak` de cualquier archivo existente antes de sobrescribirlo. Si deseas revertir cambios:
```bash
cp ~/.bashrc.bak ~/.bashrc
termux-reload-settings
```
