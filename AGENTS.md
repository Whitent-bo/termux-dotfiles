# Reglas del Asistente Antigravity

## Protocolo Obligatorio de Seguridad para GitHub

Antes de realizar cualquier subida o commit hacia GitHub:
1. **Verificación Previa Obligatoria:**
   - Queda estrictamente prohibido subir o commitear archivos o líneas que contengan:
     - Claves de API (OpenAI, Anthropic, Google/Gemini, AWS, Stripe, etc.).
     - Tokens de acceso personal (GitHub PATs `ghp_*`, `github_pat_*`, OAuth tokens).
     - Claves criptográficas privadas (`.pem`, `.key`, `id_rsa`, `id_ed25519`).
     - Archivos de configuración de entorno o credenciales (`.env`, `credentials.json`, `client_secret.json`, `service_account.json`).
     - Información personal sensible (PII como contraseñas en texto claro, teléfonos o correos privados personales).
2. **Uso de la Skill de Protección:**
   - Utiliza y activa la skill `github-push-protection`.
   - Ejecuta el script de auditoría `python3 ~/.agents/skills/github-push-protection/scripts/audit_secrets.py --staged` para revisar los cambios preparados antes de confirmar cualquier subida.
3. **Manejo de Secretos:**
   - Todos los secretos deben gestionarse a través de variables de entorno o archivos ignorados en `.gitignore`.
