"""
Sanamekan Teklif Sistemi — Flask Backend
Çalıştır: python app.py
Adres:    http://localhost:5000
"""

from flask import Flask, render_template, request, send_file, jsonify
import json, io, os, base64
from generate_pdf_feriye import build_pdf as build_pdf_feriye
from generate_pdf_shpy   import build_pdf as build_pdf_shpy
from generate_pdf_boho   import build_pdf as build_pdf_boho

app = Flask(__name__)

_BASE = os.path.dirname(os.path.abspath(__file__))

def _load_mekan(name):
    path = os.path.join(_BASE, "mekanlar", f"{name}.json")
    with open(path, encoding="utf-8") as f:
        return json.load(f)

MEKANLAR = {
    "feriye":          _load_mekan("feriye"),
    "shpy":            _load_mekan("shpy"),
    "boho_bosphorus":  _load_mekan("boho_bosphorus"),
}

@app.route("/")
def index():
    return render_template("index.html", mekanlar=MEKANLAR)

@app.route("/api/mekanlar")
def api_mekanlar():
    return jsonify(MEKANLAR)

@app.route("/api/generate-pdf", methods=["POST"])
def generate_pdf_endpoint():
    data     = request.json
    mekan_id = data.get("mekan_id", "feriye")
    mekan    = MEKANLAR.get(mekan_id)

    if not mekan:
        return jsonify({"error": "Bilinmeyen mekan"}), 400

    # Fotoğrafları base64'ten bytes'a çevir
    photos = []
    for photo_b64 in data.get("photos", []):
        if photo_b64.startswith("data:"):
            photo_b64 = photo_b64.split(",")[1]
        photos.append(base64.b64decode(photo_b64))

    common = {
        "musteri_adi":   data.get("musteri_adi", ""),
        "firma":         data.get("firma", ""),
        "teklif_tarihi": data.get("teklif_tarihi", ""),
        "etkinlik_turu": data.get("etkinlik_turu", ""),
        "kisi":          data.get("kisi", ""),
        "tarih":         data.get("tarih", ""),
        "saat":          data.get("saat", ""),
        "ek_not":        data.get("ek_not", ""),
        "photos":        photos,
    }

    if mekan_id == "feriye":
        menu_index = int(data.get("menu_index", 0))
        teklif = {
            **common,
            "mekan":         data.get("mekan", mekan["salon"]),
            "fotograf_link": data.get("fotograf_link", mekan["fotograf_link"]),
            "tanitim":       data.get("tanitim", mekan["tanitim"]),
            "menu":          mekan["menuler"][menu_index],
            "premium_icki":  data.get("premium_icki", False),
            "busson":        data.get("busson", False),
            "otopark":       data.get("otopark", True),
        }
        pdf_bytes    = build_pdf_feriye(teklif)
        mekan_label  = "Feriye"

    elif mekan_id == "boho_bosphorus":
        teklif = {
            **common,
            "tanitim":           data.get("tanitim",      mekan["tanitim"]),
            "fotograf_link":     data.get("fotograf_link", mekan["fotograf_link"]),
            "kisi_sayi":         int(data.get("kisi_sayi", 15)),
            "mekan_bedeli":      2800.0,
            "finger_food":       data.get("finger_food",  False),
            "finger_food_birim": 45.0,
            "finger_food_data":  mekan.get("finger_food", {}),
            "icki_paketi":       data.get("icki_paketi",  False),
            "icki_birim":        30.0,
            "icki_paketi_data":  mekan.get("icki_paketi", []),
            "ses_paketi":        data.get("ses_paketi",   False),
            "ses_bedeli":        300.0,
            "sartlar":           mekan.get("sartlar", []),
        }
        pdf_bytes   = build_pdf_boho(teklif)
        mekan_label = "Boho"

    else:  # shpy
        teklif = {
            **common,
            "mekan_ad":      mekan["ad"],
            "adres":         mekan["adres"],
            "tanitim":       data.get("tanitim", mekan["tanitim"]),
            "fotograf_link": data.get("fotograf_link", mekan["fotograf_link"]),
            "alan":          data.get("alan", ""),
            "paket_fiyati":  mekan["paket_fiyati"],
            "alanlar":       mekan["alanlar"],
            "opsiyonlar":    mekan["opsiyonlar"],
            "notlar":        mekan["notlar"],
            "saat_kokteyl":  data.get("saat_kokteyl", "19:00–20:00"),
            "saat_yemek":    data.get("saat_yemek",   "20:00–23:59"),
            "truss":         data.get("truss",       False),
            "vale":          data.get("vale",        False),
            "after_party":   data.get("after_party", False),
            "busson":        data.get("busson",      False),
        }
        pdf_bytes   = build_pdf_shpy(teklif)
        mekan_label = "SHPY"

    musteri  = common["musteri_adi"].replace(" ", "_")
    tarih    = common["tarih"].replace(" ", "_").replace(",", "")
    filename = f"Sanamekan_Teklif_{mekan_label}_{musteri}_{tarih}.pdf"

    return send_file(
        io.BytesIO(pdf_bytes),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=filename,
    )

if __name__ == "__main__":
    port  = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug)
