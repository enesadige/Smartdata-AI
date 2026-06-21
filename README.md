# SmartData AI

SmartData AI, CSV/Excel dosyalarini yukleyip adim adim analiz etmeye yarayan AI destekli bir veri analiz uygulamasidir. Proje, teknik olmayan kullanicilarin veri setlerini tanimasini, temizlemesini, donusturmesini, grafiklerle incelemesini ve final raporu almasini hedefler.

Bu README, projeyi devralan gelistirici icin 9 Mayis 2026 tarihinde mevcut kod yapisi incelenerek hazirlanmistir.

## Genel Fikir

Uygulamanin ana fikri su akistir:

1. Kullanici sisteme kayit olur veya giris yapar.
2. CSV, XLSX veya XLS dosyasi yukler.
3. Sistem bir `Dataset` ve buna bagli bir `AnalysisSession` olusturur.
4. Kolonlar profillenir ve sistem her kolon icin tip tahmini yapar.
5. Kullanici kolon tiplerini onaylar, onemli kolonlari korumaya alabilir veya bazi kolonlari analiz disi birakabilir.
6. Temizlik onerileri uretilir; kullanici otomatik veya manuel temizlik yapabilir.
7. Tarih, para ve metin formatlari donusturulebilir.
8. Sistem veri kategorisine gore grafik onerileri uretir.
9. Olusturulan grafiklere AI yorumu alinabilir.
10. Final raporu uretilir ve temizlenmis veri indirilebilir.

Projenin backend tarafi Django REST Framework ile API saglar. Ana kullanici deneyimi React + Vite frontend uygulamasi uzerinden ilerler. Temiz kaynak paketinde `templates/` ve `static/` yalnizca bos placeholder olarak tutulur; guncel arayuz kodlari `frontend/` altindadir.

## Teknoloji Yigini

- Python
- Django 5
- Django REST Framework
- Simple JWT
- django-cors-headers
- pandas
- numpy
- openpyxl
- google-genai
- groq
- SQLite
- React
- Vite
- Axios
- Chart.js
- react-chartjs-2
- Lucide React
- marked.js

Not: AI provider dosyalari HTTP istekleri icin `requests` kullanir. Final rapor tarafinda `DataFrame.to_markdown()` kullanildigi icin `tabulate` da bagimliliklara eklenmistir.

## Kurulum ve Calistirma

Backend ve frontend ayri terminallerde calistirilir. Frontend, Vite proxy uzerinden backend portuna baglanir. Bu nedenle backend hangi portta calisiyorsa, ayni port `frontend/.env` icindeki `VITE_API_PORT` degerine yazilmalidir.

Python tarafinda Django 5 kullanildigi icin Python 3.10 veya uzeri gerekir. macOS'ta varsayilan `python3` eski bir surum olabilir; bu durumda `python3.12` kullanilmasi onerilir.

### 1. Backend ortam dosyasini hazirla

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env
```

Gercek AI yorumlari kullanilacaksa `.env` dosyasinda en az bir LLM API anahtari doldurulmalidir. Ornek:

```text
AI_PROVIDER=auto
GROQ_API_KEY=buraya_groq_api_key
OPENROUTER_API_KEY=buraya_openrouter_api_key
GEMINI_API_KEY=buraya_gemini_api_key
```

AI anahtari olmadan da uygulama acilir; bu durumda `AI_PROVIDER=fallback` ile yerel yedek yorumlar kullanilir.

### 2. Backend'i baslat

Ornek olarak backend `8000` portunda baslatilabilir:

```bash
.venv/bin/python manage.py migrate
.venv/bin/python manage.py runserver 8000
```

`db.sqlite3` dosyasi kaynak paketine bilerek eklenmez. Bu dosya lokal veritabani dosyasidir; kullanici kayitlari, yuklenen dosyalarin kayitlari ve analiz gecmisi gibi yerel calisma verilerini tutar. Yeni kurulumda proje icindeki migration dosyalari kullanilarak `migrate` komutu ile otomatik olusur.

Normal kurulumda `makemigrations` calistirmaya gerek yoktur, cunku gerekli migration dosyalari projede hazir gelir. Sadece model dosyalarinda yeni bir alan/tablo degisikligi yaparsaniz once:

```bash
.venv/bin/python manage.py makemigrations
.venv/bin/python manage.py migrate
```

komutlari calistirilir. Sadece projeyi calistiracak kisi icin `migrate` yeterlidir.

Farkli bir port secilirse, frontend `.env` dosyasindaki `VITE_API_PORT` degeri de ayni port olmalidir.

### 3. Frontend ortam dosyasini hazirla

Yeni bir terminal acip frontend klasorune girin:

```bash
cd frontend
cp .env.example .env
```

Backend `8000` portunda calisiyorsa `frontend/.env` dosyasi soyle olmalidir:

```text
VITE_API_PORT=8000
```

### 4. Frontend'i baslat

Ilk kurulumda frontend bagimliliklarini yukleyin:

```bash
npm install
```

Sonra frontend'i calistirin:

```bash
npm run dev
```

Tarayicida acilacak adres:

```text
http://127.0.0.1:5100/
```

Vite `5100` portunda calisir. `/api` ve `/media` istekleri `VITE_API_PORT` ile belirtilen Django backend portuna yonlendirilir.

### Ilk kurulum kontrol listesi

Kaynak kod paketinde `db.sqlite3`, `.env`, `frontend/.env`, `.venv`, `frontend/node_modules` ve kullanici tarafindan yuklenen `media` dosyalari bilerek bulunmaz. Bunlar kurulum sirasinda yerelde olusur.

Kayıt ve giriş işlemleri için özellikle şu üç adım tamamlanmış olmalıdır:

1. Backend tarafında `.env` dosyası `.env.example` üzerinden oluşturulmalı.
2. `.venv/bin/python manage.py migrate` çalıştırılmalı; bu komut `db.sqlite3` dosyasını ve kullanıcı tablolarını oluşturur.
3. Frontend tarafında `frontend/.env` dosyasında `VITE_API_PORT`, backend'in çalıştığı portla aynı olmalı.

Tarayıcıda daha önce kalmış eski bir JWT varsa `"Verilen token hiçbir token tipi için geçerli değil"` uyarısı görülebilir. Bu durumda tarayıcı localStorage temizlenebilir veya gizli pencere kullanılabilir. Güncel frontend kodu login ve register isteklerinde eski token göndermeyecek şekilde düzenlenmiştir.

### Tek komutla yerel calistirma

Mac ortaminda `start.sh` scripti backend'i `8000` portunda, frontend'i de `5100` portunda baslatir ve `frontend/.env` dosyasina `VITE_API_PORT=8000` yazar:

```bash
./start.sh
```

## Ortam Degiskenleri

`.env.example` dosyasinda temel ayarlar bulunur:

```text
DEBUG=True
SECRET_KEY=change-me
ALLOWED_HOSTS=localhost,127.0.0.1
CORS_ALLOW_ALL_ORIGINS=True
AI_PROVIDER=fallback
GEMINI_API_KEY=
GEMINI_MODEL=gemini-2.5-flash
GEMINI_FALLBACK_MODEL=gemini-2.0-flash
GROQ_API_KEY=
GROQ_MODEL=llama-3.3-70b-versatile
OPENROUTER_API_KEY=
OPENROUTER_MODEL=openrouter/free
OPENROUTER_SITE_URL=http://localhost:8000
OPENROUTER_APP_NAME=SmartData AI
```

`AI_PROVIDER` su degerleri destekler:

- `fallback`: Gercek model kullanmadan yerel yedek mesaj dondurur.
- `gemini`: Gemini provider kullanir.
- `groq`: Groq provider kullanir.
- `openrouter`: OpenRouter provider kullanir.
- `auto`: Groq, OpenRouter, Gemini, fallback sirasiyla dener.

Frontend icin `frontend/.env.example` dosyasi `frontend/.env` olarak kopyalanir:

```text
VITE_API_PORT=8000
```

Bu deger Django backend'in calistigi porttur. Ornegin backend `9000` portunda calistirilirsa `VITE_API_PORT=9000` yazilmalidir.

## Ana Veri Modelleri

### Dataset

`apps/datasets/models.py` icinde tanimlidir. Yuklenen dosyanin sahibini, orijinal dosyasini, temizlenmis dosyasini, dosya tipini, satir/kolon sayisini, veri kategorisini ve saklama tercihini tutar.

### AnalysisSession

Bir veri seti icin baslatilan analiz oturumudur. Oturumun modu, durumu, mevcut adimi, hata mesaji ve tamamlanma zamani burada saklanir.

### ColumnProfile

Her kolonun tahmini tipini, kullanici onayli tipini, eksik deger oranini, benzersiz deger sayisini, ornek degerlerini ve analiz disi/onenmli kolon bayraklarini tutar.

### CleaningOperation

Uygulanan temizlik islemlerini, hedef kolonu, parametreleri, once/sonra ozetlerini ve islemi kimin uyguladigini kaydeder.

### TransformationOperation

Tarih ayiklama, para formati duzeltme, metin temizleme gibi donusum islemlerini kaydeder.

### ChartResult

Olusturulan grafiklerin tipini, basligini, kolonlarini, aggregation bilgisini, grafik verisini ve AI yorumunu tutar.

### AISuggestion

Profil, temizlik, grafik ve rapor gibi adimlarda uretilen AI yorumlarini ve onerileri saklar.

### FinalReport

Analiz oturumunun final rapor metnini, toplam islem sayisini, kalite skorunu ve rapor dosyasini tutar.

## Ana URL Haritasi

### Sayfalar

| URL | Aciklama |
| --- | --- |
| `/` | Dashboard |
| `/login/` | Giris sayfasi |
| `/register/` | Kayit sayfasi |
| `/logout/` | Cikis |
| `/upload/` | Dosya yukleme sayfasi |
| `/wizard/<session_id>/` | 5 adimli analiz sihirbazi |
| `/datasets/` | Kullanici veri setleri |
| `/reports/` | Tamamlanan analiz raporlari |

### API

| URL | Aciklama |
| --- | --- |
| `/api/auth/register/` | API kullanici kaydi |
| `/api/auth/login/` | JWT token alma |
| `/api/auth/refresh/` | JWT refresh |
| `/api/auth/me/` | Aktif kullanici bilgisi |
| `/api/datasets/` | Veri seti listeleme/yukleme |
| `/api/datasets/<id>/start-analysis/` | Var olan veri seti icin analiz baslatma |
| `/api/analysis/<session_id>/status/` | Oturum durumu |
| `/api/analysis/<session_id>/profile/` | Kolon profili |
| `/api/analysis/<session_id>/preview/` | Veri onizleme |
| `/api/analysis/<session_id>/confirm-columns/` | Kolon onaylama |
| `/api/analysis/<session_id>/cleaning-suggestions/` | Temizlik onerileri |
| `/api/analysis/<session_id>/cleaning-comment/` | Temizlik AI yorumu |
| `/api/analysis/<session_id>/auto-clean/` | Guvenli otomatik temizlik |
| `/api/analysis/<session_id>/manual-clean/` | Manuel temizlik |
| `/api/analysis/<session_id>/apply-cleaning-operation/` | Tek temizlik islemi |
| `/api/analysis/<session_id>/operations/` | Temizlik islem gecmisi |
| `/api/analysis/<session_id>/transformation-suggestions/` | Donusum onerileri |
| `/api/analysis/<session_id>/apply-transformation/` | Donusum uygulama |
| `/api/analysis/<session_id>/transformations/` | Donusum gecmisi |
| `/api/analysis/<session_id>/chart-suggestions/` | Grafik onerileri |
| `/api/analysis/<session_id>/generate-chart/` | Grafik verisi olusturma |
| `/api/analysis/<session_id>/single-chart-comment/` | Tek grafik AI yorumu |
| `/api/analysis/<session_id>/charts/` | Olusturulan grafikler |
| `/api/analysis/<session_id>/profile-comment/` | Profil AI yorumu |
| `/api/analysis/<session_id>/chart-comment/` | Genel grafik AI yorumu |
| `/api/analysis/<session_id>/generate-report/` | Final rapor olusturma |
| `/api/analysis/<session_id>/report/` | Rapor bilgisi |
| `/api/analysis/<session_id>/download-cleaned-file/` | Temizlenmis dosya indirme |

Not: `apps/profiling/urls.py`, `apps/cleaning/urls.py`, `apps/transformations/urls.py`, `apps/charts/urls.py`, `apps/ai_assistant/urls.py` ve `apps/reports/urls.py` app bazli ViewSet router tanimlari icerir. Mevcut ana route yapisinda asil analiz API'si `apps/core/analysis_urls.py` uzerinden konsolide edilmistir.

## Dosya ve Klasor Aciklamalari

### Kok Dizin

| Dosya/Klasor | Aciklama |
| --- | --- |
| `.env.example` | Backend icin ornek ortam degiskenleri. Gercek key degerleri `.env` icinde tutulmali ve Git'e eklenmemeli. |
| `.gitignore` | `.env`, virtualenv, SQLite veritabani, frontend build ciktisi ve media dosyalarini Git disinda tutar. |
| `manage.py` | Django komut giris noktasi. Migration, test ve runserver buradan calisir. |
| `requirements.txt` | Python bagimliliklari. |
| `task.md` | Projenin ilk gelistirme asamalarini ve tamamlanan gorevleri listeler. |
| `db.sqlite3` | Lokal SQLite veritabani. Git'e eklenmez; `migrate` komutu ile yerelde olusur. |
| `test_groq.py` | Groq API icin terminalden calistirilan smoke test scripti. |
| `test_error.py` | Hata davranisini elle denemek icin yazilmis kok seviye test/scratch scripti. |
| `test_report.py` | Rapor uretimini elle denemek icin yazilmis kok seviye test/scratch scripti. |
| `apps/` | Tum Django app'leri burada bulunur. |
| `config/` | Django proje ayarlari ve kok URL dosyalari. |
| `frontend/` | React + Vite arayuz uygulamasi. Backend portunu `frontend/.env` icindeki `VITE_API_PORT` ile okur. |
| `templates/` | Temiz pakette sadece placeholder olarak tutulur. Guncel UI React tarafindadir. |
| `static/` | Temiz pakette sadece placeholder olarak tutulur. Guncel statik assetler `frontend/public/` altindadir. |
| `media/` | Calisma zamaninda yuklenen/uretilen dosyalar burada tutulur. Klasor yapisi Git'te kalir, icindeki gercek dosyalar Git'e eklenmez. |
| `scratch/` | Gelistirme sirasinda kullanilmis deney/manuel kontrol scriptleri. |

### config

| Dosya | Aciklama |
| --- | --- |
| `config/__init__.py` | Django proje paketini Python paketi yapar. |
| `config/settings.py` | Django, DRF, JWT, CORS, static/media, SQLite ve AI provider ayarlari. `.env` dosyasini yukler. |
| `config/urls.py` | Admin, auth API, dataset API, analiz API, dashboard/report API ve dokumantasyon route'larini baglar. Backend kok adresi React arayuze yonlendiren bilgi JSON'u dondurur. |
| `config/asgi.py` | ASGI deployment giris noktasi. |
| `config/wsgi.py` | WSGI deployment giris noktasi. |

### apps/accounts

| Dosya | Aciklama |
| --- | --- |
| `apps/accounts/__init__.py` | Accounts app paket dosyasi. |
| `apps/accounts/apps.py` | Django app config. |
| `apps/accounts/models.py` | Su an ek model yok; Django'nun varsayilan `User` modeli kullaniliyor. |
| `apps/accounts/admin.py` | Admin kayitlari icin ayrilmis dosya; su an ozel kayit yok. |
| `apps/accounts/serializers.py` | `UserSerializer` ve `RegisterSerializer` tanimlari. Kullanici kaydinda `create_user` kullanir. |
| `apps/accounts/views.py` | API kayit endpointi ve aktif kullanici detay endpointi. |
| `apps/accounts/urls.py` | Register, JWT login, JWT refresh ve `me` endpointleri. |
| `apps/accounts/tests.py` | Accounts app icin test dosyasi; su an anlamli test yok. |
| `apps/accounts/migrations/__init__.py` | Migration paket dosyasi. |

### apps/datasets

| Dosya | Aciklama |
| --- | --- |
| `apps/datasets/__init__.py` | Datasets app paket dosyasi. |
| `apps/datasets/apps.py` | Django app config. |
| `apps/datasets/models.py` | `Dataset` ve `AnalysisSession` modelleri. |
| `apps/datasets/admin.py` | Dataset ve AnalysisSession admin listeleri. |
| `apps/datasets/serializers.py` | Dataset ve analiz oturumu serializerlari. |
| `apps/datasets/views.py` | Dosya yukleme, validasyon, veri okuma ve analiz oturumu baslatma API'si. |
| `apps/datasets/urls.py` | Dataset ViewSet router'i. |
| `apps/datasets/tests.py` | Datasets app icin test dosyasi; su an anlamli test yok. |
| `apps/datasets/migrations/0001_initial.py` | Dataset ve AnalysisSession tablolarini olusturan ilk migration. |
| `apps/datasets/migrations/__init__.py` | Migration paket dosyasi. |

### apps/profiling

| Dosya | Aciklama |
| --- | --- |
| `apps/profiling/__init__.py` | Profiling app paket dosyasi. |
| `apps/profiling/apps.py` | Django app config. |
| `apps/profiling/models.py` | `ColumnProfile` modeli. |
| `apps/profiling/admin.py` | ColumnProfile admin listesi. |
| `apps/profiling/serializers.py` | Kolon profili ve kolon onaylama serializerlari. |
| `apps/profiling/views.py` | Profil olusturma, onizleme ve kolon onaylama ViewSet'i. |
| `apps/profiling/urls.py` | Profiling ViewSet router'i. |
| `apps/profiling/tests.py` | Kolon tipi tespitinde ID kolonlarini dogrulayan test. |
| `apps/profiling/services/file_reader.py` | CSV/Excel okuma yardimcilari. Turkce CSV encodingleri dener. |
| `apps/profiling/services/column_detector.py` | Kolon adina ve veriye gore `numeric`, `money`, `datetime`, `id`, `text`, `categorical` gibi tip tahmini yapar. |
| `apps/profiling/services/data_profiler.py` | Dataset'i okuyup her kolon icin `ColumnProfile` kayitlarini uretir. |
| `apps/profiling/services/advanced_profiler.py` | Dusuk varyans, aykiri deger ve korelasyon uyarilari uretir. |
| `apps/profiling/services/__init__.py` | Services paket dosyasi. |
| `apps/profiling/migrations/0001_initial.py` | ColumnProfile tablosunu olusturan migration. |
| `apps/profiling/migrations/__init__.py` | Migration paket dosyasi. |

### apps/cleaning

| Dosya | Aciklama |
| --- | --- |
| `apps/cleaning/__init__.py` | Cleaning app paket dosyasi. |
| `apps/cleaning/apps.py` | Django app config. |
| `apps/cleaning/models.py` | `CleaningOperation` modeli. |
| `apps/cleaning/admin.py` | CleaningOperation admin listesi. |
| `apps/cleaning/serializers.py` | Temizlik islemi ve temizlik uygulama serializerlari. |
| `apps/cleaning/views.py` | Temizlik onerileri, temizlik uygulama ve islem gecmisi ViewSet'i. |
| `apps/cleaning/urls.py` | Cleaning ViewSet router'i. |
| `apps/cleaning/tests.py` | Cleaning app icin test dosyasi; su an anlamli test yok. |
| `apps/cleaning/services/cleaning_engine.py` | Temel temizlik motoru. Eksik doldurma, duplicate silme, bos satir/kolon temizleme, kolon dislama, para/tarih/metin normalize etme ve hesaplanabilir alanlari tamamlama islemlerini yapar. |
| `apps/cleaning/services/missing_value_service.py` | Eksik degerler icin risk seviyeli ve kolon tipine duyarlı oneriler uretir. |
| `apps/cleaning/services/__init__.py` | Services paket dosyasi. |
| `apps/cleaning/migrations/0001_initial.py` | CleaningOperation tablosunu olusturan migration. |
| `apps/cleaning/migrations/__init__.py` | Migration paket dosyasi. |

### apps/transformations

| Dosya | Aciklama |
| --- | --- |
| `apps/transformations/__init__.py` | Transformations app paket dosyasi. |
| `apps/transformations/apps.py` | Django app config. |
| `apps/transformations/models.py` | `TransformationOperation` modeli. |
| `apps/transformations/admin.py` | TransformationOperation admin listesi. |
| `apps/transformations/serializers.py` | Donusum islemi ve donusum uygulama serializerlari. |
| `apps/transformations/views.py` | Donusum uygulama ve islem gecmisi ViewSet'i. |
| `apps/transformations/urls.py` | Transformation ViewSet router'i. |
| `apps/transformations/tests.py` | Transformations app icin test dosyasi; su an anlamli test yok. |
| `apps/transformations/services/transformation_engine.py` | Donusum motoru. Metin, tarih, para ve sayisal donusumleri uygular, sonucu cleaned file olarak kaydeder. |
| `apps/transformations/services/date_transformer.py` | Tarih kolonunu normalize eder ve yil/ay/gun kolonlari turetir. |
| `apps/transformations/services/text_transformer.py` | Metin trimleme, harf duzeni ve kategori standardizasyonu yapar. |
| `apps/transformations/services/__init__.py` | Services paket dosyasi. |
| `apps/transformations/migrations/0001_initial.py` | TransformationOperation tablosunu olusturan migration. |
| `apps/transformations/migrations/__init__.py` | Migration paket dosyasi. |

### apps/charts

| Dosya | Aciklama |
| --- | --- |
| `apps/charts/__init__.py` | Charts app paket dosyasi. |
| `apps/charts/apps.py` | Django app config. |
| `apps/charts/models.py` | `ChartResult` modeli. |
| `apps/charts/admin.py` | ChartResult admin listesi. |
| `apps/charts/serializers.py` | ChartResult ve grafik olusturma serializerlari. |
| `apps/charts/views.py` | Grafik onerisi, grafik verisi olusturma ve grafik listeleme ViewSet'i. |
| `apps/charts/urls.py` | Charts ViewSet router'i. |
| `apps/charts/tests.py` | Grafik veri hazirlama ve grafik onerme servisleri icin kapsamli unit testler. |
| `apps/charts/services/chart_data_builder.py` | Secilen kolonlardan Chart.js tarafinda kullanilacak gruplanmis veri uretir. Bar, line, scatter ve histogram hazirliklari burada yapilir. |
| `apps/charts/services/chart_recommender.py` | Veri kategorisi ve kolon profillerine gore grafik onerileri uretir, kalite skoru verir, tekrar eden onerileri filtreler. |
| `apps/charts/services/__init__.py` | Services paket dosyasi. |
| `apps/charts/migrations/0001_initial.py` | ChartResult tablosunu olusturan migration. |
| `apps/charts/migrations/__init__.py` | Migration paket dosyasi. |

### apps/ai_assistant

| Dosya | Aciklama |
| --- | --- |
| `apps/ai_assistant/__init__.py` | AI assistant app paket dosyasi. |
| `apps/ai_assistant/apps.py` | Django app config. |
| `apps/ai_assistant/models.py` | `AISuggestion` modeli. |
| `apps/ai_assistant/admin.py` | AISuggestion admin listesi. |
| `apps/ai_assistant/serializers.py` | AISuggestion serializer. |
| `apps/ai_assistant/views.py` | Profil yorumu uretme ve AI onerilerini listeleme ViewSet'i. |
| `apps/ai_assistant/urls.py` | AI ViewSet router'i. |
| `apps/ai_assistant/tests.py` | Prompt ve provider router testleri. Mevcut kodla uyumsuz import beklentisi vardir. |
| `apps/ai_assistant/services/ai_provider.py` | Base provider, local fallback provider ve `AI_PROVIDER` degerine gore provider secimi. |
| `apps/ai_assistant/services/auto_provider.py` | Groq, OpenRouter, Gemini ve fallback sirali otomatik provider. |
| `apps/ai_assistant/services/gemini_provider.py` | Gemini API uzerinden metin uretimi. Kota/key/servis hatalarini kullanici dostu mesaja cevirir. |
| `apps/ai_assistant/services/groq_provider.py` | Groq chat completions endpointini kullanir. |
| `apps/ai_assistant/services/openrouter_provider.py` | OpenRouter chat completions endpointini kullanir. |
| `apps/ai_assistant/services/prompt_builder.py` | Profil, temizlik ve grafik yorumlari icin prompt metinleri uretir. |
| `apps/ai_assistant/services/__init__.py` | Services paket dosyasi. |
| `apps/ai_assistant/migrations/0001_initial.py` | AISuggestion tablosunu olusturan migration. |
| `apps/ai_assistant/migrations/__init__.py` | Migration paket dosyasi. |

### apps/reports

| Dosya | Aciklama |
| --- | --- |
| `apps/reports/__init__.py` | Reports app paket dosyasi. |
| `apps/reports/apps.py` | Django app config. |
| `apps/reports/models.py` | `FinalReport` modeli. |
| `apps/reports/admin.py` | FinalReport admin listesi. |
| `apps/reports/serializers.py` | FinalReport serializer. |
| `apps/reports/views.py` | Final rapor olusturma ve rapor getirme ViewSet'i. |
| `apps/reports/urls.py` | Reports ViewSet router'i. |
| `apps/reports/tests.py` | Reports app icin test dosyasi; su an anlamli test yok. |
| `apps/reports/services/export_service.py` | Temizlenmis CSV dosyasini final Excel rapor dosyasina cevirir. |
| `apps/reports/services/report_generator.py` | Temizlik, donusum, grafik ve ileri profil bilgilerini birlestirip AI destekli ya da fallback final rapor metni uretir. Saklama tercihine gore orijinal/temizlenmis dosyalari silebilir. |
| `apps/reports/services/__init__.py` | Services paket dosyasi. |
| `apps/reports/migrations/0001_initial.py` | FinalReport tablosunu olusturan migration. |
| `apps/reports/migrations/__init__.py` | Migration paket dosyasi. |

### apps/core

| Dosya | Aciklama |
| --- | --- |
| `apps/core/__init__.py` | Core app paket dosyasi. |
| `apps/core/apps.py` | Django app config. |
| `apps/core/models.py` | Su an ek model yok. |
| `apps/core/admin.py` | Admin kayitlari icin ayrilmis dosya; su an ozel kayit yok. |
| `apps/core/views.py` | Template sayfalari: login, register, logout, dashboard, upload, wizard, datasets, reports. |
| `apps/core/urls.py` | Template sayfalarinin URL haritasi. |
| `apps/core/analysis_views.py` | Analiz sihirbazinin kullandigi konsolide DRF function-based endpointleri. Profil, temizlik, donusum, grafik, AI yorum, rapor ve indirme akisi burada toplanmistir. |
| `apps/core/analysis_urls.py` | `analysis_views.py` icindeki endpointleri `/api/analysis/<session_id>/...` altina baglar. |
| `apps/core/api.py` | Standart `success_response` ve `error_response` yardimcilari. |
| `apps/core/permissions.py` | Nesne sahibini kontrol eden `IsOwner` permission sinifi. |
| `apps/core/services/dataframe_store.py` | Mevcut dataframe'i okur; varsa cleaned file'i, yoksa original file'i kullanir. Temizlenmis dataframe'i CSV olarak kaydeder. |
| `apps/core/services/numeric_utils.py` | `safe_numeric_series` icin geriye donuk export dosyasi. |
| `apps/core/services/__init__.py` | Services paket dosyasi. |
| `apps/core/utils/dataframe_utils.py` | Kirli sayi/para ve karisik tarih formatlarini guvenli pandas serilerine ceviren yardimcilar. |
| `apps/core/utils/__init__.py` | Utils paket dosyasi. |
| `apps/core/tests.py` | Upload, owner scoping, chart error response, dataframe store ve numeric parsing testleri. |
| `apps/core/migrations/__init__.py` | Migration paket dosyasi. |

### frontend

| Dosya/Klasor | Aciklama |
| --- | --- |
| `frontend/package.json` | React/Vite bagimliliklari ve `npm run dev` komutu. |
| `frontend/vite.config.js` | Vite dev server ayari. Frontend `5100` portunda calisir; `/api` ve `/media` isteklerini `VITE_API_PORT` ile belirtilen backend portuna proxy eder. |
| `frontend/.env.example` | Frontend icin ornek port ayari. `frontend/.env` olarak kopyalanir. |
| `frontend/src/` | Guncel React arayuz kodlari. Dashboard, veri setleri, raporlar ve analiz sihirbazi sayfalari burada bulunur. |

### static ve templates

Temiz kaynak paketinde `static/` ve `templates/` klasorleri sadece bos placeholder olarak tutulur. Projenin aktif kullanici arayuzu React/Vite tarafindadir. Buyuk gorsel ve video dosyalari `frontend/public/img/` altinda tutulur.

### media

| Klasor | Aciklama |
| --- | --- |
| `media/original_files/` | Kullanicilarin yukledigi orijinal CSV dosyalari. |
| `media/cleaned_files/` | Temizlik ve donusum sonrasi uretilen CSV dosyalari. |
| `media/reports/` | Final rapor/export asamasinda uretilen XLSX dosyalari. |

`media/` klasoru uygulama calisirken gereklidir. Bu nedenle klasorler GitHub'da `.gitkeep` dosyalariyla bos olarak tutulur. Kullanici yuklemeleri, temizlenmis CSV dosyalari ve XLSX rapor ciktisi Git'e eklenmez; `.gitignore` bu dosyalari disarida birakir.

### scratch

| Dosya | Aciklama |
| --- | --- |
| `scratch/find_session_with_missing.py` | Eksik degerli analiz oturumu bulmak icin manuel yardimci script. |
| `scratch/find_specific_examples.py` | Belirli kolon/senaryo orneklerini bulmak icin yardimci script. |
| `scratch/test_auto_clean_response.py` | Auto-clean endpoint/logic cevabini manuel incelemek icin script. |
| `scratch/test_chart_recommendations.py` | Grafik onerilerini manuel test etmek icin script. |
| `scratch/test_cleaning_suggestions.py` | Temizlik onerilerini manuel test etmek icin script. |
| `scratch/test_date_normalization_fix.py` | Tarih normalize etme duzeltmesini manuel denemek icin script. |
| `scratch/test_derived_fields.py` | Formulle tamamlanan alanlari manuel test etmek icin script. |
| `scratch/test_final_auto_clean.py` | Final auto-clean akisinda endpoint cevabini manuel test etmek icin script. |
| `scratch/test_new_cleaning_ops.py` | Yeni temizlik operasyonlarini manuel denemek icin script. |

## Mevcut Test Durumu

Calisan kontrol:

```bash
.venv/bin/python manage.py check
```

Sonuc:

```text
System check identified no issues (0 silenced).
```

Uygulama bazli testlerde gorulen mevcut problemler:

- Kok dizindeki `test_report.py` ve `test_error.py` dosyalari klasik unit test degil; dosya import edildiginde `django.setup()` sonrasi gercek DB uzerinden kod calistiriyor. Bu nedenle tam `manage.py test` komutu bu dosyalari da kesfedip lokal `db.sqlite3` ve `media/` uzerinde yan etki uretebilir. Bu scriptler `scratch/` altina alinmali veya `if __name__ == "__main__":` korumasi ile duzenlenmeli.
- `apps/core/tests.py`: `safe_numeric_series` testi `"1,200.50"` degerinin `1200.50` olmasini bekliyor, mevcut kod `1.2005` uretiyor.
- `apps/charts/tests.py`: line chart tarih parse/siralama testlerinde beklenen aylar ve toplamlar mevcut kodla uyusmuyor. `dayfirst=True` ve karisik ISO tarihleri birlikte ele alinmali.
- `apps/charts/tests.py`: stok grafik onerisi testinde beklenen baslik `Ürünlere Göre Stok Miktarı`, mevcut kod `Ürünlere Göre Mevcut Stok` gibi yeni basliklar uretiyor. Ya test yeni davranisa guncellenmeli ya da baslik uyumlulugu korunmali.
- `apps/ai_assistant/tests.py`: testler `reset_ai_provider_cache_for_tests` fonksiyonunu import etmeye calisiyor, ancak `ai_provider.py` icinde bu fonksiyon yok.

Bu problemler uygulamanin temel Django check sonucunu bozmaz, fakat devralma sonrasi ilk teknik borc olarak ele alinmalidir.

## Dikkat Edilmesi Gereken Noktalar

- `DEBUG=True`, default `SECRET_KEY` ve `CORS_ALLOW_ALL_ORIGINS=True` lokal gelistirme icin uygun; uretimde degistirilmeli.
- `db.sqlite3`, `.env` dosyalari ve `media/` altindaki kullanici dosyalari Git'e eklenmemelidir. Repo sadece `media` klasor yapisini `.gitkeep` ile tasir.
- React tarafindaki wizard kodu buyuk. `frontend/src/pages/wizard-logic.js` ve ilgili sayfa/stil dosyalari parcalanirsa bakim kolaylasir.
- App bazli ViewSet URL dosyalari var ama ana uygulama core analysis endpointleri uzerinden akiyor. Bu karar dokumante edilmeli veya router yapisi sadeleştirilmeli.
- `prompt_builder.py` icinde `build_chart_comment_prompt` iki kez tanimlanmis. Python son tanimi kullanir; ilk tanim temizlenebilir.
- Temizlik/donusum islemleri cleaned CSV uzerine yazar. Geri alma/versiyonlama yok.
- API tarafinda JWT kullanilir; React istemcisi token'i localStorage'dan okuyup `Authorization: Bearer ...` header'i ile gonderir.
- Upload limiti `DatasetViewSet.create` icinde hardcoded `10 MB`. Ayara tasinabilir.

## Projeyi Bozmadan Güzellestirme Plani

Bu projede hazir yapiyi bozmadan ilerlemek icin en guvenli yol backend ve frontend sinirlarini korumaktir. Veri isleme, AI ve raporlama mantigi Django app'lerinde kalmali; kullanici arayuzu React tarafinda gelistirilmelidir.

### 1. Ilk Teknik Temizlik

- Testleri mevcut davranisla uyumlu hale getir.
- Kok dizindeki manuel test scriptlerini `scratch/` altina tasi veya `if __name__ == "__main__":` korumasi ekle.
- `safe_numeric_series` icin US/TR formatlarini birlikte dogru parse edecek kucuk duzeltme ekle.
- AI provider testlerinin bekledigi cache reset fonksiyonunu ya ekle ya da testleri mevcut cache'siz tasarima gore guncelle.
- Yeni servis eklenirse kullanilan paketler `requirements.txt` icine dogrudan yazilmali.
- `prompt_builder.py` icindeki cift fonksiyon tanimini temizle.

### 2. Veri Seti Deneyimi

- Dashboard arama kutusunu gercekten calisir hale getir.
- Veri seti silme/arsivleme icin Django view ve soft delete akisi ekle.
- Dosya yuklemede kolon sayisi, satir sayisi ve encoding hatalarini daha anlasilir goster.
- Yuklenen dosya icin ilk 20 satir onizleme karti ekle.

### 3. Analiz Sihirbazi

- `frontend/src/pages/wizard-logic.js` icindeki buyuk parcalari daha kucuk yardimci fonksiyonlara veya React componentlerine ayir.
- Her adimin durumunu backend'de daha net tut: `profile_ready`, `cleaning_done`, `transforming_done`, `charts_ready`, `completed`.
- Kullanici adim degistirdiginde son durumu kaydet ve sayfa yenilenince kaldigi adimdan devam et.
- Temizlik/donusum islem gecmisini UI'da daha okunur hale getir.

### 4. Güvenli Geri Alma

- Her temizlik/donusum oncesi onceki cleaned file surumunu saklayan basit bir `DatasetVersion` modeli eklenebilir.
- Kullanici "son islemi geri al" diyebilir.
- Bu Django modeli ve FileField ile yapilabilir; ek framework gerekmez.

### 5. Rapor ve Grafik Kalitesi

- Rapor basligini veri kategorisine gore dinamik yap: satis raporu, stok raporu, gelir-gider raporu gibi.
- Grafiklerde para formatlama, yuzde formatlama ve negatif deger uyarisi daha belirgin hale getirilebilir.
- Grafik onerileri icin "neden bu grafik?" aciklamasi UI'da daha kisa ve is diliyle gosterilebilir.
- Final rapora kullanicinin olusturdugu grafiklerin kisa yorumlarini ekle.

### 6. Dosya Saklama ve Gizlilik

- `media/` icin periyodik temizlik yapan Django management command ekle.
- `temporary` secenegi icin sadece rapor sonunda degil, hata durumunda da dosya temizligi dusunulmeli.
- Uretime hazirlikta `db.sqlite3`, `.env`, `media/` icindeki dosyalar, `.DS_Store`, `Icon\r` gibi yerel dosyalar repo disinda tutulmali.

### 7. Test Kapsami

- Cleaning engine icin unit testler ekle.
- Transformation engine icin tarih/para/metin donusum testleri ekle.
- Report generator icin fallback rapor testi ekle.
- React/API entegrasyonu icin upload, wizard adimlari, grafik uretimi ve rapor akisi test edilebilir.

### 8. React Arayuz Iyilestirmeleri

- Dashboard, veri setleri, raporlar ve wizard ekranlari React component yapisi icinde sadeleştirilebilir.
- API hatalari Axios tarafinda ortak bir hata yakalama katmaniyla daha okunur gosterilebilir.
- Form validasyonlari frontend'de kullanici dostu mesajlarla, backend'de DRF serializer kontrolleriyle desteklenebilir.
- Tekrarlayan buton, tablo, modal ve kart yapilari ortak React componentlerine ayrilabilir.

## Onerilen Ilk Sprint

1. Testleri yesile dondur.
2. `README.md` ve repo hijyenini tamamla.
3. React wizard kodunu kucuk component ve yardimci dosyalara ayir.
4. Dashboard aramasini ve veri seti silme/arsivleme ozelligini ekle.
5. Temizlik/donusum icin geri alma modelini tasarla.

Bu siralama, mevcut yapinin davranisini bozmadan projeyi daha okunur, test edilebilir ve takim halinde gelistirilebilir hale getirir.
