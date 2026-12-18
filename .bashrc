# Run neofetch on startup
if command -v neofetch &> /dev/null; then
    neofetch
fi

# Dracula: configuración interactiva para Termux (Bash + Nerd Font).
if [[ $- == *i* ]]; then
    export BAT_THEME='Dracula'
    export LESS='-R'
    export LS_COLORS='di=38;2;189;147;249:ln=38;2;139;233;253:ex=38;2;80;250;123:fi=38;2;248;248;242'

    if command -v eza >/dev/null 2>&1; then
        alias ls='eza --group-directories-first --icons=auto'
        alias ll='eza --long --group --header --git --icons=auto'
        alias la='eza --all --long --group --header --git --icons=auto'
    fi
    command -v bat >/dev/null 2>&1 && alias ccat='bat --paging=never --style=plain'
    command -v fd >/dev/null 2>&1 && alias ff='fd'

    alias update='pkg update && pkg upgrade'
    alias install='pkg install'
    alias search='pkg search'
    alias ports='ss -tulpen'
    alias localip='ip route get 1.1.1.1'

    # Estilo Kali: primera línea con usuario/equipo/ruta, segunda para comandos.
    PS1='\[\e[38;2;189;147;249m\]┌──(\[\e[38;2;248;248;242m\]\u\[\e[38;2;98;114;164m\]@\h\[\e[38;2;189;147;249m\])──[\[\e[38;2;139;233;253m\]\w\[\e[38;2;189;147;249m\]]\[\e[0m\]\n\[\e[38;2;189;147;249m\]└─\[\e[38;2;80;250;123m\]❯ \[\e[0m\]'
fi

# --- Autocompletado de comandos ---
if [ -f /data/data/com.termux/files/usr/share/bash-completion/bash_completion ]; then
  . /data/data/com.termux/files/usr/share/bash-completion/bash_completion
elif [ -f /etc/bash_completion ]; then
  . /etc/bash_completion
fi

# Mejoras de autocompletado (ignorar mayúsculas/minúsculas)
if [[ $- == *i* ]]; then
  bind "set completion-ignore-case on"
  bind "set show-all-if-ambiguous on"
fi

# --- Historial de Comandos Avanzado ---
# Aumentar capacidad del historial
export HISTSIZE=50000
export HISTFILESIZE=100000

# Evitar comandos duplicados y espacios en blanco al inicio
export HISTCONTROL=ignoredups:erasedups:ignorespace

# Añadir fecha y hora exacta a cada comando registrado
export HISTTIMEFORMAT="%d/%m/%Y %H:%M:%S "

# Guardar y acumular el historial entre sesiones en lugar de sobrescribir
shopt -s histappend

# Guardar el historial automáticamente después de cada comando
PROMPT_COMMAND="history -a; history -n; $PROMPT_COMMAND"

# --- Configuración segura de Secretos / GitHub (Apta para subir a Git) ---
if [ -f "$HOME/.secrets.env" ]; then
  . "$HOME/.secrets.env"
fi

if [ -z "$GITHUB_PERSONAL_ACCESS_TOKEN" ] && command -v gh >/dev/null 2>&1; then
  _gh_token="$(gh auth token 2>/dev/null)"
  if [ -n "$_gh_token" ]; then
    export GITHUB_PERSONAL_ACCESS_TOKEN="$_gh_token"
  fi
  unset _gh_token
fi

# Added by Antigravity CLI installer
export PATH="$HOME/.local/bin:$PATH"

# Free Claude Code (FCC) Aliases
alias claude-fcc="fcc-claude"
alias agy-fcc="fcc-agy"
