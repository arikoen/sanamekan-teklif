"""
Sanamekan Teklif Sistemi — Flask Backend
Çalıştır: python app.py
Adres:    http://localhost:5000
"""

from flask import Flask, render_template, request, send_file, jsonify
import json, io, os, base64
from generate_pdf import build_pdf

app = Flask(__name__)

# Menüleri yükle
with open("menus.json", encoding="utf-8") as f:
    MENUS = json.load(f)

@app.route("/")
def index():
    return render_template("index.html", menus=MENUS)

@app.route("/api/menus")
def api_menus():
    return jsonify(MENUS)

@app.route("/api/generate-pdf", methods=["POST"])
def generate_pdf_endpoint():
    data = request.json

    # Fotoğrafları base64'ten bytes'a çevir
    photos = []
    for photo_b64 in data.get("photos", []):
        if photo_b64.startswith("data:"):
            photo_b64 = photo_b64.split(",")[1]
        photos.append(base64.b64decode(photo_b64))

    # Seçilen menüyü al
    menu_index = int(data.get("menu_index", 0))
    selected_menu = MENUS[menu_index]

    teklif = {
        "musteri_adi":   data.get("musteri_adi", ""),
        "firma":         data.get("firma", ""),
        "teklif_tarihi": data.get("teklif_tarihi", ""),
        "mekan":         data.get("mekan", ""),
        "etkinlik_turu": data.get("etkinlik_turu", ""),
        "kisi":          data.get("kisi", ""),
        "tarih":         data.get("tarih", ""),
        "saat":          data.get("saat", ""),
        "fotograf_link": data.get("fotograf_link", ""),
        "tanitim":       data.get("tanitim", ""),
        "menu":          selected_menu,
        "premium_icki":  data.get("premium_icki", False),
        "busson":        data.get("busson", False),
        "otopark":       data.get("otopark", True),
        "ek_not":        data.get("ek_not", ""),
        "photos":        photos,
    }

    pdf_bytes = build_pdf(teklif)

    musteri = teklif["musteri_adi"].replace(" ", "_")
    tarih   = teklif["tarih"].replace(" ", "_").replace(",", "")
    filename = f"Sanamekan_Teklif_{musteri}_{tarih}.pdf"

    return send_file(
        io.BytesIO(pdf_bytes),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=filename
    )

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug)
