"""
Sanamekan PDF Üretici — Sait Halim Paşa Yalısı
app.py tarafından çağrılır.
"""

import io, tempfile, os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, Image as RLImage
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_RIGHT, TA_CENTER
from PIL import Image as PILImage

_DIR = os.path.dirname(os.path.abspath(__file__))

# ── FONTLAR ───────────────────────────────────────────────────────────────────
FONT_BODY, FONT_BOLD, FONT_ITALIC = "Helvetica", "Helvetica-Bold", "Helvetica-Oblique"

font_dir   = os.path.join(_DIR, "fonts")
body_path  = os.path.join(font_dir, "DejaVuSans.ttf")
bold_path  = os.path.join(font_dir, "DejaVuSans-Bold.ttf")
italic_path = os.path.join(font_dir, "DejaVuSans-Oblique.ttf")

try:
    if os.path.exists(body_path):
        pdfmetrics.registerFont(TTFont("Body",   body_path))
        pdfmetrics.registerFont(TTFont("Bold",   bold_path))
        pdfmetrics.registerFont(TTFont("Italic", italic_path))
        FONT_BODY, FONT_BOLD, FONT_ITALIC = "Body", "Bold", "Italic"
except Exception:
    pass

# ── RENKLER ───────────────────────────────────────────────────────────────────
ORANGE = colors.HexColor("#f47e43")
DARK   = colors.HexColor("#1a1a1a")
MID    = colors.HexColor("#555555")
LIGHT  = colors.HexColor("#888888")
CREAM  = colors.HexColor("#f5efe6")
RULE   = colors.HexColor("#e0dbd4")
WHITE  = colors.white

W, H   = A4
MARGIN = 18 * mm
CW     = W - 2 * MARGIN

# ── YARDIMCI ──────────────────────────────────────────────────────────────────
def S(name, **kw):
    base = dict(fontName=FONT_BODY, fontSize=9, textColor=DARK, leading=13)
    base.update(kw)
    return ParagraphStyle(name, **base)

def hr(color=RULE, thick=0.5, before=1, after=3):
    return HRFlowable(width="100%", thickness=thick, color=color,
                      spaceBefore=before*mm, spaceAfter=after*mm)

def section(title):
    return [
        Paragraph(title.upper(),
                  S("sec", fontName=FONT_BOLD, fontSize=9, textColor=ORANGE,
                    spaceBefore=5*mm, spaceAfter=1*mm)),
        HRFlowable(width="100%", thickness=1, color=ORANGE,
                   spaceBefore=0, spaceAfter=3*mm),
    ]

def info_table(rows):
    data = [
        [Paragraph(k, S("lbl", fontName=FONT_BOLD, fontSize=8.5)),
         Paragraph(v, S("val", fontSize=8.5))]
        for k, v in rows
    ]
    t = Table(data, colWidths=[52*mm, CW - 52*mm])
    t.setStyle(TableStyle([
        ("ROWBACKGROUNDS", (0,0), (-1,-1), [WHITE, CREAM]),
        ("TOPPADDING",    (0,0), (-1,-1), 4),
        ("BOTTOMPADDING", (0,0), (-1,-1), 4),
        ("LEFTPADDING",   (0,0), (-1,-1), 6),
        ("RIGHTPADDING",  (0,0), (-1,-1), 6),
        ("VALIGN",        (0,0), (-1,-1), "MIDDLE"),
    ]))
    return t

def photo_to_temp(photo_bytes, idx):
    img = PILImage.open(io.BytesIO(photo_bytes)).convert("RGB")
    img.thumbnail((1200, 800), PILImage.LANCZOS)
    path = os.path.join(tempfile.gettempdir(), f"sana_shpy_{idx}.jpg")
    img.save(path, "JPEG", quality=85)
    return path

# ── ANA FONKSİYON ─────────────────────────────────────────────────────────────
def build_pdf(teklif: dict) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=14*mm, bottomMargin=18*mm)
    story = []

    # ── HEADER ────────────────────────────────────────────────────────────────
    hdr = Table([[
        Paragraph("Mekan Kiralama Teklifi",
                  S("h1", fontName=FONT_BOLD, fontSize=18, textColor=ORANGE, leading=22)),
        Paragraph("SANAMEKAN",
                  S("logo", fontName=FONT_BOLD, fontSize=20, textColor=ORANGE,
                    leading=24, alignment=TA_RIGHT)),
    ]], colWidths=[CW*0.6, CW*0.4])
    hdr.setStyle(TableStyle([
        ("VALIGN",        (0,0), (-1,-1), "BOTTOM"),
        ("TOPPADDING",    (0,0), (-1,-1), 0),
        ("BOTTOMPADDING", (0,0), (-1,-1), 0),
    ]))
    story.append(hdr)
    story.append(Paragraph(
        f"Sayın {teklif['musteri_adi']}  ·  {teklif['firma']}  ·  {teklif['teklif_tarihi']}",
        S("meta", fontSize=9, textColor=MID)
    ))
    story.append(hr(ORANGE, 1.5, 2, 4))

    # ── FOTOĞRAFLAR ───────────────────────────────────────────────────────────
    photos = teklif.get("photos", [])
    temp_paths = []
    for i, pb in enumerate(photos[:2]):
        try:
            temp_paths.append(photo_to_temp(pb, i))
        except Exception:
            pass

    img_w = (CW - 4*mm) / 2
    img_h = img_w * (2/3)

    if len(temp_paths) >= 2:
        photo_row = [RLImage(temp_paths[0], width=img_w, height=img_h),
                     RLImage(temp_paths[1], width=img_w, height=img_h)]
    elif len(temp_paths) == 1:
        photo_row = [RLImage(temp_paths[0], width=img_w, height=img_h), ""]
    else:
        photo_row = None

    if photo_row:
        pt = Table([photo_row], colWidths=[img_w, img_w])
        pt.setStyle(TableStyle([
            ("LEFTPADDING",   (0,0), (-1,-1), 0),
            ("RIGHTPADDING",  (0,0), (-1,-1), 0),
            ("LEFTPADDING",   (1,0), (1,0),   4),
            ("TOPPADDING",    (0,0), (-1,-1), 0),
            ("BOTTOMPADDING", (0,0), (-1,-1), 0),
        ]))
        story.append(pt)
        story.append(Paragraph(
            f"{teklif['mekan_ad']}  ·  İstanbul",
            S("cap", fontName=FONT_ITALIC, fontSize=7.5,
              textColor=LIGHT, alignment=TA_CENTER, spaceAfter=2*mm)
        ))

    # ── MEKAN TANITIMI ────────────────────────────────────────────────────────
    story += section("Mekan Hakkında")
    story.append(Paragraph(teklif["tanitim"],
                           S("intro", fontSize=9, textColor=MID, leading=15, spaceAfter=3*mm)))
    fotlink = teklif.get("fotograf_link", "")
    if fotlink:
        story.append(Paragraph(
            f'Mekan Detaylı Fotoğraflar: <link href="{fotlink}">{fotlink}</link>',
            S("link", fontSize=8.5, textColor=colors.HexColor("#1a56db"))
        ))
    story.append(Spacer(1, 3*mm))

    # ── ETKİNLİK BİLGİLERİ ───────────────────────────────────────────────────
    story += section("Etkinlik Bilgileri")
    alan = teklif.get("alan", "")
    mekan_display = f"{teklif['mekan_ad']}{' — ' + alan if alan else ''}"
    story.append(info_table([
        ("Müşteri",     teklif["firma"]),
        ("Etkinlik",    teklif["etkinlik_turu"]),
        ("Mekan",       mekan_display),
        ("Adres",       teklif["adres"]),
        ("Tarih",       teklif["tarih"]),
        ("Saat",        teklif["saat"]),
        ("Kişi Sayısı", teklif["kisi"]),
    ]))
    story.append(Spacer(1, 4*mm))

    # ── ALAN SEÇENEKLERİ ─────────────────────────────────────────────────────
    story += section("Alan Seçenekleri ve Garanti Kişi Sayıları")
    th = S("th",  fontName=FONT_BOLD, fontSize=8, textColor=WHITE, leading=11)
    thc = S("thc", fontName=FONT_BOLD, fontSize=8, textColor=WHITE, leading=11, alignment=TA_CENTER)
    alan_rows = [[Paragraph("ALAN", th),
                  Paragraph("HAFTA SONU", thc),
                  Paragraph("PAZARTESİ–PERŞEMBE", thc)]]
    for a in teklif.get("alanlar", []):
        alan_rows.append([
            Paragraph(a["ad"],          S("tdb", fontName=FONT_BOLD, fontSize=8.5)),
            Paragraph(a["hafta_sonu"],  S("tdc", fontSize=8.5, alignment=TA_CENTER)),
            Paragraph(a["hafta_ici"],   S("tdc", fontSize=8.5, alignment=TA_CENTER)),
        ])
    at = Table(alan_rows, colWidths=[CW*0.40, CW*0.30, CW*0.30])
    at.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,0),  DARK),
        ("ROWBACKGROUNDS",(0,1), (-1,-1), [WHITE, CREAM]),
        ("TOPPADDING",    (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("LEFTPADDING",   (0,0), (-1,-1), 8),
        ("RIGHTPADDING",  (0,0), (-1,-1), 8),
        ("VALIGN",        (0,0), (-1,-1), "MIDDLE"),
        ("LINEBELOW",     (0,0), (-1,-1), 0.4, RULE),
    ]))
    story.append(at)
    story.append(Spacer(1, 4*mm))

    # ── FİYATLANDIRMA ────────────────────────────────────────────────────────
    story += section("Fiyatlandırma")
    th_s  = S("th",  fontName=FONT_BOLD, fontSize=8, textColor=WHITE, leading=11)
    th_rs = S("thr", fontName=FONT_BOLD, fontSize=8, textColor=WHITE, leading=11, alignment=TA_RIGHT)
    td_s  = S("td",  fontSize=8.5)
    td_bs = S("tdb", fontName=FONT_BOLD, fontSize=8.5)
    td_rs = S("tdr", fontSize=8.5, alignment=TA_RIGHT, fontName=FONT_BOLD)

    fiyat_data = [
        [Paragraph("HİZMET KALEMİ", th_s),
         Paragraph("AÇIKLAMA", th_s),
         Paragraph("FİYAT", th_rs)],
        [Paragraph("Kişi Başı Paket", td_bs),
         Paragraph("4 bölüm akşam yemeği + 5 saat limitsiz içki + tüm servis dahil", td_s),
         Paragraph(teklif.get("paket_fiyati", "9.800 TL + KDV"), td_rs)],
        [Paragraph("Masa Düzenlemeleri", td_bs),
         Paragraph("Masa örtüleri, kumaş peçeteler, porselen yemek takımları, karşılama masası, sandalyeler, kokteyl bistrolar", td_s),
         Paragraph("Dahil", td_rs)],
        [Paragraph("Vestiyer", td_bs),
         Paragraph("Tüm etkinlik boyunca", td_s),
         Paragraph("Ücretsiz", td_rs)],
    ]

    opsiyon_fiyat = {o["ad"]: o["fiyat"] for o in teklif.get("opsiyonlar", [])}

    if teklif.get("truss"):
        fiyat_data.append([
            Paragraph("Truss Sistemi", td_bs),
            Paragraph("4 bacaklı truss, talebe göre", td_s),
            Paragraph(opsiyon_fiyat.get("Truss Sistemi", "85.000 TL + %20 KDV"), td_rs),
        ])
    if teklif.get("vale"):
        fiyat_data.append([
            Paragraph("Vale", td_bs),
            Paragraph("Araç başı", td_s),
            Paragraph(opsiyon_fiyat.get("Vale", "500 TL / araç + %20 KDV"), td_rs),
        ])
    if teklif.get("after_party"):
        f1 = opsiyon_fiyat.get("After Party (100 kişiye kadar)", "225.000 TL + %20 KDV")
        f2 = opsiyon_fiyat.get("After Party (100+ kişi, kişi başı)", "2.250 TL + %20 KDV")
        fiyat_data.append([
            Paragraph("After Party", td_bs),
            Paragraph("00:00–02:00 · 100 kişiye kadar sabit / üzeri kişi başı", td_s),
            Paragraph(f"{f1}\nveya {f2}", td_rs),
        ])
    if teklif.get("busson"):
        fiyat_data.append([
            Paragraph("Buşon Ücreti", td_bs),
            Paragraph("Tekel bandrollü yabancı içki getirilmesi halinde şişe başına", td_s),
            Paragraph(opsiyon_fiyat.get("Buşon Ücreti", "500 TL / şişe + KDV"), td_rs),
        ])

    ft = Table(fiyat_data, colWidths=[CW*0.28, CW*0.50, CW*0.22], repeatRows=1)
    ft.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,0),  DARK),
        ("ROWBACKGROUNDS",(0,1), (-1,-1), [WHITE, CREAM]),
        ("TOPPADDING",    (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("LEFTPADDING",   (0,0), (-1,-1), 7),
        ("RIGHTPADDING",  (0,0), (-1,-1), 7),
        ("VALIGN",        (0,0), (-1,-1), "MIDDLE"),
        ("LINEBELOW",     (0,0), (-1,-1), 0.4, RULE),
    ]))
    story.append(ft)
    story.append(Spacer(1, 4*mm))

    # ── DAVET AKIŞI & SERVİS ─────────────────────────────────────────────────
    story += section("Davet Akışı ve Servis Kapsamı")
    saat_kokteyl = teklif.get("saat_kokteyl", "19:00–20:00")
    saat_yemek   = teklif.get("saat_yemek",   "20:00–23:59")
    alan_display = alan if alan else teklif.get("mekan_ad", "")

    akis_rows = [
        [Paragraph("BÖLÜM",    S("th", fontName=FONT_BOLD, fontSize=8, textColor=WHITE, leading=11)),
         Paragraph("SAAT / ALAN", S("th", fontName=FONT_BOLD, fontSize=8, textColor=WHITE, leading=11)),
         Paragraph("KAPSAM",   S("th", fontName=FONT_BOLD, fontSize=8, textColor=WHITE, leading=11))],
        [Paragraph("Karşılama Kokteyli", S("tdb2", fontName=FONT_BOLD, fontSize=8.5)),
         Paragraph(f"{saat_kokteyl}\nHarem Giriş", S("td2", fontSize=8.5)),
         Paragraph("Limonlu bademli peynir topları, pancar cipsi, bamya turşusu, erik/domates turşusu, çıtır grisini", S("td2", fontSize=8.5))],
        [Paragraph("Akşam Yemeği", S("tdb2", fontName=FONT_BOLD, fontSize=8.5)),
         Paragraph(f"{saat_yemek}\n{alan_display}", S("td2", fontSize=8.5)),
         Paragraph("4 kurs: soğuk başlangıç, ara sıcak, ana yemek, tatlı — Executive Şef tarafından hazırlanır", S("td2", fontSize=8.5))],
        [Paragraph("İçecek Servisi", S("tdb2", fontName=FONT_BOLD, fontSize=8.5)),
         Paragraph("5 saat boyunca\n(tüm etkinlik)", S("td2", fontSize=8.5)),
         Paragraph("Limitsiz yerli içki: Doluca Kav Boğazkere–Öküzgözü, Kav Narince, Verano Blush, Yeni Rakı, Efe Gold, Smirnoff Votka, Gordon's Cin, Efes Bira + Coca-Cola ve Cappy meşrubat", S("td2", fontSize=8.5))],
    ]
    if teklif.get("after_party"):
        akis_rows.append([
            Paragraph("After Party", S("tdb2", fontName=FONT_BOLD, fontSize=8.5)),
            Paragraph("00:00–02:00\nYalı Binası", S("td2", fontSize=8.5)),
            Paragraph("Limitsiz yerli içki, mini hamburger ve çorba ikramı", S("td2", fontSize=8.5)),
        ])

    kt = Table(akis_rows, colWidths=[CW*0.22, CW*0.22, CW*0.56], repeatRows=1)
    kt.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,0),  DARK),
        ("ROWBACKGROUNDS",(0,1), (-1,-1), [WHITE, CREAM]),
        ("TOPPADDING",    (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("LEFTPADDING",   (0,0), (-1,-1), 7),
        ("RIGHTPADDING",  (0,0), (-1,-1), 7),
        ("VALIGN",        (0,0), (-1,-1), "TOP"),
        ("LINEBELOW",     (0,0), (-1,-1), 0.4, RULE),
    ]))
    story.append(kt)
    story.append(Spacer(1, 3*mm))

    # ── ÖZEL KOŞULLAR ────────────────────────────────────────────────────────
    notlar = teklif.get("notlar", [])
    ek_not = teklif.get("ek_not", "").strip()
    if notlar or ek_not:
        story += section("Özel Koşullar")
        for n in notlar:
            story.append(Paragraph(f"◆  {n}",
                S("bul", fontSize=8.5, textColor=MID, leading=13,
                  leftIndent=10, firstLineIndent=-10, spaceAfter=2*mm)))
        if ek_not:
            story.append(Paragraph(ek_not,
                S("en", fontSize=9, textColor=MID, leading=14)))
        story.append(Spacer(1, 4*mm))

    # ── FOOTER ───────────────────────────────────────────────────────────────
    story.append(hr(RULE, 0.5, 2, 2))
    story.append(Paragraph(
        "Fiyat teklifi 7 gün ve maksimum 5 saat sürecek organizasyonlar için geçerlidir.  ·  "
        "Fiyatlara KDV dahil değildir.  ·  "
        "Döviz tekliflerinde ödeme günü TCMB gösterge kuru esas alınır.  ·  "
        "Teklifimiz 7 gün süre ile geçerlidir.",
        S("note", fontName=FONT_ITALIC, fontSize=7.5, textColor=LIGHT,
          alignment=TA_CENTER, leading=11)
    ))
    story.append(Spacer(1, 3*mm))
    story.append(hr(ORANGE, 1, 1, 2))
    story.append(Paragraph(
        "Sanamekan Organizasyon Danışmanlık ve Ticaret A.Ş.  ·  Acente Belge No: 18178",
        S("foot", fontName=FONT_BOLD, fontSize=7.5, textColor=DARK, alignment=TA_CENTER)
    ))

    doc.build(story)

    for p in temp_paths:
        try: os.remove(p)
        except: pass

    return buf.getvalue()
