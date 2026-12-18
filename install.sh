#!/bin/bash
set -e

echo "==============================================="
echo "   Instalando Termux Dotfiles & Dracula Theme   "
echo "==============================================="

# 1. Actualización de paquetes e instalación de dependencias
echo "[*] Actualizando repositorios e instalando paquetes..."
pkg update -y && pkg upgrade -y
pkg install -y \
  neofetch \
  eza \
  bat \
  fd \
  ripgrep \
  glow \
  git \
  gh \
  curl \
  jq \
  python \
  fish \
  termux-api \
  nodejs-lts

# 2. Asegurar que shebangs de node y npx funcionen en Termux
if command -v termux-fix-shebang >/dev/null 2>&1; then
  echo "[*] Ajustando shebangs para Termux..."
  termux-fix-shebang $PREFIX/bin/npx $PREFIX/bin/npm 2>/dev/null || true
fi

# 3. Creación de directorios necesarios
echo "[*] Creando directorios..."
mkdir -p ~/.termux ~/.config/neofetch ~/.config/glow ~/.config/fish ~/.gemini/config ~/.agents/skills

# 4. Función de respaldo de archivos existentes
backup_file() {
  if [ -f "$1" ] && [ ! -L "$1" ]; then
    cp "$1" "$1.bak"
    echo "    [i] Respaldo creado: $1.bak"
  fi
}

echo "[*] Creando respaldos de archivos anteriores..."
backup_file ~/.bashrc
backup_file ~/.termux/colors.properties
backup_file ~/.termux/termux.properties
backup_file ~/.termux/font.ttf
backup_file ~/.config/neofetch/config.conf
backup_file ~/.config/neofetch/dracula-termux.txt
backup_file ~/.config/glow/glow.yml
backup_file ~/.config/fish/config.fish
backup_file ~/AGENTS.md

# 5. Copia de configuraciones
echo "[*] Copiando configuraciones..."
cp .bashrc ~/
cp .termux/* ~/.termux/
cp .config/neofetch/* ~/.config/neofetch/
cp .config/glow/* ~/.config/glow/
if [ -f ".config/fish/config.fish" ]; then
  cp .config/fish/config.fish ~/.config/fish/
fi

# Copiar reglas y skills de Antigravity si existen
if [ -f "AGENTS.md" ]; then
  cp AGENTS.md ~/
fi
if [ -d ".agents" ]; then
  cp -r .agents/* ~/.agents/
fi

# Copiar configuración de Gemini / Antigravity MCP si existe
if [ -d ".gemini/config" ]; then
  cp -r .gemini/config/* ~/.gemini/config/
fi

# 6. Preparar plantilla de secretos si no existe
if [ ! -f ~/.secrets.env ]; then
  echo "[*] Creando ~/.secrets.env desde la plantilla..."
  cp .secrets.env.example ~/.secrets.env
  chmod 600 ~/.secrets.env
  echo "    [i] Recuerda editar ~/.secrets.env con tu token o ejecutar 'gh auth login'"
fi

# 7. Recargar configuración de Termux
if command -v termux-reload-settings >/dev/null 2>&1; then
  echo "[*] Aplicando estilos visuales en Termux..."
  termux-reload-settings
fi

echo "==============================================="
echo "   ¡Instalación completada exitosamente!       "
echo "   Reinicia tu sesión de Termux o ejecuta:     "
echo "   source ~/.bashrc                            "
echo "==============================================="
