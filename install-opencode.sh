#!/bin/bash
set -e

echo "==============================================="
echo "   Instalando OpenCode en Termux               "
echo "==============================================="

if command -v opencode >/dev/null 2>&1; then
  echo "[i] OpenCode ya está instalado: $(opencode --version 2>/dev/null)"
  exit 0
fi

if ! command -v core >/dev/null 2>&1; then
  echo "[*] Core-Termux no está instalado. Instalándolo..."
  curl -fsSL https://raw.githubusercontent.com/DevCoreXOfficial/core-termux/main/install.sh | bash
  export PATH="$HOME/.local/bin:$PATH"
fi

if ! command -v core >/dev/null 2>&1; then
  echo "[!] No se pudo instalar Core-Termux. Reabre Termux e inténtalo de nuevo."
  exit 1
fi

echo "[*] Instalando OpenCode con Core-Termux..."
echo "    Si aparece un menú, elige la opción 1 (glibc, recomendada)."
core install ai --opencode

if command -v opencode >/dev/null 2>&1; then
  echo "==============================================="
  echo "   OpenCode instalado: $(opencode --version 2>/dev/null)"
  echo "==============================================="
else
  echo "[!] 'opencode' no está disponible en PATH todavía."
  echo "    Reinicia Termux o ejecuta: source ~/.bashrc"
  exit 1
fi
