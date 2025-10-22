## Mini Shop – Asenkron Sipariş Sistemi

**FastAPI + Gunicorn/Uvicorn + Celery + RabbitMQ + MySQL (InnoDB) + Redis + Prometheus**

Yüksek hacimli sipariş kabulünü, arka planda kuyruk/worker ile tamamlayan örnek bir mimari. API, yoğunluk anlarında “kabul et ve sıraya bırak” (202 + `PENDING`) yaklaşımıyla tepki verir; iş mantığı ve stok/hesap hareketleri Celery çalışanları tarafından **asenkron** işlenir.

## İçindekiler

- [Neden bu tasarım?](#neden-bu-tasarım)
- [Sistem Mimarisi (UML)](#sistem-mimarisi-uml)
- [Veri Modeli](#veri-modeli)
- [Ön Koşullar](#ön-koşullar)
- [Kurulum ve Çalıştırma](#kurulum-ve-çalıştırma)
- [API Uçları Örnekleri](#api-uçları-örnekleri)
- [Yük Testleri](#yük-testleri)
- [Gözlemlenebilirlik](#gözlemlenebilirlik)

## Neden bu tasarım?

- **Hızlı kabul (API katmanı)**: Senkron işlem yerine `202 Accepted` + `order_id` döner, böylece **ani 1k RPS** patlamalarında API thread’leri bloke olmaz.
- **Dar kilitlenme alanı (DB)**: Worker, sadece **Product** satırını `SELECT ... FOR UPDATE NOWAIT` ile kilitler; ücret düşümü **koşullu UPDATE** ile yapılır.
- **Deadlock koşullarına hazırlık**: NOWAIT/1213 hatalarında **jitter’lı backoff** ile yeniden deneme yapılır.
- **Ölçülebilirlik**: `/metrics` Prometheus’a açıktır; k6 ile yük üretip, worker tüketim hızını izleyebilirsin.

## Sistem Mimarisi (UML)

- app/docs klasöründe bulabilirsiniz.

## Veri Modeli

- app/docs klasöründe bulabilirsiniz.

  **MySQL DDL**

  - app/mysql-db-dump.sql dosyasında bulabilirsiniz.

## Ön Koşullar

- **Docker** ve **Docker Compose**
- (Opsiyonel) `jq`, `curl`

## Kurulum ve Çalıştırma

### 1) Servisleri ayağa kaldır

```bash
docker compose up -d --build
```

- API: `http://localhost:8000`
- Prometheus metric’leri: `http://localhost:8000/metrics`
- MySQL: `127.0.0.1:3306` (user/pass: `app` / `app`, db: `shopdb`)

> Compose proje adı klasör adına göre `*_default` ağını oluşturur. Repo klasörün adı `app` ise k6 komutlarında `--network app_default` kullanacağız.

### 2) DB şemasını ve örnek veri

Repo’da `mysql-db-dump.sql` dosyası buluyor. MySQL bu dosyayı kullanarak tabloları oluşturur.

## API Uçları Örnekleri

### Ürün getir

```bash
curl -s http://localhost:8000/products/33333333-3333-3333-3333-333333333333 | jq
```

### Müşteri oluştur

```bash
curl -s -X POST http://localhost:8000/customers \
  -H 'content-type: application/json' \
  -d '{"username":"load-user-1"}' | jq
```

### Sipariş oluştur (async)

```bash
curl -s -X POST http://localhost:8000/orders \
 -H 'content-type: application/json' \
 -d '{"customer_id":"1","product_id":"1"}' | jq
```

Yanıt örneği:

```json
{ "order_id": "....", "status": "PENDING" }
```

---

## Yük Testleri

Aşağıdaki komutlar **grafana/k6** container’ını, Compose ağının içine bağlayarak (API servisine `http://api:8000` adıyla erişerek) çalıştırır.

> **Not**: Aşağıdaki `--network app_default` bölümü, compose ağ adınla eşleşmeli. Klasörün adı farklıysa ağaç ad da `foldername_default` olur.

### NFR Senaryosu: 10 saniyede 10.000 istek (~1000 RPS)

```bash
docker run --rm -i --network app_default -e BASE_URL="http://api:8000" -e PRODUCT_ID=2 -e CUSTOMER_ID=2 -v "${PWD}:/work" -w /work grafana/k6 run /work/loadtests/async_create_200ms.js
```

**Beklenenler**

- API, **10.000** isteğin tamamını **202 + PENDING** ile kabul etmeli (ağ/5xx hatası olmamalı).
- Flood bittikten sonra **≤ 5 dakika** içinde **tüm siparişler `COMPLETED`** olmalı.
- Test sonunda ürün stoğu **tam olarak 10.000 azalmalı**.

**Kontrol**

- `docker compose exec mysql mysql -uapp -papp shopdb -e "Select Count(*) from orders Where status='COMPLETED';"` komutu ile COMPLETED olan orderlar kontrol edilir.

### NFR Senaryosu: GET Ürün – 1000 RPS, p99 ≤ 100 ms

**Çalıştırma (k6 container içinde):**

```bash
docker run --rm -i --network app_default -e BASE_URL="http://api:8000" -e PRODUCT_ID=11111111-1111-1111-1111-111111111111 -v "${PWD}:/work" -w /work grafana/k6 run /work/loadtests/get_product_1000rps_p99_100ms.js
```

**Beklenenler**

- `http_req_failed: 0%`
- `http_req_duration` **p99 ≤ 100 ms**
- `dropped_iterations: 0`

**Kontrol**

- Test kendi içerisinde p99 hesabını yapar ve test sonunda console çıktısı olarak verir.


### NFR Senaryosu: Yarış Durumu (Race Condition) – Aynı ürüne eşzamanlı 100 sipariş

Bu betik aynı ürüne kısa sürede 100 sipariş vererek **stok tüketimi + cüzdan düşümü** akışında yarış durumu hatası (negatif stok, çift çekim vb.) olup olmadığını sınar.

**Çalıştırma:**

- Çalıştırmadan önce `docker compose exec mysql mysql -uapp -papp shopdb -e "DELETE FROM orders"` komutu ile ilk testin sonuçları sıfırlanır.

```bash
python3 ./loadtests/race_condition_100.py --product-id 1 --customer-id 1
```

**Beklenenler**

- Tüm POST’lar **202 + order_id** döner (API katmanı asenkron kabul).
- Negatif stok **olmamalı**, `COMPLETED + FAILED` toplamı **denenen sipariş** sayısına eşit olmalı.

**Kontrol**

- Test sonucu `docker compose exec mysql mysql -uapp -papp shopdb -e "Select status, COUNT(*) AS count from orders GROUP BY status""` komutu ile kontrol edilir.'

## Gözlemlenebilirlik

- **Prometheus** metric’leri: `http://localhost:8000/metrics`
