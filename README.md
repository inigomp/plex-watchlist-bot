# Plex Watchlist Telegram Bot

Bot de Telegram que monitorea tu watchlist de Plex y te notifica cuando tu amigo añade películas o series que tienes en tu lista.

## 🚀 Características

- ✅ Monitoreo automático de mensajes de Telegram
- ✅ Extracción inteligente de títulos de películas/series
- ✅ Comparación con tu watchlist de Plex (fuzzy matching)
- ✅ Notificaciones instantáneas de coincidencias
- ✅ Comandos útiles para gestionar tu watchlist
- ✅ Evita notificaciones duplicadas

## 📋 Requisitos

- Cuenta de Plex con watchlist
- Bot de Telegram (crear con @BotFather)
- Python 3.11+ (para ejecución local)
- Cuenta en Railway o Render (para deployment en la nube)

## 🛠️ Configuración

### Paso 1: Crear Bot de Telegram

1. Abre Telegram en tu móvil
2. Busca **@BotFather**
3. Envía `/newbot`
4. Sigue las instrucciones:
   - Nombre del bot: `Plex Watchlist Bot` (o el que prefieras)
   - Username: `tu_nombre_plex_bot` (debe terminar en `bot`)
5. **Guarda el token** que te da (algo como `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

### Paso 2: Obtener tu Chat ID

1. Inicia una conversación con tu bot (búscalo por el username)
2. Envía cualquier mensaje (ej: "Hola")
3. Abre en tu navegador: `https://api.telegram.org/bot<TU_TOKEN>/getUpdates`
   - Reemplaza `<TU_TOKEN>` con el token del paso 1
4. Busca `"chat":{"id":123456789` y **guarda ese número**

### Paso 3: Crear Canal para Mensajes del Amigo

**Opción A: Canal de Telegram (Recomendado si no puedes escribir en el grupo)**

1. **Crear un canal:**
   - Abre Telegram
   - Menú → "Nuevo Canal"
   - Nombre: "Plex Updates" (o el que prefieras)
   - Tipo: **Privado**
   - Añade a tu amigo como administrador

2. **Añadir el bot al canal:**
   - En el canal, click en el nombre
   - "Administradores" → "Añadir administrador"
   - Busca tu bot y añádelo

3. **Obtener el Chat ID del canal:**
   - Tu amigo publica un mensaje en el canal
   - Visita: `https://api.telegram.org/bot<TU_TOKEN>/getUpdates`
   - Busca `"chat":{"id":-100123456789` (número negativo largo)
   - **Guarda ese número** como `FRIEND_CHAT_ID`

**Opción B: Chat Privado con el Amigo**

Si tu amigo puede enviarte mensajes directamente:
1. Tu amigo inicia chat con el bot
2. Envía un mensaje
3. Busca su `chat.id` en `/getUpdates`
4. Úsalo como `FRIEND_CHAT_ID`

> **Nota:** El bot necesita que tu amigo publique en un lugar donde el bot pueda leer. Si es un grupo donde no puedes añadir el bot, usa un canal privado compartido.


### Paso 4: Obtener Token de Plex

**Opción A: Método rápido (desde móvil)**
1. Ve a https://www.plex.tv/claim/
2. Copia el código (válido 4 minutos)
3. Úsalo como `PLEX_TOKEN`

**Opción B: Método permanente**
1. Abre Plex Web (https://app.plex.tv)
2. Reproduce cualquier contenido
3. Abre las herramientas de desarrollador del navegador (F12)
4. Ve a la pestaña "Network"
5. Busca una petición que contenga `X-Plex-Token` en los headers
6. Copia ese token

### Paso 5: Configurar Variables de Entorno

Crea un archivo `.env` (copia de `.env.example`):

```bash
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz
TELEGRAM_CHAT_ID=987654321
FRIEND_CHAT_ID=-1001234567890
PLEX_TOKEN=tu_token_de_plex_aqui
PLEX_SERVER_URL=https://tu-servidor.plex.direct:32400
```

> **Nota:** `PLEX_SERVER_URL` es opcional. Si no lo pones, el bot usará tu cuenta de Plex.

## 🚀 Deployment en Railway (Recomendado)

### Desde tu Móvil

1. **Sube el código a GitHub:**
   - Instala GitHub app en tu móvil
   - Crea un nuevo repositorio
   - Sube todos los archivos del bot

2. **Deploy en Railway:**
   - Ve a https://railway.app en tu navegador móvil
   - Click en "Start a New Project"
   - Selecciona "Deploy from GitHub repo"
   - Autoriza Railway a acceder a GitHub
   - Selecciona tu repositorio
   - Railway detectará automáticamente que es Python

3. **Configurar Variables:**
   - En Railway, ve a tu proyecto
   - Click en "Variables"
   - Añade todas las variables del `.env`:
     - `TELEGRAM_BOT_TOKEN`
     - `TELEGRAM_CHAT_ID`
     - `FRIEND_CHAT_ID`
     - `PLEX_TOKEN`
     - `PLEX_SERVER_URL` (opcional)

4. **Deploy:**
   - Railway hará deploy automáticamente
   - Espera 2-3 minutos
   - ¡Listo! El bot estará funcionando 24/7

## 💻 Ejecución Local (Opcional)

```bash
# Instalar dependencias
pip install -r requirements.txt

# Configurar .env
cp .env.example .env
# Editar .env con tus tokens

# Ejecutar bot
python bot.py
```

## 📱 Comandos del Bot

Una vez configurado, puedes usar estos comandos en Telegram:

- `/start` - Iniciar el bot y ver ayuda
- `/watchlist` - Ver tu watchlist actual de Plex
- `/check <título>` - Buscar un título en tu watchlist
- `/stats` - Ver estadísticas de coincidencias
- `/refresh` - Actualizar watchlist manualmente

## 🔧 Cómo Funciona

1. **Tu amigo envía un mensaje** en Telegram mencionando películas/series
2. **El bot extrae los títulos** del mensaje usando regex y patrones
3. **Compara con tu watchlist** usando fuzzy matching (85% similitud)
4. **Si hay coincidencia**, te envía una notificación privada
5. **Guarda el título** para no notificarte dos veces

## 📝 Formato de Mensajes del Amigo

El bot detecta títulos en varios formatos:

```
✅ "Añadí 'The Matrix' a Plex"
✅ Nueva película: Inception
✅ - The Shawshank Redemption
✅ 1. Breaking Bad
✅ Subí "Stranger Things"
```

## 🐛 Troubleshooting

### El bot no responde
- Verifica que el `TELEGRAM_BOT_TOKEN` sea correcto
- Asegúrate de haber enviado `/start` al bot

### No recibo notificaciones
- Verifica que `FRIEND_CHAT_ID` sea el correcto
- Comprueba que el título esté en tu watchlist de Plex
- Revisa los logs en Railway/Render

### Error de conexión con Plex
- Verifica que `PLEX_TOKEN` sea válido
- Si usas `PLEX_SERVER_URL`, asegúrate de que sea accesible

## 📊 Logs

Para ver los logs en Railway:
1. Ve a tu proyecto
2. Click en "Deployments"
3. Click en el deployment activo
4. Verás los logs en tiempo real

## 🔒 Seguridad

- ⚠️ **Nunca compartas tu `.env`** o tokens públicamente
- ⚠️ El bot solo procesa mensajes del chat configurado
- ⚠️ Los tokens de Plex tienen acceso completo a tu cuenta

## 📄 Licencia

MIT License - Usa y modifica libremente

## 🤝 Contribuciones

¡Pull requests son bienvenidos!

## 📞 Soporte

Si tienes problemas, abre un issue en GitHub.
