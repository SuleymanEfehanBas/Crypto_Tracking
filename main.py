import requests
from flask import Flask, render_template_string, request, redirect, url_for, flash
import time

# Coin listesini önbelleğe al (rate limit için)
COIN_LIST_CACHE = None
COIN_LIST_CACHE_TIME = 0
COIN_LIST_CACHE_TTL = 60 * 60  # 1 saat

def get_coin_list():
    global COIN_LIST_CACHE, COIN_LIST_CACHE_TIME
    now = time.time()
    if COIN_LIST_CACHE and (now - COIN_LIST_CACHE_TIME < COIN_LIST_CACHE_TTL):
        return COIN_LIST_CACHE
    url = "https://api.coingecko.com/api/v3/coins/list"
    response = requests.get(url)
    if response.status_code == 200:
        COIN_LIST_CACHE = response.json()
        COIN_LIST_CACHE_TIME = now
        return COIN_LIST_CACHE
    else:
        print("Coin listesi alınamadı.")
        return []

def find_coin_id_by_name(name):
    coins = get_coin_list()
    name = name.lower()
    for coin in coins:
        if coin['id'].lower() == name or coin['symbol'].lower() == name or coin['name'].lower() == name:
            return coin['id']
    # Kısmi eşleşme önerisi
    for coin in coins:
        if name in coin['name'].lower() or name in coin['symbol'].lower():
            return coin['id']
    return None

def get_top_10_coins():
    url = "https://api.coingecko.com/api/v3/coins/markets"
    params = {
        'vs_currency': 'usd',
        'order': 'market_cap_desc',
        'per_page': 10,
        'page': 1,
        'sparkline': 'false'
    }
    response = requests.get(url, params=params)
    if response.status_code == 200:
        return response.json()
    else:
        print("API'den veri alınamadı.")
        return []

def search_coin_price(coin_name):
    coin_id = find_coin_id_by_name(coin_name)
    if not coin_id:
        print(f"'{coin_name}' adlı coin bulunamadı.")
        return
    url = f"https://api.coingecko.com/api/v3/coins/markets"
    params = {
        'vs_currency': 'usd',
        'ids': coin_id,
        'order': 'market_cap_desc',
        'per_page': 1,
        'page': 1,
        'sparkline': 'false'
    }
    response = requests.get(url, params=params)
    if response.status_code == 200 and response.json():
        coin = response.json()[0]
        print(f"{coin['name']} ({coin['symbol'].upper()}): ${coin['current_price']}")
    else:
        print(f"'{coin_name}' adlı coin bulunamadı veya API'den veri alınamadı.")

def main_menu():
    while True:
        print("\n--- Kripto Takip Uygulaması ---")
        print("1. İlk 10 Coini Listele")
        print("2. Coin Ara")
        print("3. Çıkış")
        choice = input("Seçiminiz (1/2/3): ")
        if choice == '1':
            coins = get_top_10_coins()
            print("\n--- İlk 10 Coin ---")
            for coin in coins:
                print(f"{coin['market_cap_rank']}. {coin['name']} ({coin['symbol'].upper()}): ${coin['current_price']}")
        elif choice == '2':
            coin_name = input("Coin adını girin: ")
            search_coin_price(coin_name)
        elif choice == '3':
            print("Çıkılıyor...")
            break
        else:
            print("Geçersiz seçim. Lütfen tekrar deneyin.")

# Flask Web Arayüzü
app = Flask(__name__)
app.secret_key = 'kripto-takip-secret'

HTML = '''
<!doctype html>
<html lang="tr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Kripto Takip Uygulaması</title>
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
  <style>
    body { background: #f8f9fa; }
    .container { max-width: 600px; margin-top: 40px; }
    .coin-list li { font-size: 1.1rem; margin-bottom: 8px; }
  </style>
</head>
<body>
<div class="container shadow rounded bg-white p-4">
  <h1 class="mb-4 text-center">Kripto Takip Uygulaması</h1>
  <form method="post" action="/search" class="input-group mb-3">
    <input name="coin_name" class="form-control" placeholder="Coin adı" required>
    <button type="submit" class="btn btn-primary">Ara</button>
  </form>
  <div class="mb-3 text-center">
    <a href="/" class="btn btn-outline-secondary btn-sm">Ana Sayfa</a>
    <a href="/top10" class="btn btn-outline-success btn-sm">İlk 10 Coin</a>
  </div>
  <hr>
  {% with messages = get_flashed_messages() %}
    {% if messages %}
      <div class="alert alert-warning">
      {% for message in messages %}
        <div>{{ message }}</div>
      {% endfor %}
      </div>
    {% endif %}
  {% endwith %}
  {% block content %}{% endblock %}
</div>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML)

@app.route('/top10')
def top10():
    coins = get_top_10_coins()
    content = '<h2 class="mt-4">İlk 10 Coin</h2><ul class="coin-list list-group mb-4">'
    for coin in coins:
        content += f"<li class='list-group-item d-flex justify-content-between align-items-center'>{coin['market_cap_rank']}. <b>{coin['name']}</b> <span class='badge bg-success'>{coin['symbol'].upper()}</span> <span class='fw-bold'>${coin['current_price']}</span></li>"
    content += '</ul>'
    return render_template_string(HTML + content)

@app.route('/search', methods=['POST'])
def search():
    coin_name = request.form['coin_name']
    coin_id = find_coin_id_by_name(coin_name)
    if not coin_id:
        flash(f"'{coin_name}' adlı coin bulunamadı.")
        return redirect(url_for('index'))
    url = f"https://api.coingecko.com/api/v3/coins/markets"
    params = {
        'vs_currency': 'usd',
        'ids': coin_id,
        'order': 'market_cap_desc',
        'per_page': 1,
        'page': 1,
        'sparkline': 'false'
    }
    response = requests.get(url, params=params)
    if response.status_code == 200 and response.json():
        coin = response.json()[0]
        content = f"""
        <div class='card mt-4'>
          <div class='card-body'>
            <h2 class='card-title'>{coin['name']} <span class='badge bg-secondary'>{coin['symbol'].upper()}</span></h2>
            <p class='card-text'>Fiyat: <span class='fw-bold'>${coin['current_price']}</span></p>
          </div>
        </div>
        """
        return render_template_string(HTML + content)
    else:
        flash(f"'{coin_name}' adlı coin bulunamadı veya API'den veri alınamadı.")
        return redirect(url_for('index'))

if __name__ == "__main__":
    # main_menu()  # Konsol için
    app.run(debug=True)
