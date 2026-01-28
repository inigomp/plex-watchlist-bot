"""
Script para obtener Chat IDs de Telegram
Ejecuta este script después de:
1. Crear tu bot con @BotFather y obtener el token
2. Enviar un mensaje a tu bot
3. Hacer que alguien publique en el canal
"""

import requests
import sys

def get_updates(bot_token):
    """Obtiene actualizaciones del bot"""
    url = f"https://api.telegram.org/bot{bot_token}/getUpdates"
    
    try:
        response = requests.get(url)
        data = response.json()
        
        if not data.get('ok'):
            print(f"❌ Error: {data.get('description', 'Unknown error')}")
            return
        
        updates = data.get('result', [])
        
        if not updates:
            print("⚠️  No hay mensajes nuevos.")
            print("   Envía un mensaje a tu bot o espera un mensaje en el canal.")
            return
        
        print(f"\n✅ Encontrados {len(updates)} mensajes:\n")
        
        seen_chats = set()
        
        for update in updates:
            # Mensaje regular
            if 'message' in update:
                msg = update['message']
                chat = msg['chat']
                chat_id = chat['id']
                chat_type = chat['type']
                chat_title = chat.get('title', chat.get('first_name', 'Unknown'))
                
                if chat_id not in seen_chats:
                    seen_chats.add(chat_id)
                    print(f"📱 Chat: {chat_title}")
                    print(f"   Tipo: {chat_type}")
                    print(f"   Chat ID: {chat_id}")
                    print()
            
            # Mensaje de canal
            elif 'channel_post' in update:
                post = update['channel_post']
                chat = post['chat']
                chat_id = chat['id']
                chat_title = chat.get('title', 'Unknown Channel')
                
                if chat_id not in seen_chats:
                    seen_chats.add(chat_id)
                    print(f"📢 Canal: {chat_title}")
                    print(f"   Chat ID: {chat_id}")
                    print()
        
        print("\n💡 Copia estos IDs a tu archivo .env:")
        print("   TELEGRAM_CHAT_ID = tu chat personal")
        print("   FRIEND_CHAT_ID = el canal de Plex")
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Error de conexión: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    print("🤖 Telegram Chat ID Finder\n")
    
    if len(sys.argv) > 1:
        bot_token = sys.argv[1]
    else:
        bot_token = input("Introduce el token de tu bot (de @BotFather): ").strip()
    
    if not bot_token:
        print("❌ Token vacío. Sal del script.")
        sys.exit(1)
    
    print(f"\n🔍 Buscando mensajes...\n")
    get_updates(bot_token)
