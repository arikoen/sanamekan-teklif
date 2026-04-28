import os, io
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, Image as RLImage, KeepTogether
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
DARK   = colors.HexColor('#1A1A1A')
MID    = colors.HexColor('#555555')
LIGHT  = colors.HexColor('#888888')
CREAM  = colors.HexColor('#F5EFE6')
RULE   = colors.HexColor('#E0DBD4')
WHITE  = colors.white

W, H   = A4
MARGIN = 18 * mm
CW     = W - 2 * MARGIN

def _s(name, **kw):
    base = dict(fontName=BODY, fontSize=9, textColor=DARK, leading=13)
    base.update(kw)
    return ParagraphStyle(name, **base)

def hr(color=RULE, thick=0.5, before=1, after=3):
    return HRFlowable(width="100%", thickness=thick, color=color,
                      spaceBefore=before*mm, spaceAfter=after*mm)

def section(title):
    sec_style = ParagraphStyle("sec", fontName=BOLD, fontSize=9,
                               textColor=ORANGE, spaceBefore=5*mm, spaceAfter=1*mm)
    return [
        Paragraph(title.upper(), sec_style),
        HRFlowable(width="100%", thickness=1, color=ORANGE,
                   spaceBefore=0, spaceAfter=3*mm),
    ]

def info_table(rows):
    lbl = ParagraphStyle("lbl", fontName=BOLD, fontSize=8.5, textColor=DARK, leading=13)
    val = ParagraphStyle("val", fontName=BODY, fontSize=8.5, textColor=DARK, leading=13)
    data = [[Paragraph(k, lbl), Paragraph(v, val)] for k, v in rows]
    t = Table(data, colWidths=[50*mm, CW - 50*mm])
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

    h1    = ParagraphStyle("h1",    fontName=BOLD,   fontSize=18, textColor=ORANGE, leading=22)
    logo  = ParagraphStyle("logo",  fontName=BOLD,   fontSize=20, textColor=ORANGE,
                           leading=24, alignment=TA_RIGHT)
    meta  = ParagraphStyle("meta",  fontName=BODY,   fontSize=9,  textColor=MID, leading=13)
    intro = ParagraphStyle("intro", fontName=BODY,   fontSize=9,  textColor=MID, leading=15, spaceAfter=3*mm)
    link  = ParagraphStyle("link",  fontName=BODY,   fontSize=8.5,
                           textColor=colors.HexColor('#1a56db'), leading=13)
    note  = ParagraphStyle("note",  fontName=ITALIC, fontSize=7.5, textColor=LIGHT,
                           leading=11, alignment=TA_CENTER)
    footer= ParagraphStyle("footer",fontName=BOLD,   fontSize=7.5, textColor=DARK,
                           leading=11, alignment=TA_CENTER)
    caption=ParagraphStyle("cap",   fontName=ITALIC, fontSize=7.5, textColor=LIGHT,
                           leading=11, alignment=TA_CENTER, spaceAfter=2*mm)
    th    = ParagraphStyle("th",    fontName=BOLD,   fontSize=8,  textColor=WHITE, leading=11)
    th_r  = ParagraphStyle("th_r",  fontName=BOLD,   fontSize=8,  textColor=WHITE, leading=11, alignment=TA_RIGHT)
    td    = ParagraphStyle("td",    fontName=BODY,   fontSize=8.5,textColor=DARK, leading=12)
    td_b  = ParagraphStyle("td_b",  fontName=BOLD,   fontSize=8.5,textColor=DARK, leading=12)
    td_r  = ParagraphStyle("td_r",  fontName=BODY,   fontSize=8.5,textColor=DARK, leading=12, alignment=TA_RIGHT)
    td_br = ParagraphStyle("td_br", fontName=BOLD,   fontSize=9,  textColor=DARK, leading=13, alignment=TA_RIGHT)
    mn_no = ParagraphStyle("mn_no", fontName=BOLD,   fontSize=9,  textColor=ORANGE, leading=13)
    mn_pr = ParagraphStyle("mn_pr", fontName=BOLD,   fontSize=10, textColor=DARK, leading=13, alignment=TA_RIGHT)
    mn_nt = ParagraphStyle("mn_nt", fontName=ITALIC, fontSize=7.5,textColor=LIGHT, leading=11,
                           alignment=TA_CENTER, spaceBefore=3*mm)
    ek_st = ParagraphStyle("ek_st", fontName=BODY,   fontSize=9,  textColor=MID, leading=14,
                           leftIndent=8, borderPad=6)

    musteri = teklif.get("musteri_adi", "")
    firma   = teklif.get("firma", "")
    t_tarih = teklif.get("teklif_tarihi", "")
    mekan   = teklif.get("mekan", "Feriye Sarayı – Rıhtım ve Cam Salon")
    etkinlik= teklif.get("etkinlik_turu", "")
    kisi    = teklif.get("kisi", "")
    tarih   = teklif.get("tarih", "")
    saat    = teklif.get("saat", "")
    tanitim = teklif.get("tanitim", "")
    fotlink = teklif.get("fotograf_link", "")
    ek_not  = teklif.get("ek_not", "")
    photos  = teklif.get("photos", [])
    menu    = teklif.get("menu", {})
    p_icki  = teklif.get("premium_icki", False)
    busson  = teklif.get("busson", False)
    otopark = teklif.get("otopark", True)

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
            f"{mekan}  ·  Çırağan Caddesi No:44, 34347 Ortaköy / İstanbul",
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
        ("Müşteri",       firma),
        ("Etkinlik",      etkinlik),
        ("Mekan / Salon", mekan),
        ("Tarih",         tarih),
        ("Saat",          saat),
        ("Kişi Sayısı",   kisi),
    ]))
    story.append(Spacer(1, 4*mm))

    # ── FİYATLANDIRMA ─────────────────────────────────────────────────────────
    story += section("Fiyatlandırma")

    menu_no    = menu.get("no", "–")
    menu_fiyat = menu.get("fiyat", "–")

    fiyat_data = [
        [Paragraph("HİZMET KALEMİ", th),
         Paragraph("AÇIKLAMA", th),
         Paragraph("FİYAT", th_r)],
        [Paragraph("Alan Kira Bedeli", td_b),
         Paragraph("400 kişi garantisinde alan kirası alınmaz", td),
         Paragraph("Dahil", td_r)],
        [Paragraph("Karşılama Kokteyli", td_b),
         Paragraph("2 soğuk + 2 sıcak kanepe, limitsiz içki, kruditeler, dip soslar, kuruyemiş, zeytin", td),
         Paragraph("Dahil", td_r)],
        [Paragraph("Gala Yemeği (kişi başı)", td_b),
         Paragraph(f"4 kurs — {menu_no} seçimi", td),
         Paragraph(menu_fiyat, td_br)],
        [Paragraph("Standart İçki Paketi", td_b),
         Paragraph("Doluca Şarap, Yeni Rakı, Jameson / Chivas Smoky, Absolut Blue, Malfy Gin, Efes Pilsen", td),
         Paragraph("Dahil", td_r)],
        [Paragraph("Servis Bedeli", td_b),
         Paragraph("Talep edilmemektedir", td),
         Paragraph("Dahil", td_r)],
    ]
    if p_icki:
        fiyat_data.append([
            Paragraph("Premium İçki Paketi", td_b),
            Paragraph("Sarafin / Egeo Şarap, Efe Gold Rakı, Chivas Regal, Absolut Elyx, Codigo Blanco, Miller Bira", td),
            Paragraph("+50 € / kişi\n+ KDV", td_br)])
    if busson:
        fiyat_data.append([
            Paragraph("Buşon Ücreti", td_b),
            Paragraph("Tekel bandrollü ithal içki getirilmesi halinde şişe başına", td),
            Paragraph("25 € / şişe\n+ KDV", td_br)])
    if otopark:
        fiyat_data.append([
            Paragraph("Otopark / Vale", td_b),
            Paragraph("Normal araç nakit 750 TL · Büyük araç 1.200 TL (faturalıda +KDV)", td),
            Paragraph("750 TL /\n1.200 TL", td_br)])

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
    story.append(Spacer(1, 5*mm))

    # ── SEÇILEN MENÜ ──────────────────────────────────────────────────────────
    if menu:
        story += section("Seçilen Menü")
        block = []
        mhdr = Table([[Paragraph(menu_no, mn_no), Paragraph(menu_fiyat, mn_pr)]],
                     colWidths=[CW*0.5, CW*0.5])
        mhdr.setStyle(TableStyle([
            ('VALIGN',      (0,0), (-1,-1), 'MIDDLE'),
            ('TOPPADDING',  (0,0), (-1,-1), 5),
            ('BOTTOMPADDING',(0,0),(-1,-1), 5),
            ('LEFTPADDING', (0,0), (-1,-1), 8),
            ('RIGHTPADDING',(0,0), (-1,-1), 8),
            ('BACKGROUND',  (0,0), (-1,-1), CREAM),
            ('LINEABOVE',   (0,0), (-1,0),  0.8, ORANGE),
        ]))
        block.append(mhdr)
        kurslar = menu.get("kurslar", [])
        if kurslar:
            kurs_data = [[Paragraph(k[0], td_b), Paragraph(k[1], td)] for k in kurslar]
            kt = Table(kurs_data, colWidths=[22*mm, CW-22*mm])
            kt.setStyle(TableStyle([
                ('ROWBACKGROUNDS',(0,0), (-1,-1), [WHITE, colors.HexColor('#fdf9f5')]),
                ('TOPPADDING',    (0,0), (-1,-1), 4),
                ('BOTTOMPADDING', (0,0), (-1,-1), 4),
                ('LEFTPADDING',   (0,0), (-1,-1), 8),
                ('RIGHTPADDING',  (0,0), (-1,-1), 8),
                ('VALIGN',        (0,0), (-1,-1), 'TOP'),
                ('LINEBELOW',     (0,0), (-1,-1), 0.3, RULE),
            ]))
            block.append(kt)
        block.append(Spacer(1, 3*mm))
        story.append(KeepTogether(block))
        story.append(Paragraph(
            "* Detaylı menü bilgisi ve nihai menü seçimi ayrıca paylaşılacaktır.", mn_nt))
        story.append(Spacer(1, 4*mm))

    # ── EK NOT ────────────────────────────────────────────────────────────────
    if ek_not:
        story += section("Özel Not")
        ek_box = Table([[Paragraph(ek_not, ek_st)]],
                       colWidths=[CW])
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
        "Rezervasyon yazılı konfirmasyona istinaden mekanın müsaitliğine bağlıdır.  ·  "
        "Fiyatlara KDV dahil değildir.  ·  "
        "Döviz tekliflerinde ödeme günü TCMB gösterge kuru esas alınır.  ·  "
        "Teklifimiz 7 gün süre ile geçerlidir.", note))
    story.append(Spacer(1, 3*mm))
    story.append(hr(ORANGE, 1, 1, 2))
    story.append(Paragraph(
        "Sanamekan Organizasyon Danışmanlık ve Ticaret A.Ş.  ·  Acente Belge No: 18178",
        footer))

    doc.build(story)
