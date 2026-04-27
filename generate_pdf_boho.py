"""
Sanamekan PDF Üretici — Boho Bosphorus
app.py tarafından çağrılır.
"""

import io, os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_RIGHT, TA_CENTER

_DIR = os.path.dirname(os.path.abspath(__file__))

# ── FONTLAR ───────────────────────────────────────────────────────────────────
FONT_BODY, FONT_BOLD, FONT_ITALIC = "Helvetica", "Helvetica-Bold", "Helvetica-Oblique"

font_dir    = os.path.join(_DIR, "fonts")
body_path   = os.path.join(font_dir, "DejaVuSans.ttf")
bold_path   = os.path.join(font_dir, "DejaVuSans-Bold.ttf")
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
        ("TOPPADDING",     (0,0), (-1,-1), 4),
        ("BOTTOMPADDING",  (0,0), (-1,-1), 4),
        ("LEFTPADDING",    (0,0), (-1,-1), 6),
        ("RIGHTPADDING",   (0,0), (-1,-1), 6),
        ("VALIGN",         (0,0), (-1,-1), "MIDDLE"),
    ]))
    return t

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

    # ── MEKAN TANITIMI ────────────────────────────────────────────────────────
    story += section("Mekan Hakkında")
    story.append(Paragraph(teklif.get("tanitim", ""),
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
    story.append(info_table([
        ("Müşteri",     teklif.get("firma", "")),
        ("Etkinlik",    teklif.get("etkinlik_turu", "")),
        ("Mekan",       "Boho Bosphorus — Boğaz Kenarı Yalı"),
        ("Tarih",       teklif.get("tarih", "")),
        ("Saat",        teklif.get("saat", "")),
        ("Kişi Sayısı", teklif.get("kisi", "")),
    ]))
    story.append(Spacer(1, 4*mm))

    # ── FİYATLANDIRMA ────────────────────────────────────────────────────────
    story += section("Fiyatlandırma")

    kisi         = int(teklif.get("kisi_sayi", 15))
    mekan_bedeli = float(teklif.get("mekan_bedeli", 2800))
    ff_birim     = float(teklif.get("finger_food_birim", 45))
    icki_birim   = float(teklif.get("icki_birim", 30))
    ses_bedel    = float(teklif.get("ses_bedeli", 300)) if teklif.get("ses_paketi") else 0

    ff_toplam    = ff_birim * kisi if teklif.get("finger_food") else 0
    icki_toplam  = icki_birim * kisi if teklif.get("icki_paketi") else 0
    ara_toplam   = mekan_bedeli + ff_toplam + icki_toplam + ses_bedel
    servis       = ara_toplam * 0.10
    genel_toplam = ara_toplam + servis

    th_s  = S("th",  fontName=FONT_BOLD, fontSize=8, textColor=WHITE, leading=11)
    th_rs = S("thr", fontName=FONT_BOLD, fontSize=8, textColor=WHITE, leading=11, alignment=TA_RIGHT)
    td_bs = S("tdb", fontName=FONT_BOLD, fontSize=8.5)
    td_s  = S("td2", fontSize=8.5)
    td_rs = S("tdr", fontName=FONT_BOLD, fontSize=8.5, alignment=TA_RIGHT)

    fiyat_rows = [
        [Paragraph("HİZMET KALEMİ", th_s),
         Paragraph("AÇIKLAMA", th_s),
         Paragraph("TUTAR", th_rs)],
        [Paragraph("Mekan Kiralama Bedeli", td_bs),
         Paragraph("Tüm gün kullanım (kurulum dahil)", td_s),
         Paragraph(f"{mekan_bedeli:,.0f} €".replace(",", "."), td_rs)],
    ]

    if teklif.get("finger_food"):
        fiyat_rows.append([
            Paragraph("Finger Food Standart I", td_bs),
            Paragraph(f"{kisi} kişi × {ff_birim:.0f} €", td_s),
            Paragraph(f"{ff_toplam:,.0f} €".replace(",", "."), td_rs),
        ])
    if teklif.get("icki_paketi"):
        fiyat_rows.append([
            Paragraph("Alkolsüz İçecek Paketi", td_bs),
            Paragraph(f"{kisi} kişi × {icki_birim:.0f} €", td_s),
            Paragraph(f"{icki_toplam:,.0f} €".replace(",", "."), td_rs),
        ])
    if teklif.get("ses_paketi"):
        fiyat_rows.append([
            Paragraph("Ses Sistemi & Projeksiyon", td_bs),
            Paragraph("Sabit paket bedeli", td_s),
            Paragraph(f"{ses_bedel:,.0f} €".replace(",", "."), td_rs),
        ])

    fiyat_rows += [
        [Paragraph("Ara Toplam",         td_bs), Paragraph("", td_s),
         Paragraph(f"{ara_toplam:,.1f} €".replace(",", "."), td_rs)],
        [Paragraph("Servis Ücreti (%10)", td_bs), Paragraph("", td_s),
         Paragraph(f"{servis:,.1f} €".replace(",", "."),    td_rs)],
    ]

    ft = Table(fiyat_rows, colWidths=[CW*0.35, CW*0.38, CW*0.27])
    ft.setStyle(TableStyle([
        ("BACKGROUND",    (0,0),  (-1,0),  DARK),
        ("ROWBACKGROUNDS",(0,1),  (-1,-3), [WHITE, CREAM]),
        ("BACKGROUND",    (0,-2), (-1,-2), CREAM),
        ("BACKGROUND",    (0,-1), (-1,-1), colors.HexColor("#f0e8de")),
        ("TOPPADDING",    (0,0),  (-1,-1), 5),
        ("BOTTOMPADDING", (0,0),  (-1,-1), 5),
        ("LEFTPADDING",   (0,0),  (-1,-1), 7),
        ("RIGHTPADDING",  (0,0),  (-1,-1), 7),
        ("VALIGN",        (0,0),  (-1,-1), "MIDDLE"),
        ("LINEBELOW",     (0,0),  (-1,-1), 0.4, RULE),
        ("LINEABOVE",     (0,-2), (-1,-2), 1,   ORANGE),
    ]))
    story.append(ft)

    gt = Table([[
        Paragraph("GENEL TOPLAM  (KDV Hariç)",
                  S("gtl", fontName=FONT_BOLD, fontSize=11, textColor=DARK)),
        Paragraph(f"{genel_toplam:,.1f} € + KDV".replace(",", "."),
                  S("gtr", fontName=FONT_BOLD, fontSize=13, textColor=DARK, alignment=TA_RIGHT)),
    ]], colWidths=[CW*0.6, CW*0.4])
    gt.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,-1), CREAM),
        ("TOPPADDING",    (0,0), (-1,-1), 8),
        ("BOTTOMPADDING", (0,0), (-1,-1), 8),
        ("LEFTPADDING",   (0,0), (-1,-1), 8),
        ("RIGHTPADDING",  (0,0), (-1,-1), 8),
        ("LINEABOVE",     (0,0), (-1,0),  2, ORANGE),
        ("LINEBELOW",     (0,0), (-1,0),  2, ORANGE),
        ("VALIGN",        (0,0), (-1,-1), "MIDDLE"),
    ]))
    story.append(Spacer(1, 1*mm))
    story.append(gt)
    story.append(Spacer(1, 4*mm))

    # ── MENÜ İÇERİKLERİ ──────────────────────────────────────────────────────
    if teklif.get("finger_food") or teklif.get("icki_paketi"):
        story += section("Menü İçerikleri")

        if teklif.get("finger_food"):
            ff_data = teklif.get("finger_food_data", {})
            kategoriler = [
                ("Soğuklar", ff_data.get("soguklar", [])),
                ("Sıcaklar", ff_data.get("sicaklar", [])),
                ("Tatlılar", ff_data.get("tatlilar", [])),
            ]
            menu_block = []
            mhdr = Table([[
                Paragraph("Finger Food Standart I",
                          S("mno", fontName=FONT_BOLD, fontSize=11, textColor=ORANGE)),
                Paragraph(f"{ff_birim:.0f} € / kişi",
                          S("mpr", fontName=FONT_BOLD, fontSize=11,
                            textColor=DARK, alignment=TA_RIGHT)),
            ]], colWidths=[CW*0.6, CW*0.4])
            mhdr.setStyle(TableStyle([
                ("BACKGROUND",    (0,0), (-1,-1), CREAM),
                ("TOPPADDING",    (0,0), (-1,-1), 5),
                ("BOTTOMPADDING", (0,0), (-1,-1), 5),
                ("LEFTPADDING",   (0,0), (-1,-1), 8),
                ("RIGHTPADDING",  (0,0), (-1,-1), 8),
                ("LINEABOVE",     (0,0), (-1,0),  0.8, ORANGE),
                ("VALIGN",        (0,0), (-1,-1), "MIDDLE"),
            ]))
            menu_block.append(mhdr)
            for kat_adi, items in kategoriler:
                if not items:
                    continue
                kt = Table([[
                    Paragraph(kat_adi, S("kl", fontName=FONT_BOLD, fontSize=8.5)),
                    Paragraph(" · ".join(items), S("kd", fontSize=8.5, textColor=MID)),
                ]], colWidths=[22*mm, CW - 22*mm])
                kt.setStyle(TableStyle([
                    ("TOPPADDING",    (0,0), (-1,-1), 4),
                    ("BOTTOMPADDING", (0,0), (-1,-1), 4),
                    ("LEFTPADDING",   (0,0), (-1,-1), 8),
                    ("RIGHTPADDING",  (0,0), (-1,-1), 8),
                    ("VALIGN",        (0,0), (-1,-1), "TOP"),
                    ("LINEBELOW",     (0,0), (-1,-1), 0.3, RULE),
                ]))
                menu_block.append(kt)
            story.append(KeepTogether(menu_block))
            story.append(Spacer(1, 3*mm))

        if teklif.get("icki_paketi"):
            icki_items = teklif.get("icki_paketi_data", [])
            ihdr = Table([[
                Paragraph("Alkolsüz İçecek Paketi",
                          S("ino", fontName=FONT_BOLD, fontSize=11, textColor=ORANGE)),
                Paragraph(f"{icki_birim:.0f} € / kişi",
                          S("ipr", fontName=FONT_BOLD, fontSize=11,
                            textColor=DARK, alignment=TA_RIGHT)),
            ]], colWidths=[CW*0.6, CW*0.4])
            ihdr.setStyle(TableStyle([
                ("BACKGROUND",    (0,0), (-1,-1), CREAM),
                ("TOPPADDING",    (0,0), (-1,-1), 5),
                ("BOTTOMPADDING", (0,0), (-1,-1), 5),
                ("LEFTPADDING",   (0,0), (-1,-1), 8),
                ("RIGHTPADDING",  (0,0), (-1,-1), 8),
                ("LINEABOVE",     (0,0), (-1,0),  0.8, ORANGE),
                ("VALIGN",        (0,0), (-1,-1), "MIDDLE"),
            ]))
            ikt = Table([[
                Paragraph("İçecekler", S("kl2", fontName=FONT_BOLD, fontSize=8.5)),
                Paragraph(" · ".join(icki_items), S("kd2", fontSize=8.5, textColor=MID)),
            ]], colWidths=[22*mm, CW - 22*mm])
            ikt.setStyle(TableStyle([
                ("TOPPADDING",    (0,0), (-1,-1), 4),
                ("BOTTOMPADDING", (0,0), (-1,-1), 4),
                ("LEFTPADDING",   (0,0), (-1,-1), 8),
                ("RIGHTPADDING",  (0,0), (-1,-1), 8),
                ("VALIGN",        (0,0), (-1,-1), "TOP"),
                ("LINEBELOW",     (0,0), (-1,-1), 0.3, RULE),
            ]))
            story.append(KeepTogether([ihdr, ikt]))
            story.append(Spacer(1, 4*mm))

    # ── ŞARTLAR VE KOŞULLAR ───────────────────────────────────────────────────
    sartlar = teklif.get("sartlar", [])
    if sartlar:
        story += section("Şartlar ve Koşullar")
        for s in sartlar:
            story.append(Paragraph(f"◆  {s}",
                S("bul", fontSize=8.5, textColor=MID, leading=13,
                  leftIndent=10, firstLineIndent=-10, spaceAfter=2*mm)))
        story.append(Spacer(1, 4*mm))

    # ── EK NOT ───────────────────────────────────────────────────────────────
    if teklif.get("ek_not", "").strip():
        story += section("Özel Not")
        story.append(Paragraph(teklif["ek_not"],
                               S("en", fontSize=9, textColor=MID, leading=14)))
        story.append(Spacer(1, 4*mm))

    # ── FOOTER ───────────────────────────────────────────────────────────────
    story.append(hr(RULE, 0.5, 2, 2))
    story.append(Paragraph(
        "Teklifimiz 1 hafta süre ile geçerlidir.  ·  "
        "Fiyatlara KDV dahil değildir.  ·  "
        "Döviz tekliflerinde ödeme günü TCMB gösterge kuru esas alınır.",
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
    return buf.getvalue()
