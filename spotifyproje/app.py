from flask import Flask, render_template, request, redirect, session, url_for
import spotipy
from spotipy.oauth2 import SpotifyOAuth
import time

app = Flask(__name__)

# --- AYARLAR ---
app.secret_key = "cok_gizli_rastgele_bir_anahtar"
app.config['SESSION_COOKIE_NAME'] = 'spotify-login-session'

# Kendi bilgilerini tırnak içine yapıştırmayı unutma!
CLIENT_ID = "5821fffadcda4561854f4ce0cb7dfbd9"
CLIENT_SECRET = "e53388413f0e4df1988141aa8806c015"
REDIRECT_URI = "http://127.0.0.1:8888/callback" 

# Spotify Yetkilendirme Yöneticisi
def create_spotify_oauth():
    return SpotifyOAuth(
        client_id=CLIENT_ID,
        client_secret=CLIENT_SECRET,
        redirect_uri=REDIRECT_URI,
        scope="user-top-read"
    )

# 1. ANA SAYFA (Kapı)
@app.route('/')
def index():
    sp_oauth = create_spotify_oauth()
    
    # Cebimizde giriş bileti (token) var mı bakalım
    token_info = sp_oauth.get_cached_token()
    
    if not token_info:
        # Bilet yoksa Spotify giriş sayfasına git
        auth_url = sp_oauth.get_authorize_url()
        return redirect(auth_url)

    # --- GİRİŞ YAPILMIŞ, VERİLERİ ÇEK ---
    try:
        sp = spotipy.Spotify(auth=token_info['access_token'])
        
        # En çok dinlenenleri çek
        sonuclar = sp.current_user_top_tracks(limit=10, time_range='medium_term')
        
        sarki_listesi = []
        for item in sonuclar['items']:
            sarki_bilgisi = {
                'isim': item['name'],
                'sanatci': item['artists'][0]['name'],
                'resim': item['album']['images'][0]['url'] # Albüm kapağını da ekleyelim
            }
            sarki_listesi.append(sarki_bilgisi)

        return render_template('index.html', sarkilar=sarki_listesi)
    
    except Exception as e:
        # Token süresi dolmuşsa veya hata varsa tekrar giriş yaptır
        return "Bir hata oluştu veya oturum süresi doldu. <a href='/callback'>Tekrar Giriş Yap</a>"

# 2. ARKA KAPI (Spotify'ın döndüğü yer)
@app.route('/callback')
def callback():
    sp_oauth = create_spotify_oauth()
    
    # Spotify'ın gönderdiği kodu alıyoruz
    code = request.args.get('code')
    if code:
        # Kodu verip bileti alıyoruz
        sp_oauth.get_access_token(code)
        # Ana sayfaya geri dönüyoruz
        return redirect(url_for('index'))
    
    return "Giriş yapılamadı."

if __name__ == '__main__':
    app.run(port=8888, debug=True)