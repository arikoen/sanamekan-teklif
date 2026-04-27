# Sanamekan Teklif Sistemi

## Proje Özeti
Sanamekan ekibinin mekan kiralama tekliflerini oluşturduğu web uygulaması.
Form doldurulur → anlık önizleme görünür → PDF indirilir.

---

## Klasör Yapısı

```
sanamekan_app/
├── index.html          → Ana uygulama (form + önizleme)
├── app.py              → Flask sunucusu (PDF endpoint)
├── generate_pdf.py     → PDF üretici modülü
├── menus.json          → Menü verisi (buradan güncellenir)
├── assets/
│   └── logo.png        → Sanamekan logosu (eklenecek)
└── README.md           → Bu dosya
```

---

## Teknoloji Seçenekleri

### Seçenek A — Tamamen Frontend (Mevcut HTML)
- `index.html` dosyasını deploy et
- PDF: Tarayıcının yazdır özelliği
- Backend gerekmez → **En hızlı yol**

### Seçenek B — Full Stack (Önerilen)
- Frontend: `index.html`
- Backend: Python Flask (`app.py`)
- PDF üretimi: `generate_pdf.py` (server-side, daha temiz)
- Kullanıcı form doldurur → PDF İndir → server üretip gönderir

---

## Kurulum

```bash
pip install flask reportlab Pillow
python app.py
# → http://localhost:5000
```

---

## Renk Paleti
| Renk       | Kod       |
|------------|-----------|
| Turuncu    | #f47e43   |
| Koyu       | #1a1a1a   |
| Krem       | #f5efe6   |
| Çizgi      | #e0dbd4   |

## Menü Güncellemesi
`menus.json` dosyasını düzenle → otomatik yansır.

## Acente (Footer'da sabit)
Sanamekan Organizasyon Danışmanlık ve Ticaret A.Ş. · Acente Belge No: 18178
