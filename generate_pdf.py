"""
厚生労働省推奨様式 履歴書 PDF生成
reportlab を使用して A4 横2ページ（= A3 相当）に描画
"""

import io
import base64
from datetime import datetime

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont

# ---- フォント登録 ----
pdfmetrics.registerFont(UnicodeCIDFont('HeiseiKakuGo-W5'))   # ゴシック（見出し）
pdfmetrics.registerFont(UnicodeCIDFont('HeiseiMin-W3'))       # 明朝（本文）

GOTHIC  = 'HeiseiKakuGo-W5'
MINCHO  = 'HeiseiMin-W3'

W, H = A4  # 595.28 x 841.89 pt  （1mm = 2.8346pt）

# ---- 色定義 ----
BLACK      = (0, 0, 0)
DARK_GRAY  = (0.15, 0.15, 0.15)
GRID_GRAY  = (0.7, 0.7, 0.7)
HEADER_BG  = (0.12, 0.12, 0.12)
HEADER_FG  = (1, 1, 1)
LABEL_BG   = (0.92, 0.92, 0.92)


def pt(x_mm, y_mm):
    """mm → pt 変換（reportlab は左下原点）"""
    return x_mm * mm, y_mm * mm


def draw_cell(c, x, y, w, h, label=None, value=None,
              label_font=GOTHIC, label_size=6,
              value_font=MINCHO, value_size=9,
              label_bg=None, border=True, align='left'):
    """単一セルを描画"""
    if label_bg:
        c.setFillColorRGB(*label_bg)
        c.rect(x, y, w, h, fill=1, stroke=0)
    if border:
        c.setStrokeColorRGB(*GRID_GRAY)
        c.setFillColorRGB(*BLACK)
        c.rect(x, y, w, h, fill=0, stroke=1)

    if label:
        c.setFillColorRGB(*DARK_GRAY)
        c.setFont(label_font, label_size)
        c.drawString(x + 1.5 * mm, y + h - label_size * 0.5 - 2, label)

    if value:
        c.setFillColorRGB(*BLACK)
        c.setFont(value_font, value_size)
        text_y = y + (h - value_size * 0.5) / 2 - 1
        if align == 'center':
            c.drawCentredString(x + w / 2, text_y, value)
        else:
            c.drawString(x + 2 * mm, text_y, value)


def wrap_text(c, text, x, y, max_width, font, size, line_height):
    """簡易テキスト折り返し描画（日本語対応）"""
    if not text:
        return y
    c.setFont(font, size)
    line = ''
    cur_y = y
    for ch in text:
        if c.stringWidth(line + ch, font, size) > max_width:
            c.drawString(x, cur_y, line)
            cur_y -= line_height
            line = ch
        else:
            line += ch
    if line:
        c.drawString(x, cur_y, line)
        cur_y -= line_height
    return cur_y


def japanese_date(iso_str):
    """ISO date → 年月表記（例: 2000-04-01 → 2000年4月1日）"""
    if not iso_str:
        return ''
    try:
        d = datetime.fromisoformat(iso_str)
        return f"{d.year}年{d.month}月{d.day}日"
    except Exception:
        return iso_str


def age_from_date(iso_birthdate, iso_today):
    try:
        b = datetime.fromisoformat(iso_birthdate)
        t = datetime.fromisoformat(iso_today)
        age = t.year - b.year - ((t.month, t.day) < (b.month, b.day))
        return f"（満 {age} 歳）"
    except Exception:
        return ''


# ===================================================================
# ページ1（上半分：基本情報・写真・住所　下半分：学歴・職歴）
# ===================================================================
def draw_page1(c, data):
    margin_x = 10 * mm
    margin_y = 10 * mm
    page_w   = W - 2 * margin_x
    page_h   = H - 2 * margin_y
    top      = H - margin_y   # 上端（pt）

    # ---- タイトル行 ----
    title_h = 10 * mm
    c.setFillColorRGB(*HEADER_BG)
    c.rect(margin_x, top - title_h, page_w, title_h, fill=1, stroke=0)
    c.setFillColorRGB(*HEADER_FG)
    c.setFont(GOTHIC, 14)
    c.drawString(margin_x + 4 * mm, top - title_h + 3 * mm, '履　歴　書')
    c.setFont(GOTHIC, 8)
    c.drawRightString(W - margin_x - 2 * mm, top - title_h + 3 * mm,
                      f"作成日：{japanese_date(data.get('date', ''))}")

    cur_y = top - title_h  # 現在の描画 Y（上端）

    # ---- 氏名・生年月日・性別ブロック ----
    row1_h   = 18 * mm
    photo_w  = 30 * mm
    info_w   = page_w - photo_w

    # 写真エリア（右側、2行分）
    photo_h  = 36 * mm
    photo_x  = margin_x + info_w
    photo_y  = cur_y - photo_h
    c.setStrokeColorRGB(*GRID_GRAY)
    c.rect(photo_x, photo_y, photo_w, photo_h, fill=0, stroke=1)

    # 写真ラベル
    c.setFillColorRGB(*DARK_GRAY)
    c.setFont(GOTHIC, 6)
    c.drawCentredString(photo_x + photo_w / 2, photo_y + photo_h - 4 * mm, '証明写真')

    # 写真埋め込み
    photo_b64 = data.get('photo')
    if photo_b64:
        try:
            header, encoded = photo_b64.split(',', 1)
            img_data = base64.b64decode(encoded)
            img_io   = io.BytesIO(img_data)
            pad = 2 * mm
            c.drawImage(
                img_io,
                photo_x + pad, photo_y + pad,
                photo_w - 2 * pad, photo_h - 8 * mm,
                preserveAspectRatio=True,
                anchor='c',
                mask='auto',
            )
        except Exception:
            pass

    # ふりがな
    kana_h = 7 * mm
    draw_cell(c,
              margin_x, cur_y - kana_h,
              info_w, kana_h,
              label='ふりがな', value=data.get('nameKana', ''),
              value_size=8, label_bg=LABEL_BG)

    cur_y -= kana_h

    # 氏名
    name_h = 14 * mm
    draw_cell(c,
              margin_x, cur_y - name_h,
              info_w, name_h,
              label='氏　名', value=data.get('name', ''),
              value_font=MINCHO, value_size=14)
    cur_y -= name_h

    # 生年月日 + 性別（写真の下 = photo_y のあたりまで使う）
    birth_h   = 11 * mm
    birth_val = japanese_date(data.get('birthdate', ''))
    if data.get('birthdate') and data.get('date'):
        birth_val += '　' + age_from_date(data['birthdate'], data['date'])

    sex_w = 20 * mm
    draw_cell(c,
              margin_x, cur_y - birth_h,
              info_w - sex_w, birth_h,
              label='生年月日', value=birth_val,
              value_size=9, label_bg=LABEL_BG)
    draw_cell(c,
              margin_x + info_w - sex_w, cur_y - birth_h,
              sex_w, birth_h,
              label='性別', value=data.get('gender', ''),
              value_size=9, align='center', label_bg=LABEL_BG)

    cur_y -= birth_h
    # photo_y は photo_y、cur_y は photo_y と同じになっているはず
    cur_y = min(cur_y, photo_y)

    # ---- 住所ブロック ----
    def addr_block(label_zip, val_zip, label_kana, val_kana, label_addr, val_addr,
                   label_tel, val_tel, label_email=None, val_email=None):
        nonlocal cur_y
        kh = 6 * mm
        ah = 12 * mm
        th = 8 * mm

        # 郵便番号 ＋ ふりがな
        zip_w  = 40 * mm
        kana_w = page_w - zip_w
        draw_cell(c, margin_x, cur_y - kh, zip_w, kh,
                  label=label_zip, value=val_zip, value_size=8, label_bg=LABEL_BG)
        draw_cell(c, margin_x + zip_w, cur_y - kh, kana_w, kh,
                  label=label_kana, value=val_kana, value_size=8, label_bg=LABEL_BG)
        cur_y -= kh

        # 住所
        draw_cell(c, margin_x, cur_y - ah, page_w, ah,
                  label=label_addr, value=val_addr, value_size=9)
        cur_y -= ah

        # 電話 ＋ メール（オプション）
        if label_email:
            hw = page_w / 2
            draw_cell(c, margin_x, cur_y - th, hw, th,
                      label=label_tel, value=val_tel, value_size=9, label_bg=LABEL_BG)
            draw_cell(c, margin_x + hw, cur_y - th, hw, th,
                      label=label_email, value=val_email, value_size=9, label_bg=LABEL_BG)
        else:
            draw_cell(c, margin_x, cur_y - th, page_w, th,
                      label=label_tel, value=val_tel, value_size=9, label_bg=LABEL_BG)
        cur_y -= th

    addr_block(
        '郵便番号', data.get('zip', ''),
        'ふりがな', data.get('addressKana', ''),
        '現住所',   data.get('address', ''),
        '電話番号', data.get('tel', ''),
        'メールアドレス', data.get('email', ''),
    )
    addr_block(
        '郵便番号（連絡先）', data.get('zip2', ''),
        'ふりがな（連絡先）', data.get('address2Kana', ''),
        '連絡先（現住所と異なる場合のみ記入）', data.get('address2', ''),
        '電話番号（連絡先）', data.get('tel2', ''),
    )

    # ---- 学歴・職歴 ----
    # ヘッダ
    section_header_h = 7 * mm

    def section_header(title):
        nonlocal cur_y
        c.setFillColorRGB(*HEADER_BG)
        c.rect(margin_x, cur_y - section_header_h,
               page_w, section_header_h, fill=1, stroke=0)
        c.setFillColorRGB(*HEADER_FG)
        c.setFont(GOTHIC, 8)
        c.drawCentredString(margin_x + page_w / 2,
                            cur_y - section_header_h + 2.5 * mm, title)
        cur_y -= section_header_h

    row_h = 7 * mm
    date_col_w = 38 * mm

    def timeline_section(title, items):
        nonlocal cur_y
        section_header(title)
        for item in items:
            draw_cell(c, margin_x, cur_y - row_h, date_col_w, row_h,
                      value=item.get('date', ''), value_size=8, label_bg=LABEL_BG)
            draw_cell(c, margin_x + date_col_w, cur_y - row_h,
                      page_w - date_col_w, row_h,
                      value=item.get('text', ''), value_size=9)
            cur_y -= row_h
        # 空白行（以上）
        draw_cell(c, margin_x, cur_y - row_h, date_col_w, row_h,
                  value='', label_bg=LABEL_BG)
        c.setFillColorRGB(*BLACK)
        c.setFont(MINCHO, 8)
        right_x = margin_x + page_w - 2 * mm
        c.drawRightString(right_x, cur_y - row_h + 2.5 * mm, f'以上')
        c.setStrokeColorRGB(*GRID_GRAY)
        c.rect(margin_x + date_col_w, cur_y - row_h,
               page_w - date_col_w, row_h, fill=0, stroke=1)
        cur_y -= row_h

    timeline_section('学　歴', data.get('education', []))
    timeline_section('職　歴', data.get('work', []))


# ===================================================================
# ページ2（免許・資格 / 志望動機 / 通勤・扶養 / 本人希望）
# ===================================================================
def draw_page2(c, data):
    margin_x = 10 * mm
    margin_y = 10 * mm
    page_w   = W - 2 * margin_x
    top      = H - margin_y
    cur_y    = top

    section_header_h = 7 * mm
    row_h    = 7 * mm
    date_col_w = 38 * mm

    def section_header(title):
        nonlocal cur_y
        c.setFillColorRGB(*HEADER_BG)
        c.rect(margin_x, cur_y - section_header_h,
               page_w, section_header_h, fill=1, stroke=0)
        c.setFillColorRGB(*HEADER_FG)
        c.setFont(GOTHIC, 8)
        c.drawCentredString(margin_x + page_w / 2,
                            cur_y - section_header_h + 2.5 * mm, title)
        cur_y -= section_header_h

    # 免許・資格
    section_header('免許・資格')
    licenses = data.get('licenses', [])
    for item in licenses:
        draw_cell(c, margin_x, cur_y - row_h, date_col_w, row_h,
                  value=item.get('date', ''), value_size=8, label_bg=LABEL_BG)
        draw_cell(c, margin_x + date_col_w, cur_y - row_h,
                  page_w - date_col_w, row_h,
                  value=item.get('text', ''), value_size=9)
        cur_y -= row_h

    # 志望動機
    section_header('志望の動機・特技・好きな学科等')
    motiv_h = 50 * mm
    c.setStrokeColorRGB(*GRID_GRAY)
    c.rect(margin_x, cur_y - motiv_h, page_w, motiv_h, fill=0, stroke=1)
    wrap_text(c, data.get('motivation', ''),
              margin_x + 2 * mm, cur_y - 5 * mm,
              page_w - 4 * mm, MINCHO, 9, 5.5 * mm)
    cur_y -= motiv_h

    # 通勤・扶養（4項目がすべて空なら丸ごと省略）
    commute           = data.get('commute', '').strip()
    dependents        = data.get('dependents', '').strip()
    spouse            = data.get('spouse', '').strip()
    spouse_obligation = data.get('spouseObligation', '').strip()
    show_commute_block = any([commute, dependents, spouse, spouse_obligation])

    if show_commute_block:
        section_header('通勤時間・扶養家族数（配偶者を除く）・配偶者・配偶者の扶養義務')
        row_h2 = 10 * mm
        col_w  = page_w / 4
        labels = ['通勤時間', '扶養家族数（配偶者除く）', '配偶者', '配偶者の扶養義務']
        vals   = [commute, dependents, spouse, spouse_obligation]
        for i, (lb, vl) in enumerate(zip(labels, vals)):
            draw_cell(c,
                      margin_x + col_w * i, cur_y - row_h2,
                      col_w, row_h2,
                      label=lb, value=vl, value_size=9, align='center',
                      label_bg=LABEL_BG)
        cur_y -= row_h2

    # 本人希望
    section_header('本人希望記入欄（特に給料・職種・勤務時間・勤務地・その他についての希望があれば記入）')
    hope_h = max(28 * mm, H - margin_y - (H - cur_y) - 12 * mm)
    c.setStrokeColorRGB(*GRID_GRAY)
    c.rect(margin_x, cur_y - hope_h, page_w, hope_h, fill=0, stroke=1)
    wrap_text(c, data.get('hope', ''),
              margin_x + 2 * mm, cur_y - 5 * mm,
              page_w - 4 * mm, MINCHO, 9, 5.5 * mm)
    cur_y -= hope_h


# ===================================================================
# メイン生成関数
# ===================================================================
def generate_resume_pdf(data: dict) -> bytes:
    buf = io.BytesIO()
    c   = canvas.Canvas(buf, pagesize=A4)

    # ページ1
    draw_page1(c, data)
    c.showPage()

    # ページ2
    draw_page2(c, data)
    c.save()

    return buf.getvalue()
