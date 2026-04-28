"""
Sanamekan Teklif Sistemi — Flask Backend v3
Çalıştır: python app.py
Adres:    http://localhost:5000
Admin:    http://localhost:5000/admin
"""

from flask import Flask, render_template, request, send_file, jsonify
import json, io, os, base64, glob, tempfile
from datetime import datetime

app = Flask(__name__)

MEKANLAR_DIR = "mekanlar"
ARSIV_FILE   = "arsiv.json"

def load_mekanlar():
    mekanlar = {}
    for path in glob.glob(f"{MEKANLAR_DIR}/*.json"):
        mid = os.path.splitext(os.path.basename(path))[0]
        with open(path, encoding="utf-8") as f:
            mekanlar[mid] = json.load(f)
    return mekanlar

def load_arsiv():
    if not os.path.exists(ARSIV_FILE):
        return []
    with open(ARSIV_FILE, encoding="utf-8") as f:
        return json.load(f)

def save_arsiv(arsiv):
    with open(ARSIV_FILE, "w", encoding="utf-8") as f:
        json.dump(arsiv, f, ensure_ascii=False, indent=2)

def save_mekan(mid, data):
    os.makedirs(MEKANLAR_DIR, exist_ok=True)
    with open(f"{MEKANLAR_DIR}/{mid}.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def run_pdf(mekan_id, teklif):
    tmp = tempfile.mktemp(suffix=".pdf")
    if mekan_id == "feriye":
        from generate_pdf_feriye import build
    elif mekan_id == "shpy":
        from generate_pdf_shpy import build
    elif mekan_id == "boho_bosphorus":
        from generate_pdf_boho import build
    else:
        from generate_pdf_feriye import build
    build(teklif, tmp)
    with open(tmp, "rb") as f:
        pdf_bytes = f.read()
    os.remove(tmp)
    return pdf_bytes

@app.route("/")
def index():
    return render_template("index.html", mekanlar=load_mekanlar())

@app.route("/admin")
def admin():
    return render_template("admin.html", mekanlar=load_mekanlar(), arsiv=load_arsiv())

@app.route("/api/mekanlar")
def api_mekanlar():
    return jsonify(load_mekanlar())

@app.route("/api/mekan/<mid>", methods=["GET"])
def api_mekan_get(mid):
    m = load_mekanlar().get(mid)
    return jsonify(m) if m else (jsonify({"error": "bulunamadı"}), 404)

@app.route("/api/mekan/<mid>", methods=["POST"])
def api_mekan_guncelle(mid):
    save_mekan(mid, request.json)
    return jsonify({"ok": True})

@app.route("/api/mekan", methods=["POST"])
def api_mekan_ekle():
    data = request.json
    mid  = data.get("id", "").strip().lower().replace(" ", "_")
    if not mid:
        return jsonify({"error": "id gerekli"}), 400
    save_mekan(mid, data)
    return jsonify({"ok": True, "id": mid})

@app.route("/api/mekan/<mid>", methods=["DELETE"])
def api_mekan_sil(mid):
    path = f"{MEKANLAR_DIR}/{mid}.json"
    if os.path.exists(path):
        os.remove(path)
    return jsonify({"ok": True})

@app.route("/api/arsiv")
def api_arsiv():
    return jsonify(load_arsiv())

@app.route("/api/generate-pdf", methods=["POST"])
def generate_pdf_endpoint():
    data     = request.json
    mekan_id = data.get("mekan_id", "feriye")
    mekanlar = load_mekanlar()
    mekan    = mekanlar.get(mekan_id, {})

    photos = []
    for p in data.get("photos", []):
        if p.startswith("data:"):
            p = p.split(",")[1]
        photos.append(base64.b64decode(p))

    teklif = {
        "musteri_adi":   data.get("musteri_adi", ""),
        "firma":         data.get("firma", ""),
        "teklif_tarihi": data.get("teklif_tarihi", ""),
        "mekan":         mekan.get("ad", ""),
        "etkinlik_turu": data.get("etkinlik_turu", ""),
        "kisi":          data.get("kisi", ""),
        "tarih":         data.get("tarih", ""),
        "saat":          data.get("saat", ""),
        "fotograf_link": mekan.get("fotograf_link", ""),
        "tanitim":       mekan.get("tanitim", ""),
        "ek_not":        data.get("ek_not", ""),
        "photos":        photos,
    }

    if mekan_id == "feriye":
        menuler = mekan.get("menuler", [])
        idx = int(data.get("menu_index", 0))
        teklif["menu"]          = menuler[idx] if menuler else {}
        teklif["premium_icki"]  = data.get("premium_icki", False)
        teklif["busson"]        = data.get("busson", False)
        teklif["otopark"]       = data.get("otopark", True)

    elif mekan_id == "shpy":
        teklif["alan"]          = data.get("alan", "Harem Bahçe")
        teklif["saat_kokteyl"]  = data.get("saat_kokteyl", "19:00–20:00")
        teklif["saat_yemek"]    = data.get("saat_yemek",   "20:00–23:59")
        teklif["truss"]         = data.get("truss",       False)
        teklif["vale"]          = data.get("vale",        False)
        teklif["after_party"]   = data.get("after_party", False)
        teklif["busson"]        = data.get("busson",      False)
        teklif["alanlar"]       = mekan.get("alanlar", [])
        teklif["notlar"]        = mekan.get("notlar",  [])

    elif mekan_id == "boho_bosphorus":
        kisi = int(data.get("kisi_sayi", 15))
        teklif["kisi_sayi"]         = kisi
        teklif["mekan_bedeli"]      = float(data.get("mekan_bedeli", 2800))
        teklif["finger_food"]       = data.get("finger_food", False)
        teklif["finger_food_birim"] = float(data.get("finger_food_birim", 45))
        teklif["icki_paketi"]       = data.get("icki_paketi", False)
        teklif["icki_birim"]        = float(data.get("icki_birim", 30))
        teklif["ses_paketi"]        = data.get("ses_paketi", False)
        teklif["ses_bedeli"]        = float(data.get("ses_bedeli", 300))

    pdf_bytes = run_pdf(mekan_id, teklif)

    arsiv = load_arsiv()
    arsiv.insert(0, {
        "tarih":    datetime.now().strftime("%d.%m.%Y %H:%M"),
        "musteri":  teklif["musteri_adi"],
        "firma":    teklif["firma"],
        "mekan":    mekan.get("ad", mekan_id),
        "etkinlik": teklif["etkinlik_turu"],
        "kisi":     teklif["kisi"],
    })
    save_arsiv(arsiv[:200])

    filename = f"Sanamekan_Teklif_{teklif['musteri_adi'].replace(' ','_')}_{mekan_id}.pdf"
    return send_file(io.BytesIO(pdf_bytes), mimetype="application/pdf",
                     as_attachment=True, download_name=filename)

if __name__ == "__main__":
    app.run(debug=True, port=5000)
