"""
Sanamekan PDF Üretici
app.py tarafından çağrılır.
"""

import io, tempfile, os
from reportlab.lib.pagesizes import A4

_DIR = os.path.dirname(os.path.abspath(__file__))
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, Image as RLImage, KeepTogether
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER
from PIL import Image as PILImage

# ── FONTLAR ──────────────────────────────────────────────────────────────────
# Render üzerinde çalışması için kesinleştirilmiş font yolu
FONT_BODY, FONT_BOLD, FONT_ITALIC = "Helvetica", "Helvetica-Bold", "Helvetica-Oblique"

# Proje klasöründeki fonts klasörünün tam yolunu bulalım
font_dir = os.path.join(_DIR, "fonts")

# Font dosyalarımızın tam isimleri (Klasöründeki isimlerle birebir aynı olmalı)
body_path = os.path.join(font_dir, "DejaVuSans.ttf")
bold_path = os.path.join(font_dir, "DejaVuSans-Bold.ttf")
italic_path = os.path.join(font_dir, "DejaVuSans-Oblique.ttf")

# Fontları sisteme zorla tanıtıyoruz
try:
    if os.path.exists(body_path):
        pdfmetrics.registerFont(TTFont("Body", body_path))
        pdfmetrics.registerFont(TTFont("Bold", bold_path))
        pdfmetrics.registerFont(TTFont("Italic", italic_path))
        FONT_BODY, FONT_BOLD, FONT_ITALIC = "Body", "Bold", "Italic"
        print("Fontlar basariyla yüklendi!")
    else:
        print(f"HATA: Font dosyasi bulunamadi! Aranan yol: {body_path}")
except Exception as e:
    print(f"Font yuklenirken hata olustu: {e}")

# ─────────────────────────────────────────────────────────────────────────────
# ── RENKLER ──────────────────────────────────────────────────────────────────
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

# ── YARDIMCI ─────────────────────────────────────────────────────────────────
def S(name, **kw):
    """Stil fabrikası"""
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
    t = Table(data, colWidths=[50*mm, CW - 50*mm])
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
    """Bytes'ı geçici dosyaya yaz, yolu döndür"""
    img = PILImage.open(io.BytesIO(photo_bytes)).convert("RGB")
    img.thumbnail((1200, 800), PILImage.LANCZOS)
    path = os.path.join(tempfile.gettempdir(), f"sana_photo_{idx}.jpg")
    img.save(path, "JPEG", quality=85)
    return path

# ── ANA FONKSİYON ────────────────────────────────────────────────────────────
def build_pdf(teklif: dict) -> bytes:
    """
    teklif dict'ini alır, PDF bytes döndürür.
    """
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=14*mm, bottomMargin=18*mm)

    story = []

    # ── HEADER ────────────────────────────────────────────────────────────────
    hdr = Table([
        [Paragraph("Mekan Kiralama Teklifi",
                   S("h1", fontName=FONT_BOLD, fontSize=18,
                     textColor=ORANGE, leading=22)),
         Paragraph("SANAMEKAN",
                   S("logo", fontName=FONT_BOLD, fontSize=20,
                     textColor=ORANGE, leading=24, alignment=TA_RIGHT))]
    ], colWidths=[CW*0.6, CW*0.4])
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
    if photos:
        for i, pb in enumerate(photos[:2]):
            try:
                temp_paths.append(photo_to_temp(pb, i))
            except:
                pass

    img_w = (CW - 4*mm) / 2
    img_h = img_w * (2/3)

    if len(temp_paths) >= 2:
        photo_row = [
            RLImage(temp_paths[0], width=img_w, height=img_h),
            RLImage(temp_paths[1], width=img_w, height=img_h),
        ]
    elif len(temp_paths) == 1:
        photo_row = [RLImage(temp_paths[0], width=img_w, height=img_h), ""]
    else:
        photo_row = None

    if photo_row:
        pt = Table([photo_row], colWidths=[img_w, img_w])
        pt.setStyle(TableStyle([
            ("LEFTPADDING",  (0,0), (-1,-1), 0),
            ("RIGHTPADDING", (0,0), (-1,-1), 0),
            ("LEFTPADDING",  (1,0), (1,0),   4),
            ("TOPPADDING",   (0,0), (-1,-1), 0),
            ("BOTTOMPADDING",(0,0), (-1,-1), 0),
        ]))
        story.append(pt)
        story.append(Paragraph(
            f"{teklif['mekan']}  ·  İstanbul",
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

    # ── ETKİNLİK BİLGİLERİ ──────────────────────────────────────────────────
    story += section("Etkinlik Bilgileri")
    story.append(info_table([
        ("Müşteri",       teklif["firma"]),
        ("Etkinlik",      teklif["etkinlik_turu"]),
        ("Mekan / Salon", teklif["mekan"]),
        ("Tarih",         teklif["tarih"]),
        ("Saat",          teklif["saat"]),
        ("Kişi Sayısı",   teklif["kisi"]),
    ]))
    story.append(Spacer(1, 4*mm))

    # ── FİYATLANDIRMA ────────────────────────────────────────────────────────
    story += section("Fiyatlandırma")

    th_s  = S("th",  fontName=FONT_BOLD, fontSize=8, textColor=WHITE, leading=11)
    th_rs = S("thr", fontName=FONT_BOLD, fontSize=8, textColor=WHITE, leading=11, alignment=TA_RIGHT)
    td_s  = S("td",  fontSize=8.5)
    td_bs = S("tdb", fontName=FONT_BOLD, fontSize=8.5)
    td_rs = S("tdr", fontSize=8.5, alignment=TA_RIGHT, fontName=FONT_BOLD)

    menu = teklif["menu"]

    fiyat_data = [
        [Paragraph("HİZMET KALEMİ", th_s),
         Paragraph("AÇIKLAMA", th_s),
         Paragraph("FİYAT", th_rs)],
        [Paragraph("Alan Kira Bedeli", td_bs),
         Paragraph("400 kişi garantisinde alan kirası alınmaz", td_s),
         Paragraph("Dahil", td_rs)],
        [Paragraph("Karşılama Kokteyli", td_bs),
         Paragraph("2 soğuk + 2 sıcak kanepe, limitsiz içki, kruditeler", td_s),
         Paragraph("Dahil", td_rs)],
        [Paragraph("Gala Yemeği (kişi başı)", td_bs),
         Paragraph(f"{menu['no']} seçimi — 4 kurs", td_s),
         Paragraph(menu["fiyat"], td_rs)],
        [Paragraph("Standart İçki Paketi", td_bs),
         Paragraph("Doluca Şarap, Yeni Rakı, Jameson / Chivas Smoky, Absolut Blue, Malfy Gin, Efes Pilsen", td_s),
         Paragraph("Dahil", td_rs)],
        [Paragraph("Servis Bedeli", td_bs),
         Paragraph("Talep edilmemektedir", td_s),
         Paragraph("Dahil", td_rs)],
    ]

    if teklif.get("premium_icki"):
        fiyat_data.append([
            Paragraph("Premium İçki Paketi", td_bs),
            Paragraph("Sarafin/Egeo Şarap, Chivas Regal, Absolut Elyx, Codigo Blanco Tekila, Miller Bira", td_s),
            Paragraph("+50 € / kişi\n+KDV", td_rs),
        ])

    if teklif.get("busson"):
        fiyat_data.append([
            Paragraph("Buşon Ücreti", td_bs),
            Paragraph("Tekel bandrollü ithal içki getirilmesi halinde şişe başına", td_s),
            Paragraph("25 € / şişe\n+KDV", td_rs),
        ])

    if teklif.get("otopark"):
        fiyat_data.append([
            Paragraph("Otopark / Vale", td_bs),
            Paragraph("Normal araç: 750 TL · Büyük araç: 1.200 TL (faturalıda +KDV)", td_s),
            Paragraph("750 TL /\n1.200 TL", td_rs),
        ])

    col_w = [CW*0.28, CW*0.50, CW*0.22]
    ft = Table(fiyat_data, colWidths=col_w, repeatRows=1)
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
    story.append(Spacer(1, 5*mm))

    # ── MENÜ ─────────────────────────────────────────────────────────────────
    story += section("Seçilen Menü")

    mhdr = Table([
        [Paragraph(menu["no"],
                   S("mno", fontName=FONT_BOLD, fontSize=11, textColor=ORANGE)),
         Paragraph(menu["fiyat"],
                   S("mpr", fontName=FONT_BOLD, fontSize=11,
                     textColor=DARK, alignment=TA_RIGHT))]
    ], colWidths=[CW*0.5, CW*0.5])
    mhdr.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,-1), CREAM),
        ("TOPPADDING",    (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
        ("LEFTPADDING",   (0,0), (-1,-1), 8),
        ("RIGHTPADDING",  (0,0), (-1,-1), 8),
        ("LINEABOVE",     (0,0), (-1,0),  0.8, ORANGE),
        ("VALIGN",        (0,0), (-1,-1), "MIDDLE"),
    ]))

    kurs_data = [
        [Paragraph(k[0], S("kl", fontName=FONT_BOLD, fontSize=8.5)),
         Paragraph(k[1], S("kd", fontSize=8.5, textColor=MID))]
        for k in menu["kurslar"]
    ]
    kt = Table(kurs_data, colWidths=[22*mm, CW-22*mm])
    kt.setStyle(TableStyle([
        ("ROWBACKGROUNDS",(0,0), (-1,-1), [WHITE, colors.HexColor("#fdf9f5")]),
        ("TOPPADDING",    (0,0), (-1,-1), 4),
        ("BOTTOMPADDING", (0,0), (-1,-1), 4),
        ("LEFTPADDING",   (0,0), (-1,-1), 8),
        ("RIGHTPADDING",  (0,0), (-1,-1), 8),
        ("VALIGN",        (0,0), (-1,-1), "TOP"),
        ("LINEBELOW",     (0,0), (-1,-1), 0.3, RULE),
    ]))

    story.append(KeepTogether([mhdr, kt]))
    story.append(Paragraph(
        "* Detaylı menü bilgisi ve nihai menü seçimi ayrıca paylaşılacaktır.",
        S("mn", fontName=FONT_ITALIC, fontSize=7.5, textColor=LIGHT,
          alignment=TA_CENTER, spaceBefore=3*mm)
    ))
    story.append(Spacer(1, 4*mm))

    # ── EK NOT ───────────────────────────────────────────────────────────────
    if teklif.get("ek_not", "").strip():
        story += section("Özel Not")
        story.append(Paragraph(teklif["ek_not"],
                               S("en", fontSize=9, textColor=MID, leading=14)))
        story.append(Spacer(1, 4*mm))

    # ── FOOTER ───────────────────────────────────────────────────────────────
    kosullar = [
        "Rezervasyon yazılı konfirmasyona istinaden mekanın müsaitliğine bağlıdır.",
        "Fiyatlara KDV dahil değildir.",
        "Döviz tekliflerinde ödeme günü TCMB gösterge kuru esas alınır.",
        "Teklifimiz 7 gün süre ile geçerlidir.",
        "Otopark kapasitesi kısıtlı olup ihtiyaç halinde yakın çevredeki otoparklara yönlendirme yapılabilir.",
    ]
    story.append(hr(RULE, 0.5, 2, 2))
    story.append(Paragraph(
        "  ·  ".join(kosullar),
        S("note", fontName=FONT_ITALIC, fontSize=7.5,
          textColor=LIGHT, alignment=TA_CENTER, leading=11)
    ))
    story.append(Spacer(1, 3*mm))
    story.append(hr(ORANGE, 1, 1, 2))
    story.append(Paragraph(
        "Sanamekan Organizasyon Danışmanlık ve Ticaret A.Ş.  ·  Acente Belge No: 18178",
        S("foot", fontName=FONT_BOLD, fontSize=7.5,
          textColor=DARK, alignment=TA_CENTER, leading=11)
    ))

    doc.build(story)

    # Geçici dosyaları temizle
    for p in temp_paths:
        try: os.remove(p)
        except: pass

    return buf.getvalue()
