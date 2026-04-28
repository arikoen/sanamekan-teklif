from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether
)
import os
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_RIGHT, TA_CENTER

_DIR = os.path.dirname(os.path.abspath(__file__))

def _reg(name, filename, fallback):
    p = os.path.join(_DIR, 'fonts', filename)
    if os.path.exists(p):
        pdfmetrics.registerFont(TTFont(name, p))
        return name
    for sp in [f'/usr/share/fonts/truetype/dejavu/{filename}',
               f'/usr/local/share/fonts/dejavu/{filename}']:
        if os.path.exists(sp):
            pdfmetrics.registerFont(TTFont(name, sp))
            return name
    return fallback

BODY   = _reg('Body',   'DejaVuSans.ttf',         'Helvetica')
BOLD   = _reg('Bold',   'DejaVuSans-Bold.ttf',    'Helvetica-Bold')
ITALIC = _reg('Italic', 'DejaVuSans-Oblique.ttf', 'Helvetica-Oblique')

ORANGE = colors.HexColor('#f47e43')
DARK   = colors.HexColor('#1a1a1a')
MID    = colors.HexColor('#555555')
LIGHT  = colors.HexColor('#888888')
CREAM  = colors.HexColor('#f5efe6')
RULE   = colors.HexColor('#e0dbd4')
WHITE  = colors.white

W, H   = A4
MARGIN = 18 * mm
CW     = W - 2 * MARGIN

def S(name, **kw):
    base = dict(fontName=BODY, fontSize=9, textColor=DARK, leading=13)
    base.update(kw)
    return ParagraphStyle(name, **base)

def hr(color=RULE, thick=0.5, before=1, after=3):
    return HRFlowable(width="100%", thickness=thick, color=color,
                      spaceBefore=before*mm, spaceAfter=after*mm)

def section(title):
    return [
        Paragraph(title.upper(), S("sec", fontName=BOLD, fontSize=9,
                  textColor=ORANGE, spaceBefore=5*mm, spaceAfter=1*mm)),
        HRFlowable(width="100%", thickness=1, color=ORANGE,
                   spaceBefore=0, spaceAfter=3*mm),
    ]

def info_table(rows):
    data = [[Paragraph(k, S("lbl", fontName=BOLD, fontSize=8.5)),
             Paragraph(v, S("val", fontSize=8.5))] for k, v in rows]
    t = Table(data, colWidths=[52*mm, CW-52*mm])
    t.setStyle(TableStyle([
        ('ROWBACKGROUNDS', (0,0), (-1,-1), [WHITE, CREAM]),
        ('TOPPADDING',    (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING',   (0,0), (-1,-1), 6),
        ('RIGHTPADDING',  (0,0), (-1,-1), 6),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
    ]))
    return t

def build(teklif: dict, output_path: str):
    doc = SimpleDocTemplate(output_path, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=14*mm, bottomMargin=18*mm)
    story = []

    # ── HEADER ───────────────────────────────────────────────────────────────
    hdr = Table([[
        Paragraph("Mekan Kiralama Teklifi",
                  S("h1", fontName=BOLD, fontSize=18, textColor=ORANGE, leading=22)),
        Paragraph("SANAMEKAN",
                  S("logo", fontName=BOLD, fontSize=20, textColor=ORANGE,
                    leading=24, alignment=TA_RIGHT))
    ]], colWidths=[CW*0.6, CW*0.4])
    hdr.setStyle(TableStyle([
        ('VALIGN',(0,0),(-1,-1),'BOTTOM'),
        ('TOPPADDING',(0,0),(-1,-1),0),
        ('BOTTOMPADDING',(0,0),(-1,-1),0),
    ]))
    story.append(hdr)
    story.append(Paragraph(
        f"Sayın {teklif['musteri_adi']}  ·  {teklif['firma']}  ·  {teklif['teklif_tarihi']}",
        S("meta", fontSize=9, textColor=MID)
    ))
    story.append(hr(ORANGE, 1.5, 2, 4))

    # ── MEKAN TANITIMI ───────────────────────────────────────────────────────
    story += section("Mekan Hakkında")
    story.append(Paragraph(
        "<b>Boho Bosphorus</b> — Boğaz kıyısındaki yalı içerisinde yer alan özel etkinlik alanı. "
        "Açık alan rıhtımında 50 kişiye kadar, iç mekânda 20 kişiye kadar ağırlama kapasitesiyle "
        "özel ve kurumsal etkinlikler için eşsiz bir Boğaz deneyimi sunmaktadır.",
        S("intro", fontSize=9, textColor=MID, leading=15, spaceAfter=3*mm)
    ))
    story.append(Paragraph(
        'Mekan Detaylı Fotoğraflar: '
        '<link href="https://photos.app.goo.gl/7xmegkmi4Lp3ShSb9">'
        'photos.app.goo.gl/7xmegkmi4Lp3ShSb9</link>',
        S("link", fontSize=8.5, textColor=colors.HexColor('#1a56db'))
    ))
    story.append(Spacer(1, 3*mm))

    # ── ETKİNLİK BİLGİLERİ ──────────────────────────────────────────────────
    story += section("Etkinlik Bilgileri")
    story.append(info_table([
        ("Müşteri",        teklif.get('firma', '')),
        ("Etkinlik",       teklif.get('etkinlik_turu', '')),
        ("Mekan",          "Boho Bosphorus — Boğaz Kenarı Yalı"),
        ("Tarih",          teklif.get('tarih', '')),
        ("Saat",           teklif.get('saat', '')),
        ("Kişi Sayısı",    teklif.get('kisi', '')),
    ]))
    story.append(Spacer(1, 4*mm))

    # ── FİYATLANDIRMA ────────────────────────────────────────────────────────
    story += section("Fiyatlandırma")

    kisi = int(teklif.get('kisi_sayi', 15))
    mekan_bedeli = float(teklif.get('mekan_bedeli', 2800))
    ff_birim = float(teklif.get('finger_food_birim', 45))
    icki_birim = float(teklif.get('icki_birim', 30))
    ses_bedel = float(teklif.get('ses_bedeli', 300)) if teklif.get('ses_paketi') else 0

    ff_toplam    = ff_birim * kisi if teklif.get('finger_food') else 0
    icki_toplam  = icki_birim * kisi if teklif.get('icki_paketi') else 0
    ara_toplam   = mekan_bedeli + ff_toplam + icki_toplam + ses_bedel
    servis       = ara_toplam * 0.10
    genel_toplam = ara_toplam + servis

    th  = S("th",  fontName=BOLD, fontSize=8, textColor=WHITE, leading=11)
    thr = S("thr", fontName=BOLD, fontSize=8, textColor=WHITE, leading=11, alignment=TA_RIGHT)
    tdb = S("tdb", fontName=BOLD, fontSize=8.5)
    td  = S("td2", fontSize=8.5)
    tdr = S("tdr", fontName=BOLD, fontSize=8.5, alignment=TA_RIGHT)

    fiyat_rows = [
        [Paragraph("HİZMET KALEMİ", th),
         Paragraph("AÇIKLAMA", th),
         Paragraph("TUTAR", thr)],
        [Paragraph("Mekan Kiralama Bedeli", tdb),
         Paragraph("Tüm gün kullanım (kurulum dahil)", td),
         Paragraph(f"{mekan_bedeli:,.0f} €".replace(',','.'), tdr)],
    ]

    if teklif.get('finger_food'):
        fiyat_rows.append([
            Paragraph("Finger Food Standart I", tdb),
            Paragraph(f"{kisi} kişi × {ff_birim:.0f} €", td),
            Paragraph(f"{ff_toplam:,.0f} €".replace(',','.'), tdr),
        ])

    if teklif.get('icki_paketi'):
        fiyat_rows.append([
            Paragraph("Alkolsüz İçecek Paketi", tdb),
            Paragraph(f"{kisi} kişi × {icki_birim:.0f} €", td),
            Paragraph(f"{icki_toplam:,.0f} €".replace(',','.'), tdr),
        ])

    if teklif.get('ses_paketi'):
        fiyat_rows.append([
            Paragraph("Ses Sistemi & Projeksiyon", tdb),
            Paragraph("Sabit paket bedeli", td),
            Paragraph(f"{ses_bedel:,.0f} €".replace(',','.'), tdr),
        ])

    fiyat_rows.append([
        Paragraph("Ara Toplam", tdb),
        Paragraph("", td),
        Paragraph(f"{ara_toplam:,.1f} €".replace(',','.'), tdr),
    ])
    fiyat_rows.append([
        Paragraph("Servis Ücreti (%10)", tdb),
        Paragraph("", td),
        Paragraph(f"{servis:,.1f} €".replace(',','.'), tdr),
    ])

    col_w = [CW*0.35, CW*0.38, CW*0.27]
    ft = Table(fiyat_rows, colWidths=col_w)
    ft.setStyle(TableStyle([
        ('BACKGROUND',    (0,0),  (-1,0),  DARK),
        ('ROWBACKGROUNDS',(0,1),  (-1,-3), [WHITE, CREAM]),
        ('BACKGROUND',    (0,-2), (-1,-2), CREAM),
        ('BACKGROUND',    (0,-1), (-1,-1), colors.HexColor('#f0e8de')),
        ('TOPPADDING',    (0,0),  (-1,-1), 5),
        ('BOTTOMPADDING', (0,0),  (-1,-1), 5),
        ('LEFTPADDING',   (0,0),  (-1,-1), 7),
        ('RIGHTPADDING',  (0,0),  (-1,-1), 7),
        ('VALIGN',        (0,0),  (-1,-1), 'MIDDLE'),
        ('LINEBELOW',     (0,0),  (-1,-1), 0.4, RULE),
        ('LINEABOVE',     (0,-2), (-1,-2), 1,   ORANGE),
    ]))
    story.append(ft)

    # Genel toplam
    gt = Table([[
        Paragraph("GENEL TOPLAM  (KDV Hariç)", S("gtl", fontName=BOLD, fontSize=11, textColor=DARK)),
        Paragraph(f"{genel_toplam:,.1f} € + KDV".replace(',','.'),
                  S("gtr", fontName=BOLD, fontSize=13, textColor=DARK, alignment=TA_RIGHT)),
    ]], colWidths=[CW*0.6, CW*0.4])
    gt.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,-1), CREAM),
        ('TOPPADDING',    (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('LEFTPADDING',   (0,0), (-1,-1), 8),
        ('RIGHTPADDING',  (0,0), (-1,-1), 8),
        ('LINEABOVE',     (0,0), (-1,0),  2, ORANGE),
        ('LINEBELOW',     (0,0), (-1,0),  2, ORANGE),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(Spacer(1, 1*mm))
    story.append(gt)
    story.append(Spacer(1, 4*mm))

    # ── MENÜ İÇERİKLERİ ──────────────────────────────────────────────────────
    if teklif.get('finger_food') or teklif.get('icki_paketi'):
        story += section("Menü İçerikleri")

        if teklif.get('finger_food'):
            menu_block = []
            mhdr = Table([[
                Paragraph("Finger Food Standart I",
                          S("mno", fontName=BOLD, fontSize=11, textColor=ORANGE)),
                Paragraph(f"{ff_birim:.0f} € / kişi",
                          S("mpr", fontName=BOLD, fontSize=11,
                            textColor=DARK, alignment=TA_RIGHT))
            ]], colWidths=[CW*0.6, CW*0.4])
            mhdr.setStyle(TableStyle([
                ('BACKGROUND',    (0,0), (-1,-1), CREAM),
                ('TOPPADDING',    (0,0), (-1,-1), 5),
                ('BOTTOMPADDING', (0,0), (-1,-1), 5),
                ('LEFTPADDING',   (0,0), (-1,-1), 8),
                ('RIGHTPADDING',  (0,0), (-1,-1), 8),
                ('LINEABOVE',     (0,0), (-1,0),  0.8, ORANGE),
                ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
            ]))
            menu_block.append(mhdr)

            kategoriler = [
                ("Soğuklar", ["Ton Balıklı Nicoise Salatası", "Tiftik Tavuk Sezar Salata",
                              "Fesleğenli Ricotta Kreması, Ekşi Maya Bites",
                              "Mini Mozzarella, Cherry Domates ve Pesto"]),
                ("Sıcaklar", ["Köfte & Domates Sos", "Trüflü Parmesan Patates Kroket",
                              "Tavuk Şiş, Taze Baharlı Yoğurt Sos", "Sebzeli Börek"]),
                ("Tatlılar", ["Çikolatalı Kek & Krema",
                              "Fırınlanmış Elma & Tereyağlı Kurabiye Kıtırları"]),
            ]
            for kat_adi, items in kategoriler:
                rows = [[
                    Paragraph(kat_adi, S("kl", fontName=BOLD, fontSize=8.5)),
                    Paragraph(" · ".join(items), S("kd", fontSize=8.5, textColor=MID))
                ]]
                kt = Table(rows, colWidths=[22*mm, CW-22*mm])
                kt.setStyle(TableStyle([
                    ('ROWBACKGROUNDS',(0,0),(-1,-1),[WHITE]),
                    ('TOPPADDING',   (0,0),(-1,-1), 4),
                    ('BOTTOMPADDING',(0,0),(-1,-1), 4),
                    ('LEFTPADDING',  (0,0),(-1,-1), 8),
                    ('RIGHTPADDING', (0,0),(-1,-1), 8),
                    ('VALIGN',       (0,0),(-1,-1),'TOP'),
                    ('LINEBELOW',    (0,0),(-1,-1), 0.3, RULE),
                ]))
                menu_block.append(kt)
            story.append(KeepTogether(menu_block))
            story.append(Spacer(1, 3*mm))

        if teklif.get('icki_paketi'):
            icki_items = [
                "Çay (Siyah ve Bitki Çayları)",
                "Kahve (Türk Kahvesi, Espresso, Americano, Filtre)",
                "Su, Soda, Meşrubat (Cola ve Meyve Suları)",
                "Ev Yapımı Limonata",
                "Ev Yapımı Ice Tea",
            ]
            ihdr = Table([[
                Paragraph("Alkolsüz İçecek Paketi",
                          S("ino", fontName=BOLD, fontSize=11, textColor=ORANGE)),
                Paragraph(f"{icki_birim:.0f} € / kişi",
                          S("ipr", fontName=BOLD, fontSize=11,
                            textColor=DARK, alignment=TA_RIGHT))
            ]], colWidths=[CW*0.6, CW*0.4])
            ihdr.setStyle(TableStyle([
                ('BACKGROUND',    (0,0), (-1,-1), CREAM),
                ('TOPPADDING',    (0,0), (-1,-1), 5),
                ('BOTTOMPADDING', (0,0), (-1,-1), 5),
                ('LEFTPADDING',   (0,0), (-1,-1), 8),
                ('RIGHTPADDING',  (0,0), (-1,-1), 8),
                ('LINEABOVE',     (0,0), (-1,0),  0.8, ORANGE),
                ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
            ]))
            icki_rows = [[
                Paragraph("İçecekler", S("kl2", fontName=BOLD, fontSize=8.5)),
                Paragraph(" · ".join(icki_items), S("kd2", fontSize=8.5, textColor=MID))
            ]]
            ikt = Table(icki_rows, colWidths=[22*mm, CW-22*mm])
            ikt.setStyle(TableStyle([
                ('TOPPADDING',   (0,0),(-1,-1), 4),
                ('BOTTOMPADDING',(0,0),(-1,-1), 4),
                ('LEFTPADDING',  (0,0),(-1,-1), 8),
                ('RIGHTPADDING', (0,0),(-1,-1), 8),
                ('VALIGN',       (0,0),(-1,-1),'TOP'),
                ('LINEBELOW',    (0,0),(-1,-1), 0.3, RULE),
            ]))
            story.append(KeepTogether([ihdr, ikt]))
            story.append(Spacer(1, 4*mm))

    # ── ŞARTLAR VE KOŞULLAR ──────────────────────────────────────────────────
    story += section("Şartlar ve Koşullar")
    sartlar = [
        "Ses düzeyi maksimum 65 desibel; müzik iç alanda çalınmalı ve 23:45'te kapatılmalıdır. Canlı müzik, mikrofon ve açık hava rıhtımında müzik kurulumuna izin verilmez.",
        "Kurulum için etkinlik saatinden 3 saat önce yalıya giriş yapılabilir. Dekor malzemeleri etkinlik bitişinde çıkartılmalıdır.",
        "Bina dışına markalama ve görsel yapılmasına izin verilmez.",
        "Net kişi sayısı etkinlikten en geç 72 saat önce bildirilmelidir. Sonraki düşüşler bütçeye yansımaz.",
        "Ödeme: %50 ön ödeme rezervasyonda, kalan tutar etkinlikten 1 gün önce ödenir.",
        "İptal koşulları: 30 gün öncesine kadar ön ödemenin tümü, 15 güne kadar %50'si iade edilir. 15 günden kısa sürede iade yapılmaz.",
        "Bina dışına park yasaktır; vale veya yakın otopark kullanılmalıdır.",
    ]
    for s in sartlar:
        story.append(Paragraph(f"◆  {s}",
            S("bul", fontSize=8.5, textColor=MID, leading=13,
              leftIndent=10, firstLineIndent=-10, spaceAfter=2*mm)))
    story.append(Spacer(1, 4*mm))

    # ── FOOTER ───────────────────────────────────────────────────────────────
    story.append(hr(RULE, 0.5, 2, 2))
    story.append(Paragraph(
        "Teklifimiz 1 hafta süre ile geçerlidir.  ·  "
        "Fiyatlara KDV dahil değildir.  ·  "
        "Döviz tekliflerinde ödeme günü TCMB gösterge kuru esas alınır.",
        S("note", fontName=ITALIC, fontSize=7.5, textColor=LIGHT,
          alignment=TA_CENTER, leading=11)
    ))
    story.append(Spacer(1, 3*mm))
    story.append(hr(ORANGE, 1, 1, 2))
    story.append(Paragraph(
        "Sanamekan Organizasyon Danışmanlık ve Ticaret A.Ş.  ·  Acente Belge No: 18178",
        S("foot", fontName=BOLD, fontSize=7.5, textColor=DARK, alignment=TA_CENTER)
    ))

    doc.build(story)


# Test verisi
if __name__ == "__main__":
    test = {
        "musteri_adi":   "Ali Şahin",
        "firma":         "Özel Davet",
        "teklif_tarihi": "20.04.2026",
        "etkinlik_turu": "Özel Parti",
        "tarih":         "3 Mayıs 2026, Pazar",
        "saat":          "16:00 – 22:30",
        "kisi":          "15 kişi",
        "kisi_sayi":     15,
        "mekan_bedeli":  2800,
        "finger_food":   True,
        "finger_food_birim": 45,
        "icki_paketi":   True,
        "icki_birim":    30,
        "ses_paketi":    True,
        "ses_bedeli":    300,
    }
    build(test, "/mnt/user-data/outputs/Sanamekan_BoHoBosphorus_Teklifi.pdf")
    print("✅ Hazır")
