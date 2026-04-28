import os, io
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

def hr(color=RULE, thick=0.5, before=1, after=3):
    return HRFlowable(width="100%", thickness=thick, color=color,
                      spaceBefore=before*mm, spaceAfter=after*mm)

def section(title):
    return [
        Paragraph(title.upper(), ParagraphStyle("sec", fontName=BOLD, fontSize=9,
                  textColor=ORANGE, spaceBefore=5*mm, spaceAfter=1*mm)),
        HRFlowable(width="100%", thickness=1, color=ORANGE,
                   spaceBefore=0, spaceAfter=3*mm),
    ]

def info_table(rows):
    lbl = ParagraphStyle("lbl", fontName=BOLD, fontSize=8.5, textColor=DARK, leading=13)
    val = ParagraphStyle("val", fontName=BODY, fontSize=8.5, textColor=DARK, leading=13)
    data = [[Paragraph(k, lbl), Paragraph(v, val)] for k, v in rows]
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

def _photo_table(photos):
    img_w = (CW - 4*mm) / 2
    img_h = img_w * (2/3)
    cells = []
    for p in photos[:2]:
        try:
            cells.append(RLImage(io.BytesIO(p), width=img_w, height=img_h))
        except Exception:
            cells.append(Spacer(img_w, img_h))
    while len(cells) < 2:
        cells.append(Spacer(img_w, img_h))
    t = Table([cells], colWidths=[img_w, img_w])
    t.setStyle(TableStyle([
        ('LEFTPADDING',  (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
        ('LEFTPADDING',  (1,0), (1,0),   4),
        ('TOPPADDING',   (0,0), (-1,-1), 0),
        ('BOTTOMPADDING',(0,0), (-1,-1), 0),
    ]))
    return t

def build(teklif: dict, output_path: str):
    doc = SimpleDocTemplate(output_path, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=14*mm, bottomMargin=18*mm)
    story = []

    h1     = ParagraphStyle("h1",    fontName=BOLD,   fontSize=18, textColor=ORANGE, leading=22)
    logo   = ParagraphStyle("logo",  fontName=BOLD,   fontSize=20, textColor=ORANGE,
                            leading=24, alignment=TA_RIGHT)
    meta   = ParagraphStyle("meta",  fontName=BODY,   fontSize=9,  textColor=MID, leading=13)
    intro  = ParagraphStyle("intro", fontName=BODY,   fontSize=9,  textColor=MID,
                            leading=15, spaceAfter=3*mm)
    link   = ParagraphStyle("link",  fontName=BODY,   fontSize=8.5,
                            textColor=colors.HexColor('#1a56db'), leading=13)
    note   = ParagraphStyle("note",  fontName=ITALIC, fontSize=7.5, textColor=LIGHT,
                            leading=11, alignment=TA_CENTER)
    footer = ParagraphStyle("foot",  fontName=BOLD,   fontSize=7.5, textColor=DARK,
                            leading=11, alignment=TA_CENTER)
    caption= ParagraphStyle("cap",   fontName=ITALIC, fontSize=7.5, textColor=LIGHT,
                            leading=11, alignment=TA_CENTER, spaceAfter=2*mm)
    th     = ParagraphStyle("th",    fontName=BOLD,   fontSize=8,  textColor=WHITE, leading=11)
    th_r   = ParagraphStyle("th_r",  fontName=BOLD,   fontSize=8,  textColor=WHITE,
                            leading=11, alignment=TA_RIGHT)
    th_c   = ParagraphStyle("th_c",  fontName=BOLD,   fontSize=8,  textColor=WHITE,
                            leading=11, alignment=TA_CENTER)
    td     = ParagraphStyle("td",    fontName=BODY,   fontSize=8.5, textColor=DARK, leading=12)
    td_b   = ParagraphStyle("td_b",  fontName=BOLD,   fontSize=8.5, textColor=DARK, leading=12)
    td_r   = ParagraphStyle("td_r",  fontName=BODY,   fontSize=8.5, textColor=DARK,
                            leading=12, alignment=TA_RIGHT)
    td_br  = ParagraphStyle("td_br", fontName=BOLD,   fontSize=8.5, textColor=DARK,
                            leading=12, alignment=TA_RIGHT)
    td_c   = ParagraphStyle("td_c",  fontName=BODY,   fontSize=8.5, textColor=DARK,
                            leading=12, alignment=TA_CENTER)
    bul    = ParagraphStyle("bul",   fontName=BODY,   fontSize=8.5, textColor=MID,
                            leading=13, leftIndent=10, firstLineIndent=-10, spaceAfter=2*mm)
    ek_st  = ParagraphStyle("ek_st", fontName=BODY,   fontSize=9,  textColor=MID,
                            leading=14, leftIndent=8, borderPad=6)

    musteri    = teklif.get("musteri_adi", "")
    firma      = teklif.get("firma", "")
    t_tarih    = teklif.get("teklif_tarihi", "")
    etkinlik   = teklif.get("etkinlik_turu", "")
    kisi       = teklif.get("kisi", "")
    tarih      = teklif.get("tarih", "")
    tanitim    = teklif.get("tanitim", "")
    fotlink    = teklif.get("fotograf_link", "")
    ek_not     = teklif.get("ek_not", "")
    photos     = teklif.get("photos", [])
    alan       = teklif.get("alan", "Harem Bahçe")
    saat_kok   = teklif.get("saat_kokteyl", "19:00–20:00")
    saat_yem   = teklif.get("saat_yemek",   "20:00–23:59")
    truss      = teklif.get("truss", False)
    vale       = teklif.get("vale", False)
    after_p    = teklif.get("after_party", False)
    busson     = teklif.get("busson", False)
    alanlar    = teklif.get("alanlar", [
        {"ad": "Tüm Yalı",        "hafta_sonu": "350 kişi", "hafta_ici": "250 kişi"},
        {"ad": "Harem Bahçe",     "hafta_sonu": "250 kişi", "hafta_ici": "150 kişi"},
        {"ad": "Clement's Bahçe", "hafta_sonu": "150 kişi", "hafta_ici": "100 kişi"},
    ])
    notlar     = teklif.get("notlar", [
        "Alkolsüz davetlerde kişi başı 450 TL + KDV indirim uygulanacaktır.",
        "Ambulans: Etkinlik boyunca tam donanımlı ambulans bulundurulması önerilir.",
        "Jeneratör: Elektrik kesintisi riskine karşı jeneratör kiralanması önerilir.",
        "Rezervasyon yazılı konfirmasyona istinaden müsaitliğe bağlı olarak gerçekleştirilecektir.",
    ])

    # ── HEADER ────────────────────────────────────────────────────────────────
    hdr = Table([[
        Paragraph("Mekan Kiralama Teklifi", h1),
        Paragraph("SANAMEKAN", logo),
    ]], colWidths=[CW*0.6, CW*0.4])
    hdr.setStyle(TableStyle([
        ('VALIGN',(0,0),(-1,-1),'BOTTOM'),
        ('TOPPADDING',(0,0),(-1,-1),0),
        ('BOTTOMPADDING',(0,0),(-1,-1),0),
    ]))
    story.append(hdr)
    story.append(Paragraph(
        f"Sayın {musteri}  ·  {firma}  ·  {t_tarih}", meta))
    story.append(hr(ORANGE, 1.5, 2, 4))

    # ── FOTOĞRAFLAR ───────────────────────────────────────────────────────────
    if photos:
        story.append(_photo_table(photos))
        story.append(Paragraph(
            "Sait Halim Paşa Yalısı  ·  Köybaşı Caddesi No:83, Yeniköy / İstanbul",
            caption))

    # ── MEKAN TANITIMI ────────────────────────────────────────────────────────
    story += section("Mekan Hakkında")
    story.append(Paragraph(tanitim, intro))
    if fotlink:
        story.append(Paragraph(
            f'Mekan Detaylı Fotoğraflar: <link href="{fotlink}">{fotlink}</link>',
            link))
    story.append(Spacer(1, 3*mm))

    # ── ETKİNLİK BİLGİLERİ ───────────────────────────────────────────────────
    story += section("Etkinlik Bilgileri")
    story.append(info_table([
        ("Müşteri",            firma),
        ("Etkinlik",           etkinlik),
        ("Mekan",              f"Sait Halim Paşa Yalısı — {alan}"),
        ("Adres",              "Köybaşı Caddesi No:83, Yeniköy / İstanbul"),
        ("Tarih",              tarih),
        ("Karşılama Kokteyli", f"{saat_kok}  |  Harem Giriş"),
        ("Akşam Yemeği",       f"{saat_yem}  |  {alan}"),
        ("Misafir Sayısı",     kisi),
    ]))
    story.append(Spacer(1, 4*mm))

    # ── ALAN SEÇENEKLERİ ──────────────────────────────────────────────────────
    story += section("Alan Seçenekleri ve Garanti Kişi Sayıları")
    alan_data = [
        [Paragraph("ALAN", th),
         Paragraph("HAFTA SONU", th_c),
         Paragraph("PAZARTESİ–PERŞEMBE", th_c)],
    ]
    for a in alanlar:
        alan_data.append([
            Paragraph(a.get("ad",""), td_b),
            Paragraph(a.get("hafta_sonu",""), td_c),
            Paragraph(a.get("hafta_ici",""), td_c),
        ])
    at = Table(alan_data, colWidths=[CW*0.40, CW*0.30, CW*0.30], repeatRows=1)
    at.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0),  DARK),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [WHITE, CREAM]),
        ('TOPPADDING',    (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING',   (0,0), (-1,-1), 8),
        ('RIGHTPADDING',  (0,0), (-1,-1), 8),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
        ('LINEBELOW',     (0,0), (-1,-1), 0.4, RULE),
    ]))
    story.append(at)
    story.append(Spacer(1, 4*mm))

    # ── FİYATLANDIRMA ─────────────────────────────────────────────────────────
    story += section("Fiyatlandırma")
    fiyat_data = [
        [Paragraph("HİZMET KALEMİ", th),
         Paragraph("AÇIKLAMA", th),
         Paragraph("FİYAT", th_r)],
        [Paragraph("Kişi Başı Paket", td_b),
         Paragraph("4 bölüm akşam yemeği + 5 saat limitsiz içki + tüm servis dahil", td),
         Paragraph("9.800 TL\n+ KDV", td_br)],
        [Paragraph("Masa Düzenlemeleri", td_b),
         Paragraph("Masa örtüleri, kumaş peçeteler, porselen yemek takımları, karşılama masası, sandalyeler, kokteyl bistrolar", td),
         Paragraph("Dahil", td_r)],
        [Paragraph("Vestiyer", td_b),
         Paragraph("Tüm etkinlik boyunca", td),
         Paragraph("Ücretsiz", td_r)],
    ]
    if truss:
        fiyat_data.append([
            Paragraph("Truss Sistemi", td_b),
            Paragraph("4 bacaklı truss, talebe göre", td),
            Paragraph("85.000 TL\n+ %20 KDV", td_br)])
    if vale:
        fiyat_data.append([
            Paragraph("Vale", td_b),
            Paragraph("Araç başı", td),
            Paragraph("500 TL\n+ %20 KDV", td_br)])
    if after_p:
        fiyat_data.append([
            Paragraph("After Party", td_b),
            Paragraph("00:00–02:00 · 100 kişiye kadar sabit / üzeri kişi başı", td),
            Paragraph("225.000 TL\nveya 2.250 TL/kişi\n+ %20 KDV", td_br)])
    if busson:
        fiyat_data.append([
            Paragraph("Buşon Ücreti", td_b),
            Paragraph("Tekel bandrollü yabancı içki getirilmesi halinde şişe başına", td),
            Paragraph("500 TL\n+ KDV", td_br)])

    ft = Table(fiyat_data, colWidths=[CW*0.28, CW*0.50, CW*0.22], repeatRows=1)
    ft.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0),  DARK),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [WHITE, CREAM]),
        ('TOPPADDING',    (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING',   (0,0), (-1,-1), 7),
        ('RIGHTPADDING',  (0,0), (-1,-1), 7),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
        ('LINEBELOW',     (0,0), (-1,-1), 0.4, RULE),
    ]))
    story.append(ft)
    story.append(Spacer(1, 4*mm))

    # ── DAVET AKIŞI ───────────────────────────────────────────────────────────
    story += section("Davet Akışı ve Servis Kapsamı")
    akis_data = [
        [Paragraph("BÖLÜM", th),
         Paragraph("SAAT / ALAN", th),
         Paragraph("KAPSAM", th)],
        [Paragraph("Karşılama Kokteyli", td_b),
         Paragraph(f"{saat_kok}\nHarem Giriş", td),
         Paragraph("Limonlu bademli peynir topları, pancar cipsi, bamya turşusu, "
                   "erik/domates turşusu, çıtır grisini", td)],
        [Paragraph("Akşam Yemeği", td_b),
         Paragraph(f"{saat_yem}\n{alan}", td),
         Paragraph("4 kurs: soğuk başlangıç, ara sıcak, ana yemek, tatlı — Executive Şef", td)],
        [Paragraph("İçecek Servisi", td_b),
         Paragraph("5 saat\n(tüm etkinlik)", td),
         Paragraph("Limitsiz yerli içki: Doluca Kav, Verano Blush, Yeni Rakı, Efe Gold, "
                   "Smirnoff, Gordon's Cin, Efes + meşrubat", td)],
    ]
    if after_p:
        akis_data.append([
            Paragraph("After Party", td_b),
            Paragraph("00:00–02:00\nYalı Binası", td),
            Paragraph("Limitsiz yerli içki, mini hamburger ve çorba ikramı", td)])

    kt = Table(akis_data, colWidths=[CW*0.22, CW*0.22, CW*0.56], repeatRows=1)
    kt.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0),  DARK),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [WHITE, CREAM]),
        ('TOPPADDING',    (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING',   (0,0), (-1,-1), 7),
        ('RIGHTPADDING',  (0,0), (-1,-1), 7),
        ('VALIGN',        (0,0), (-1,-1), 'TOP'),
        ('LINEBELOW',     (0,0), (-1,-1), 0.4, RULE),
    ]))
    story.append(kt)
    story.append(Spacer(1, 3*mm))

    # ── ÖZEL KOŞULLAR ─────────────────────────────────────────────────────────
    if notlar:
        story += section("Özel Koşullar")
        for n in notlar:
            story.append(Paragraph(f"◆  {n}", bul))
        story.append(Spacer(1, 4*mm))

    # ── EK NOT ────────────────────────────────────────────────────────────────
    if ek_not:
        ek_box = Table([[Paragraph(ek_not, ek_st)]], colWidths=[CW])
        ek_box.setStyle(TableStyle([
            ('BACKGROUND',   (0,0), (-1,-1), colors.HexColor('#fef3ec')),
            ('LEFTPADDING',  (0,0), (-1,-1), 8),
            ('RIGHTPADDING', (0,0), (-1,-1), 8),
            ('TOPPADDING',   (0,0), (-1,-1), 7),
            ('BOTTOMPADDING',(0,0), (-1,-1), 7),
            ('LINEAFTER',    (0,0), (0,-1),  3, ORANGE),
        ]))
        story.append(ek_box)
        story.append(Spacer(1, 4*mm))

    # ── FOOTER ────────────────────────────────────────────────────────────────
    story.append(hr(RULE, 0.5, 2, 2))
    story.append(Paragraph(
        "Fiyat teklifi 7 gün ve maksimum 5 saat sürecek organizasyonlar için geçerlidir.  ·  "
        "Fiyatlara KDV dahil değildir.  ·  "
        "Döviz tekliflerinde ödeme günü TCMB gösterge kuru esas alınır.", note))
    story.append(Spacer(1, 3*mm))
    story.append(hr(ORANGE, 1, 1, 2))
    story.append(Paragraph(
        "Sanamekan Organizasyon Danışmanlık ve Ticaret A.Ş.  ·  Acente Belge No: 18178",
        footer))

    doc.build(story)
