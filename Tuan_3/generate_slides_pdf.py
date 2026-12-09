import os
import subprocess
import markdown

def generate_pdf_from_md():
    md_path = "/Users/khach/Documents/HOBO/SOA/Tuan_3/btvn_tuan_3_api_review.md"
    pdf_path = "/Users/khach/Documents/HOBO/SOA/Tuan_3/btvn_tuan_3_api_review.pdf"
    html_path = md_path + ".tmp.html"

    with open(md_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Split markdown slides by ---
    raw_slides = content.split("\n---\n")

    slides_html = ""
    for i, slide_text in enumerate(raw_slides):
        slide_text = slide_text.strip()
        if not slide_text:
            continue
        
        # Convert markdown slide to HTML
        slide_body_html = markdown.markdown(
            slide_text,
            extensions=["tables", "fenced_code", "codehilite"]
        )

        is_cover = "SLIDE 1:" in slide_text or "BÁO CÁO REVIEW GITHUB REST API" in slide_text
        cover_class = " cover" if is_cover else ""
        
        slides_html += f"""
        <div class="slide{cover_class}">
            <div class="slide-content">
                {slide_body_html}
            </div>
            <div class="slide-footer">
                <span>SOA API Review - GitHub REST API v3</span>
                <span>Trang {i+1}/{len(raw_slides)}</span>
            </div>
        </div>
        """

    full_html = f"""<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <title>Báo cáo Review GitHub REST API - Slide Trình Chiếu</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Fira+Code:wght@400;500&display=swap');

        @page {{
            size: 297mm 210mm; /* A4 Landscape */
            margin: 0;
        }}

        * {{
            box-sizing: border-box;
            -webkit-print-color-adjust: exact;
        }}

        body {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            margin: 0;
            padding: 0;
            background-color: #0f172a;
            color: #1e293b;
        }}

        .slide {{
            width: 297mm;
            height: 210mm;
            padding: 18mm 22mm 15mm 22mm;
            page-break-after: always;
            break-after: page;
            background: #ffffff;
            position: relative;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            overflow: hidden;
        }}

        .slide.cover {{
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
            color: #ffffff;
            justify-content: center;
        }}

        .slide.cover h1, .slide.cover h2, .slide.cover p, .slide.cover li, .slide.cover strong {{
            color: #ffffff !important;
        }}

        .slide-content {{
            flex: 1;
        }}

        h1 {{
            font-size: 24px;
            font-weight: 800;
            color: #0f172a;
            border-bottom: 2px solid #2563eb;
            padding-bottom: 8px;
            margin-top: 0;
            margin-bottom: 16px;
        }}

        h2 {{
            font-size: 18px;
            font-weight: 700;
            color: #1d4ed8;
            margin-top: 0;
            margin-bottom: 14px;
        }}

        h3 {{
            font-size: 14px;
            font-weight: 600;
            color: #334155;
            margin-top: 12px;
            margin-bottom: 6px;
        }}

        p, li {{
            font-size: 13px;
            line-height: 1.5;
            color: #334155;
            margin-top: 4px;
            margin-bottom: 6px;
        }}

        ul {{
            padding-left: 20px;
            margin-top: 4px;
            margin-bottom: 12px;
        }}

        strong {{
            color: #0f172a;
        }}

        code {{
            font-family: 'Fira Code', monospace;
            font-size: 11.5px;
            background-color: #f1f5f9;
            color: #be123c;
            padding: 2px 6px;
            border-radius: 4px;
        }}

        pre {{
            background-color: #0f172a;
            color: #f8fafc;
            padding: 10px 14px;
            border-radius: 6px;
            font-family: 'Fira Code', monospace;
            font-size: 11px;
            line-height: 1.4;
            margin-top: 8px;
            margin-bottom: 12px;
            overflow-x: auto;
        }}

        pre code {{
            background-color: transparent;
            color: inherit;
            padding: 0;
        }}

        .slide-footer {{
            border-top: 1px solid #e2e8f0;
            padding-top: 8px;
            font-size: 11px;
            color: #64748b;
            display: flex;
            justify-content: space-between;
        }}

        .slide.cover .slide-footer {{
            border-top: 1px solid rgba(255, 255, 255, 0.1);
            color: #94a3b8;
        }}
    </style>
</head>
<body>
    {slides_html}
</body>
</html>"""

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(full_html)

    chrome_path = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    cmd = [
        chrome_path,
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        html_path
    ]

    subprocess.run(cmd, check=True)
    if os.path.exists(html_path):
        os.remove(html_path)

    print(f"Successfully generated PDF: {pdf_path}")

if __name__ == "__main__":
    generate_pdf_from_md()
