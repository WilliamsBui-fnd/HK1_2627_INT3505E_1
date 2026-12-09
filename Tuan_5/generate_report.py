from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "output" / "pdf" / "Bai_tap_tuan_5_Resource_Design.pdf"
WIDTH, HEIGHT = A4
NAVY = colors.HexColor("#0F172A")
BLUE = colors.HexColor("#2563EB")
TEAL = colors.HexColor("#0F766E")
CYAN = colors.HexColor("#06B6D4")
SLATE = colors.HexColor("#475569")
LIGHT = colors.HexColor("#F1F5F9")
MID = colors.HexColor("#CBD5E1")
WHITE = colors.white
RED = colors.HexColor("#B91C1C")
GREEN = colors.HexColor("#15803D")


def choose_font(paths):
    for path in paths:
        candidate = Path(path)
        if candidate.exists():
            return str(candidate)
    raise FileNotFoundError("Không tìm thấy font Unicode phù hợp.")


pdfmetrics.registerFont(
    TTFont(
        "Arial",
        choose_font(
            [
                "/System/Library/Fonts/Supplemental/Arial.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            ]
        ),
    )
)
pdfmetrics.registerFont(
    TTFont(
        "Arial-Bold",
        choose_font(
            [
                "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            ]
        ),
    )
)


STYLES = {
    "body": ParagraphStyle(
        "body",
        fontName="Arial",
        fontSize=9.3,
        leading=13,
        textColor=NAVY,
        alignment=TA_LEFT,
    ),
    "small": ParagraphStyle(
        "small",
        fontName="Arial",
        fontSize=7.7,
        leading=10.2,
        textColor=NAVY,
        alignment=TA_LEFT,
    ),
    "tiny": ParagraphStyle(
        "tiny",
        fontName="Arial",
        fontSize=6.8,
        leading=8.5,
        textColor=NAVY,
        alignment=TA_LEFT,
    ),
    "head": ParagraphStyle(
        "head",
        fontName="Arial-Bold",
        fontSize=8,
        leading=10,
        textColor=WHITE,
        alignment=TA_LEFT,
    ),
    "center": ParagraphStyle(
        "center",
        fontName="Arial",
        fontSize=8,
        leading=10,
        textColor=NAVY,
        alignment=TA_CENTER,
    ),
    "code": ParagraphStyle(
        "code",
        fontName="Arial",
        fontSize=7.4,
        leading=10,
        textColor=NAVY,
        backColor=LIGHT,
        borderPadding=7,
    ),
}


def p(text, style="body"):
    return Paragraph(text, STYLES[style])


def draw_header(pdf, page, title):
    pdf.setFillColor(NAVY)
    pdf.rect(0, HEIGHT - 27 * mm, WIDTH, 27 * mm, fill=1, stroke=0)
    pdf.setFillColor(CYAN)
    pdf.rect(0, HEIGHT - 27 * mm, 9 * mm, 27 * mm, fill=1, stroke=0)
    pdf.setFillColor(WHITE)
    pdf.setFont("Arial-Bold", 12.5)
    pdf.drawString(18 * mm, HEIGHT - 15.5 * mm, title)
    pdf.setFont("Arial", 7.5)
    pdf.drawRightString(WIDTH - 15 * mm, HEIGHT - 15.5 * mm, "SOA - TUẦN 5")
    pdf.setStrokeColor(MID)
    pdf.line(15 * mm, 15 * mm, WIDTH - 15 * mm, 15 * mm)
    pdf.setFillColor(SLATE)
    pdf.setFont("Arial", 7.5)
    pdf.drawString(15 * mm, 9.5 * mm, "Bùi Đình Cảnh - 24021392")
    pdf.drawRightString(WIDTH - 15 * mm, 9.5 * mm, str(page))


def section_title(pdf, text, x, y, color=BLUE):
    pdf.setFillColor(color)
    pdf.roundRect(x, y - 6 * mm, 4 * mm, 6 * mm, 1.5 * mm, fill=1, stroke=0)
    pdf.setFillColor(NAVY)
    pdf.setFont("Arial-Bold", 13)
    pdf.drawString(x + 7 * mm, y - 4.7 * mm, text)
    return y - 11 * mm


def draw_paragraph(pdf, text, x, y, width, style="body"):
    item = p(text, style)
    _, height = item.wrap(width, HEIGHT)
    item.drawOn(pdf, x, y - height)
    return y - height


def draw_table(pdf, data, widths, x, y, style="small", header=True, extra=None):
    rows = []
    for row_index, row in enumerate(data):
        row_style = "head" if header and row_index == 0 else style
        rows.append([cell if isinstance(cell, Paragraph) else p(str(cell), row_style) for cell in row])
    table = Table(rows, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    commands = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY if header else LIGHT),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE if header else NAVY),
        ("GRID", (0, 0), (-1, -1), 0.35, MID),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    if header and len(rows) > 1:
        commands.append(("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LIGHT]))
    if extra:
        commands.extend(extra)
    table.setStyle(TableStyle(commands))
    _, height = table.wrap(sum(widths), HEIGHT)
    table.drawOn(pdf, x, y - height)
    return y - height


def cover(pdf):
    pdf.setFillColor(NAVY)
    pdf.rect(0, 0, WIDTH, HEIGHT, fill=1, stroke=0)
    pdf.setFillColor(BLUE)
    pdf.circle(WIDTH + 10 * mm, HEIGHT - 10 * mm, 65 * mm, fill=1, stroke=0)
    pdf.setFillColor(TEAL)
    pdf.circle(-5 * mm, 32 * mm, 48 * mm, fill=1, stroke=0)
    pdf.setFillColor(CYAN)
    pdf.roundRect(22 * mm, HEIGHT - 54 * mm, 51 * mm, 9 * mm, 4.5 * mm, fill=1, stroke=0)
    pdf.setFillColor(NAVY)
    pdf.setFont("Arial-Bold", 7.5)
    pdf.drawCentredString(47.5 * mm, HEIGHT - 48.5 * mm, "SERVICE-ORIENTED ARCHITECTURE")
    pdf.setFillColor(WHITE)
    pdf.setFont("Arial-Bold", 30)
    pdf.drawString(22 * mm, HEIGHT - 91 * mm, "DATA MODELING")
    pdf.drawString(22 * mm, HEIGHT - 106 * mm, "& RESOURCE DESIGN")
    pdf.setFillColor(colors.HexColor("#BAE6FD"))
    pdf.setFont("Arial", 13)
    pdf.drawString(22 * mm, HEIGHT - 121 * mm, "Bài tập về nhà tuần 5 - Domain thư viện")
    pdf.setFillColor(colors.HexColor("#1E293B"))
    pdf.roundRect(22 * mm, HEIGHT - 191 * mm, WIDTH - 44 * mm, 48 * mm, 5 * mm, fill=1, stroke=0)
    pdf.setFillColor(WHITE)
    pdf.setFont("Arial-Bold", 11)
    pdf.drawString(31 * mm, HEIGHT - 157 * mm, "PHẠM VI BÀI NỘP")
    pdf.setFont("Arial", 9.5)
    lines = [
        "ERD 9 entity và 20 REST endpoint",
        "JSON Schema Draft 2020-12 cho Book, Member, Loan",
        "Flask API: offset/cursor, genre filter, multi-key sort",
        "31 automated tests và Postman collection",
    ]
    for index, line in enumerate(lines):
        pdf.setFillColor(CYAN)
        pdf.circle(32 * mm, HEIGHT - (167 + index * 6.5) * mm, 1.1 * mm, fill=1, stroke=0)
        pdf.setFillColor(WHITE)
        pdf.drawString(37 * mm, HEIGHT - (169 + index * 6.5) * mm, line)
    pdf.setFillColor(WHITE)
    pdf.setFont("Arial-Bold", 11)
    pdf.drawString(22 * mm, 47 * mm, "BÙI ĐÌNH CẢNH")
    pdf.setFont("Arial", 9)
    pdf.setFillColor(colors.HexColor("#BAE6FD"))
    pdf.drawString(22 * mm, 40 * mm, "Mã sinh viên: 24021392")
    pdf.drawString(22 * mm, 34 * mm, "Học phần: INT3505E_1")
    pdf.setFillColor(WHITE)
    pdf.setFont("Arial-Bold", 8)
    pdf.drawRightString(WIDTH - 22 * mm, 34 * mm, "OCTOBER 2026")
    pdf.showPage()


def overview_page(pdf):
    draw_header(pdf, 2, "01  PHẠM VI VÀ QUYẾT ĐỊNH THIẾT KẾ")
    y = HEIGHT - 38 * mm
    y = section_title(pdf, "Bối cảnh nghiệp vụ", 15 * mm, y)
    text = (
        "Hệ thống phục vụ độc giả tra cứu sách, theo dõi bản sao còn trong thư viện, "
        "mượn - trả sách và viết đánh giá. Mỗi sách thuộc một thể loại, có thể có nhiều tác giả; "
        "mỗi bản sao vật lý chỉ xuất hiện trong một lượt mượn đang hoạt động tại một thời điểm."
    )
    y = draw_paragraph(pdf, text, 15 * mm, y, WIDTH - 30 * mm)
    y -= 7 * mm
    data = [
        ["Yêu cầu", "Mô hình", "Quyết định API"],
        ["Sách có nhiều tác giả", "BOOK N:M AUTHOR qua BOOK_AUTHOR", "Nested pair; role nằm trên quan hệ"],
        ["Một đầu sách có nhiều bản sao", "BOOK 1:N BOOK_COPY", "Bản sao là child phụ thuộc sách"],
        ["Độc giả mượn nhiều bản sao", "MEMBER 1:N LOAN; LOAN 1:N LOAN_ITEM", "Loan là first-class resource"],
        ["Đánh giá gắn với sách và độc giả", "BOOK 1:N REVIEW; MEMBER 1:N REVIEW", "Tạo và đọc theo ngữ cảnh sách"],
    ]
    y = draw_table(pdf, data, [48 * mm, 58 * mm, 74 * mm], 15 * mm, y, "small")
    y -= 9 * mm
    y = section_title(pdf, "Nguyên tắc resource", 15 * mm, y, TEAL)
    bullets = [
        "Tên resource là danh từ số nhiều, chữ thường và dùng kebab-case.",
        "API representation độc lập database; ID có prefix và không lộ khóa nội bộ.",
        "Nested URL chỉ dùng khi cần ngữ cảnh parent hoặc quản lý một cặp N:M.",
        "Không lồng sâu quá hai cấp; loan được tách top-level để lọc theo member và status.",
        "Mọi collection có limit mặc định 20, tối đa 100 và thứ tự luôn có id làm tie-break.",
    ]
    for line in bullets:
        pdf.setFillColor(TEAL)
        pdf.circle(18 * mm, y - 2.3 * mm, 0.9 * mm, fill=1, stroke=0)
        y = draw_paragraph(pdf, line, 23 * mm, y, WIDTH - 41 * mm)
        y -= 2.5 * mm
    y -= 4 * mm
    y = section_title(pdf, "Boundary của domain", 15 * mm, y, BLUE)
    boundary = [
        ["Trong phạm vi", "Ngoài phạm vi"],
        ["Catalog sách, tác giả, thể loại, bản sao", "Thanh toán tiền phạt trực tuyến"],
        ["Độc giả, lượt mượn, chi tiết mượn, đánh giá", "Authentication và authorization"],
        ["Pagination, filtering, sorting và validation", "Thông báo email/SMS và recommendation"],
    ]
    draw_table(pdf, boundary, [90 * mm, 90 * mm], 15 * mm, y, "small")
    pdf.showPage()


def entity_oval(pdf, x, y, width, height, title, fields, stroke, fill):
    pdf.setFillColor(colors.HexColor("#CBD5E1"))
    pdf.setStrokeColor(colors.HexColor("#CBD5E1"))
    pdf.ellipse(x + 1.2 * mm, y - 1.2 * mm, x + width + 1.2 * mm, y + height - 1.2 * mm, fill=1, stroke=0)
    pdf.setFillColor(fill)
    pdf.setStrokeColor(stroke)
    pdf.setLineWidth(1.5)
    pdf.ellipse(x, y, x + width, y + height, fill=1, stroke=1)
    pdf.setStrokeColor(stroke)
    pdf.setLineWidth(0.55)
    pdf.line(x + 9 * mm, y + height / 2 + 1.4 * mm, x + width - 9 * mm, y + height / 2 + 1.4 * mm)
    pdf.setFillColor(stroke)
    pdf.setFont("Arial-Bold", 9.2)
    pdf.drawCentredString(x + width / 2, y + height / 2 + 5.5 * mm, title)
    pdf.setFillColor(NAVY)
    pdf.setFont("Arial", 6.1)
    first_y = y + height / 2 - 3.7 * mm
    for index, field in enumerate(fields):
        pdf.drawCentredString(x + width / 2, first_y - index * 4.1 * mm, field)


def relation(pdf, start, end):
    pdf.setStrokeColor(SLATE)
    pdf.setLineWidth(0.8)
    pdf.line(start[0], start[1], end[0], end[1])


def relation_markers(pdf, start, end, label_start, label_end):
    points = []
    for position, label in ((0.18, label_start), (0.82, label_end)):
        x = start[0] + (end[0] - start[0]) * position
        y = start[1] + (end[1] - start[1]) * position
        points.append((x, y, label))
    for x, y, label in points:
        pdf.setFillColor(WHITE)
        pdf.circle(x, y, 3.2 * mm, fill=1, stroke=0)
        pdf.setFillColor(SLATE)
        pdf.setFont("Arial-Bold", 7)
        pdf.drawCentredString(x, y - 1.2 * mm, label)


def erd_page(pdf):
    draw_header(pdf, 3, "02  ENTITY RELATIONSHIP DIAGRAM")
    pdf.setFillColor(SLATE)
    pdf.setFont("Arial", 8)
    pdf.drawString(15 * mm, HEIGHT - 35 * mm, "Mỗi hình bầu dục là một entity. PK = primary key, FK = foreign key; connector ghi cardinality 1/N.")
    pdf.setFillColor(colors.HexColor("#F8FAFC"))
    pdf.setStrokeColor(colors.HexColor("#E2E8F0"))
    pdf.roundRect(10 * mm, 27 * mm, WIDTH - 20 * mm, 220 * mm, 6 * mm, fill=1, stroke=1)
    x1, x2, x3 = 12 * mm, 74 * mm, 136 * mm
    bw, bh = 50 * mm, 32 * mm
    y1, y2, y3 = 196 * mm, 118 * mm, 40 * mm
    relations = [
        ((x1 + bw, y1 + bh / 2), (x2, y1 + bh / 2), "1", "N"),
        ((x2 + bw / 2, y1), (x2 + bw / 2, y2 + bh), "1", "N"),
        ((x2 + bw, y2 + bh / 2), (x3 + bw / 2, y1), "N", "1"),
        ((x2, y1 + bh / 2 - 4 * mm), (x1 + bw / 2, y2 + bh), "1", "N"),
        ((x2 + bw, y1 + bh / 2 - 4 * mm), (x3 + bw / 2, y2 + bh), "1", "N"),
        ((x3 + bw / 2, y2), (x3 + bw / 2, y3 + bh), "N", "1"),
        ((x1 + bw / 2, y2), (x1 + bw / 2, y3 + bh), "1", "N"),
        ((x1 + bw, y3 + bh / 2), (x2, y3 + bh / 2), "N", "1"),
        ((x2 + bw, y3 + bh / 2), (x3, y3 + bh / 2), "N", "1"),
    ]
    for start, end, _, _ in relations:
        relation(pdf, start, end)
    entity_oval(pdf, x1, y1, bw, bh, "GENRE", ["PK id | name", "slug UQ"], TEAL, colors.HexColor("#CCFBF1"))
    entity_oval(pdf, x2, y1, bw, bh, "BOOK", ["PK id | FK genre_id | title", "isbn UQ | price_vnd | stock"], BLUE, colors.HexColor("#DBEAFE"))
    entity_oval(pdf, x3, y1, bw, bh, "AUTHOR", ["PK id | name | bio"], TEAL, colors.HexColor("#CCFBF1"))
    entity_oval(pdf, x1, y2, bw, bh, "BOOK_COPY", ["PK id | FK book_id | barcode UQ", "condition | status"], BLUE, colors.HexColor("#DBEAFE"))
    entity_oval(pdf, x2, y2, bw, bh, "BOOK_AUTHOR", ["PK/FK book_id | PK/FK author_id", "role"], colors.HexColor("#7C3AED"), colors.HexColor("#EDE9FE"))
    entity_oval(pdf, x3, y2, bw, bh, "REVIEW", ["PK id | FK book_id | FK member_id", "rating | content | created_at"], colors.HexColor("#7C3AED"), colors.HexColor("#EDE9FE"))
    entity_oval(pdf, x1, y3, bw, bh, "LOAN_ITEM", ["PK id | FK loan_id | FK copy_id", "borrowed_at | due_at | returned_at"], TEAL, colors.HexColor("#CCFBF1"))
    entity_oval(pdf, x2, y3, bw, bh, "LOAN", ["PK id | FK member_id", "status | created_at"], BLUE, colors.HexColor("#DBEAFE"))
    entity_oval(pdf, x3, y3, bw, bh, "MEMBER", ["PK id | full_name | email UQ", "status | joined_at"], TEAL, colors.HexColor("#CCFBF1"))
    for start, end, label_start, label_end in relations:
        relation_markers(pdf, start, end, label_start, label_end)
    pdf.showPage()


ENDPOINTS = [
    (1, "GET", "/api/v1/books", "Danh sách sách; filter, sort và pagination"),
    (2, "POST", "/api/v1/books", "Tạo đầu sách mới"),
    (3, "GET", "/api/v1/books/{bookId}", "Chi tiết một sách"),
    (4, "PATCH", "/api/v1/books/{bookId}", "Cập nhật một phần thông tin sách"),
    (5, "GET", "/api/v1/books/{bookId}/authors", "Danh sách tác giả của sách"),
    (6, "POST", "/api/v1/books/{bookId}/authors", "Gắn tác giả và role vào sách"),
    (7, "DELETE", "/api/v1/books/{bookId}/authors/{authorId}", "Gỡ quan hệ sách - tác giả"),
    (8, "GET", "/api/v1/books/{bookId}/reviews", "Danh sách đánh giá theo sách"),
    (9, "POST", "/api/v1/books/{bookId}/reviews", "Tạo đánh giá cho sách"),
    (10, "GET", "/api/v1/authors", "Danh sách tác giả"),
    (11, "POST", "/api/v1/authors", "Tạo tác giả"),
    (12, "GET", "/api/v1/authors/{authorId}", "Chi tiết tác giả"),
    (13, "GET", "/api/v1/authors/{authorId}/books", "Điều hướng từ tác giả sang sách"),
    (14, "GET", "/api/v1/members", "Danh sách độc giả"),
    (15, "POST", "/api/v1/members", "Đăng ký độc giả"),
    (16, "GET", "/api/v1/members/{memberId}", "Chi tiết độc giả"),
    (17, "GET", "/api/v1/loans", "Tra cứu lượt mượn theo member/status"),
    (18, "POST", "/api/v1/loans", "Tạo lượt mượn từ các copyId"),
    (19, "GET", "/api/v1/loans/{loanId}", "Chi tiết lượt mượn và từng item"),
    (20, "PATCH", "/api/v1/loans/{loanId}", "Gia hạn hoặc ghi nhận trả sách"),
]


def endpoint_page(pdf, page, subset, title, note):
    draw_header(pdf, page, title)
    y = HEIGHT - 38 * mm
    y = draw_paragraph(pdf, note, 15 * mm, y, WIDTH - 30 * mm)
    y -= 7 * mm
    data = [["#", "Method", "URI", "Mục đích"]]
    data.extend(subset)
    colors_by_method = {"GET": BLUE, "POST": GREEN, "PATCH": colors.HexColor("#A16207"), "DELETE": RED}
    extra = []
    for row_index, row in enumerate(subset, 1):
        extra.append(("TEXTCOLOR", (1, row_index), (1, row_index), colors_by_method[row[1]]))
        extra.append(("FONTNAME", (1, row_index), (1, row_index), "Arial-Bold"))
    y = draw_table(pdf, data, [8 * mm, 18 * mm, 74 * mm, 80 * mm], 15 * mm, y, "small", True, extra)
    if page == 5:
        y -= 9 * mm
        y = section_title(pdf, "Lý do chọn nested và top-level", 15 * mm, y, TEAL)
        rationale = [
            ["Quan hệ", "URI chính", "Lý do"],
            ["Book - Author", "/books/{id}/authors", "N:M có role trên từng cặp; nested pair giúp quản lý liên kết."],
            ["Book - Review", "/books/{id}/reviews", "Review phụ thuộc ngữ cảnh sách và mất ý nghĩa khi sách bị xóa."],
            ["Author - Book", "/authors/{id}/books", "Endpoint điều hướng đọc; không tạo thêm ownership."],
            ["Member - Loan", "/loans?memberId=...", "Loan có lifecycle và truy vấn đa chiều nên là top-level resource."],
        ]
        draw_table(pdf, rationale, [38 * mm, 54 * mm, 88 * mm], 15 * mm, y, "tiny")
    pdf.showPage()


def schema_page(pdf):
    draw_header(pdf, 6, "04  JSON SCHEMA - 3 RESOURCE CHÍNH")
    y = HEIGHT - 38 * mm
    y = draw_paragraph(
        pdf,
        "Ba schema dùng JSON Schema Draft 2020-12, đóng representation bằng additionalProperties=false và dùng format chuẩn cho date/date-time/email.",
        15 * mm,
        y,
        WIDTH - 30 * mm,
    )
    y -= 7 * mm
    data = [
        ["Resource", "Required fields", "Ràng buộc nổi bật"],
        ["Book", "id, title, isbn, genre, authors, price, stock, inStock, publishedAt, createdAt", "ID prefix book_; ISBN 13 số; authors >= 1; amount >= 0; currency = VND"],
        ["Member", "id, fullName, email, status, joinedAt", "ID prefix member_; email format; status thuộc active/suspended/closed"],
        ["Loan", "id, member, items, status, createdAt", "items >= 1; copyId prefix; returnedAt nullable; status enum"],
    ]
    y = draw_table(pdf, data, [29 * mm, 75 * mm, 76 * mm], 15 * mm, y, "small")
    y -= 3 * mm
    y = section_title(pdf, "Ví dụ Book representation", 15 * mm, y, BLUE)
    example = (
        '{<br/>'
        '&nbsp;&nbsp;"id": "book_3", "title": "Designing Data-Intensive Applications",<br/>'
        '&nbsp;&nbsp;"isbn": "9781449373320",<br/>'
        '&nbsp;&nbsp;"genre": {"id": "genre_1", "name": "Công nghệ", "slug": "tech"},<br/>'
        '&nbsp;&nbsp;"authors": [{"id": "author_4", "name": "Martin Kleppmann", "role": "lead"}],<br/>'
        '&nbsp;&nbsp;"price": {"amount": 650000, "currency": "VND"},<br/>'
        '&nbsp;&nbsp;"stock": 4, "inStock": true,<br/>'
        '&nbsp;&nbsp;"publishedAt": "2017-03-16", "createdAt": "2026-01-03T08:00:00Z"<br/>'
        '}'
    )
    y = draw_paragraph(pdf, example, 15 * mm, y, WIDTH - 30 * mm, "code")
    y -= 5 * mm
    y = section_title(pdf, "Tách API model khỏi database", 15 * mm, y, TEAL)
    points = [
        "price_vnd thành price.amount + price.currency; genre_id và book_author thành object liên quan.",
        "ID public có prefix; field nội bộ không xuất hiện; inStock được tính từ stock.",
    ]
    for line in points:
        pdf.setFillColor(TEAL)
        pdf.circle(18 * mm, y - 2.3 * mm, 0.9 * mm, fill=1, stroke=0)
        y = draw_paragraph(pdf, line, 23 * mm, y, WIDTH - 41 * mm, "small")
        y -= 0.5 * mm
    pdf.showPage()


def pagination_page(pdf):
    draw_header(pdf, 7, "05  PAGINATION, FILTERING VÀ SORTING")
    y = HEIGHT - 38 * mm
    data = [
        ["Strategy", "Request", "Response metadata", "Use case"],
        ["Offset", "?strategy=offset&offset=20&limit=10", "offset, limit, total, hasMore, nextOffset", "Trang quản trị cần tổng và nhảy vị trí"],
        ["Cursor", "?strategy=cursor&limit=10&cursor=...", "limit, hasMore, nextCursor", "Feed lớn hoặc dữ liệu thay đổi"],
    ]
    y = draw_table(pdf, data, [23 * mm, 59 * mm, 56 * mm, 42 * mm], 15 * mm, y, "tiny")
    y -= 8 * mm
    y = section_title(pdf, "Composite cursor", 15 * mm, y, BLUE)
    y = draw_paragraph(
        pdf,
        "Với sort=-price,title, server thực thi ORDER BY price_vnd DESC, title ASC, id ASC. Cursor lưu đủ ba giá trị; id được tự động thêm làm khóa duy nhất. Điều kiện trang kế tiếp là phép so sánh từ điển theo đúng chiều của từng khóa.",
        15 * mm,
        y,
        WIDTH - 30 * mm,
    )
    y -= 4 * mm
    cursor = (
        '{"version":1,<br/>'
        '&nbsp;"sort":[["price","desc"],["title","asc"],["id","asc"]],<br/>'
        '&nbsp;"genre":"tech",<br/>'
        '&nbsp;"values":[520000,"The Pragmatic Programmer",2]}'
    )
    y = draw_paragraph(pdf, cursor, 15 * mm, y, WIDTH - 30 * mm, "code")
    y -= 9 * mm
    y = section_title(pdf, "Validation contract", 15 * mm, y, TEAL)
    validation = [
        ["Input", "Quy tắc", "Kết quả lỗi"],
        ["strategy", "offset hoặc cursor", "invalid_strategy"],
        ["limit", "Số nguyên 1..100", "invalid_integer / out_of_range"],
        ["sort", "Whitelist: id, title, price, stock, genre, publishedAt, createdAt", "invalid_sort / duplicate_sort"],
        ["genre/category", "Slug hoặc category ID; hai filter loại trừ nhau", "invalid_genre / incompatible_parameter"],
        ["cursor", "Base64url JSON; phải khớp sort và toàn bộ filter", "invalid_cursor / cursor_mismatch"],
    ]
    y = draw_table(pdf, validation, [29 * mm, 100 * mm, 51 * mm], 15 * mm, y, "tiny")
    y -= 8 * mm
    y = section_title(pdf, "Query mẫu", 15 * mm, y, BLUE)
    query = "GET /api/v1/books?strategy=cursor&amp;limit=5&amp;genre=tech&amp;sort=-price,title"
    draw_paragraph(pdf, query, 15 * mm, y, WIDTH - 30 * mm, "code")
    pdf.showPage()


def validation_page(pdf):
    draw_header(pdf, 8, "06  KIỂM THỬ VÀ DANH MỤC BÀI NỘP")
    y = HEIGHT - 38 * mm
    y = section_title(pdf, "Kết quả kiểm thử", 15 * mm, y, GREEN)
    tests = [
        ["Nhóm", "Tình huống được kiểm tra", "Kết quả"],
        ["Offset", "offset, limit, total, nextOffset", "PASS"],
        ["Cursor", "Duyệt 15 sách qua nhiều trang; không trùng, không thiếu khi giá bằng nhau", "PASS"],
        ["Filter + sort", "genre không phân biệt hoa thường; -price,title đúng thứ tự", "PASS"],
        ["Cursor binding", "Đổi sort hoặc genre giữa hai trang bị từ chối", "PASS"],
        ["Lab 1 CRUD", "Book, Author, Category, User, Review và các relationship route", "PASS"],
        ["Validation", "Cursor lỗi, sort lạ, limit ngoài 1..100, param không tương thích", "PASS"],
        ["Schema", "14 schema hợp lệ; Book response validate thành công", "PASS"],
    ]
    extra = [("TEXTCOLOR", (2, 1), (2, -1), GREEN), ("FONTNAME", (2, 1), (2, -1), "Arial-Bold")]
    y = draw_table(pdf, tests, [31 * mm, 124 * mm, 25 * mm], 15 * mm, y, "small", True, extra)
    y -= 10 * mm
    y = section_title(pdf, "Danh mục file", 15 * mm, y, BLUE)
    files = [
        ["File", "Vai trò"],
        ["app.py", "Application factory, blueprint registration và structured error handlers"],
        ["models.py", "5 entity, junction N:M có metadata và dữ liệu seed"],
        ["routes/*.py", "CRUD và relationship endpoints của Lab 1"],
        ["pagination.py", "Offset, composite cursor, filter và multi-key sort của Lab 2"],
        ["schemas/*.json", "Request validation và 3 resource schema theo Draft 2020-12"],
        ["test_app.py", "31 automated tests bằng unittest và jsonschema"],
        ["postman/Bookstore_Week5.postman_collection.json", "19 request mẫu kèm Postman tests"],
        ["output/pdf/Bai_tap_tuan_5_Resource_Design.pdf", "ERD, URL list và giải thích thiết kế"],
    ]
    y = draw_table(pdf, files, [74 * mm, 106 * mm], 15 * mm, y, "small")
    y -= 10 * mm
    y = section_title(pdf, "Lệnh xác minh", 15 * mm, y, TEAL)
    command = "python3 -m unittest -v test_app.py"
    y = draw_paragraph(pdf, command, 15 * mm, y, WIDTH - 30 * mm, "code")
    pdf.showPage()


def build():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    pdf = canvas.Canvas(str(OUTPUT), pagesize=A4, pageCompression=1)
    pdf.setTitle("Bài tập tuần 5 - Data Modeling & Resource Design")
    pdf.setAuthor("Bùi Đình Cảnh - 24021392")
    pdf.setSubject("SOA Week 5 Homework")
    cover(pdf)
    overview_page(pdf)
    erd_page(pdf)
    endpoint_page(
        pdf,
        4,
        ENDPOINTS[:10],
        "03  RESOURCE SET VÀ URL LIST - PHẦN 1",
        "Endpoint dùng JSON representation nhất quán; POST trả 201 + Location, DELETE trả 204, lỗi validation trả 400/422.",
    )
    endpoint_page(
        pdf,
        5,
        ENDPOINTS[10:],
        "03  RESOURCE SET VÀ URL LIST - PHẦN 2",
        "Các collection endpoint đều có limit. Loans là top-level để hỗ trợ nhiều chiều truy vấn mà không tạo URL lồng sâu.",
    )
    schema_page(pdf)
    pagination_page(pdf)
    validation_page(pdf)
    pdf.save()
    print(OUTPUT)


if __name__ == "__main__":
    build()
