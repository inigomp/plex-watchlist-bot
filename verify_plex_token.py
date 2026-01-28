"""
Script para verificar si el token de Plex es válido
"""

import requests
import sys

def verify_plex_token(token):
    """Verifica si un token de Plex es válido"""
    url = "https://plex.tv/api/v2/user"
    headers = {
        'X-Plex-Token': token,
        'Accept': 'application/json'
    }
    
    try:
        response = requests.get(url, headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n✅ Token válido!")
            print(f"   Usuario: {data.get('username', 'Unknown')}")
            print(f"   Email: {data.get('email', 'Unknown')}")
            print(f"   ID: {data.get('id', 'Unknown')}")
            return True
        elif response.status_code == 401:
            print(f"\n❌ Token inválido o expirado")
            print(f"   Error: {response.text}")
            return False
        else:
            print(f"\n⚠️  Error inesperado: {response.status_code}")
            print(f"   Respuesta: {response.text}")
            return False
            
    except Exception as e:
        print(f"\n❌ Error de conexión: {e}")
        return False


if __name__ == "__main__":
    print("🔍 Verificador de Token de Plex\n")
    
    if len(sys.argv) > 1:
        token = sys.argv[1]
    else:
        token = input("Introduce tu token de Plex: ").strip()
    
    if not token:
        print("❌ Token vacío")
        sys.exit(1)
    
    verify_plex_token(token)
    
    print("\n💡 Para obtener un token válido:")
    print("   1. Ve a https://app.plex.tv")
    print("   2. Abre DevTools (F12)")
    print("   3. Ve a Network > busca 'plex.tv'")
    print("   4. Busca 'X-Plex-Token' en los headers")
