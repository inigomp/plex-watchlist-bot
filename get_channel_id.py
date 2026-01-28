"""
Script alternativo para obtener el Chat ID de un canal público
usando el username del canal
"""

import requests
import sys

def get_channel_info(bot_token, channel_username):
    """Obtiene información de un canal usando su username"""
    # Asegurarse de que el username empieza con @
    if not channel_username.startswith('@'):
        channel_username = '@' + channel_username
    
    url = f"https://api.telegram.org/bot{bot_token}/getChat"
    params = {'chat_id': channel_username}
    
    try:
        response = requests.get(url, params=params)
        data = response.json()
        
        if not data.get('ok'):
            print(f"❌ Error: {data.get('description', 'Unknown error')}")
            print("\n💡 Posibles causas:")
            print("   - El username del canal es incorrecto")
            print("   - El canal es privado y el bot no está añadido")
            print("   - El bot necesita ser añadido al canal primero")
            return None
        
        chat = data.get('result', {})
        chat_id = chat.get('id')
        title = chat.get('title', 'Unknown')
        chat_type = chat.get('type', 'unknown')
        
        print(f"\n✅ Canal encontrado:")
        print(f"   Nombre: {title}")
        print(f"   Tipo: {chat_type}")
        print(f"   Chat ID: {chat_id}")
        print(f"\n💡 Usa este ID como FRIEND_CHAT_ID en tu .env")
        
        return chat_id
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Error de conexión: {e}")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


if __name__ == "__main__":
    print("🔍 Telegram Channel ID Finder\n")
    
    if len(sys.argv) > 2:
        bot_token = sys.argv[1]
        channel_username = sys.argv[2]
    else:
        bot_token = input("Introduce el token de tu bot: ").strip()
        channel_username = input("Introduce el username del canal (ej: @PlexChannel): ").strip()
    
    if not bot_token or not channel_username:
        print("❌ Token o username vacío.")
        sys.exit(1)
    
    get_channel_info(bot_token, channel_username)
