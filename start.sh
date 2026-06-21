#!/bin/bash

# Backend Port Ayarı
PORT=8000

# Mac'te yerel ağ IP'sini bul (Genelde Wi-Fi en0 veya en1'dir)
LOCAL_IP=$(ipconfig getifaddr en0 2>/dev/null || ipconfig getifaddr en1 2>/dev/null)
if [ -z "$LOCAL_IP" ]; then
    LOCAL_IP="127.0.0.1"
fi

echo "======================================================="
echo "🌟 SmartData AI Başlatılıyor..."
echo "📱 Mobil cihazınızdan (aynı Wi-Fi ağındayken) şu linke gidin:"
echo "👉 http://$LOCAL_IP:5100"
echo "======================================================="

# Projenin ana dizinine geç
cd "$(dirname "$0")"

# Django için yerel IP'den gelecek isteklere izin ver (CORS, ALLOWED_HOSTS ve CSRF)
export ALLOWED_HOSTS="localhost,127.0.0.1,$LOCAL_IP,*"
export CORS_ALLOW_ALL_ORIGINS="True"
export CSRF_TRUSTED_ORIGINS="http://localhost:5100,http://127.0.0.1:5100,http://$LOCAL_IP:5100"

# Backend'i arkaplanda başlat (0.0.0.0 ile dinleyerek ağa aç)
if [ -d ".venv" ]; then
    source .venv/bin/activate
fi
python manage.py runserver 0.0.0.0:$PORT &
BACKEND_PID=$!

# Frontend .env dosyasını otomatik güncelle
echo "VITE_API_PORT=$PORT" > frontend/.env

# Uygulama kapatıldığında (CTRL+C) backend'i de otomatik öldür
trap "echo -e '\n🛑 Uygulamalar Kapatılıyor...'; kill $BACKEND_PID 2>/dev/null; exit" INT TERM EXIT

# Frontend'i başlat (--host ile yerel ağa açarak)
cd frontend
npm run dev -- --host
