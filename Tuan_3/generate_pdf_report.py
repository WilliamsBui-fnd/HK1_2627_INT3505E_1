import os
import subprocess
import markdown

CSS_STYLE = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Fira+Code:wght@400;500&display=swap');

@page {
    size: A4 portrait;
    margin: 20mm 18mm 20mm 18mm;
}

* {
    box-sizing: border-box;
    -webkit-print-color-adjust: exact;
}

body {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    font-size: 13px;
    line-height: 1.6;
    color: #1e293b;
    background-color: #ffffff;
    margin: 0;
    padding: 0;
}

h1 {
    font-size: 22px;
    font-weight: 800;
    color: #0f172a;
    border-bottom: 2px solid #2563eb;
    padding-bottom: 8px;
    margin-top: 0;
    margin-bottom: 16px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

h2 {
    font-size: 16px;
    font-weight: 700;
    color: #1d4ed8;
    background-color: #eff6ff;
    padding: 8px 12px;
    border-left: 4px solid #2563eb;
    margin-top: 24px;
    margin-bottom: 12px;
    border-radius: 0 4px 4px 0;
}

h3 {
    font-size: 14px;
    font-weight: 600;
    color: #0f172a;
    margin-top: 16px;
    margin-bottom: 8px;
}

p, li {
    margin-top: 4px;
    margin-bottom: 6px;
    color: #334155;
}

ul {
    padding-left: 20px;
    margin-top: 4px;
    margin-bottom: 10px;
}

li {
    margin-bottom: 4px;
}

strong {
    color: #0f172a;
}

code {
    font-family: 'Fira Code', 'Courier New', Courier, monospace;
    font-size: 12px;
    background-color: #f1f5f9;
    color: #be123c;
    padding: 2px 6px;
    border-radius: 4px;
    border: 1px solid #e2e8f0;
}

pre {
    background-color: #0f172a;
    color: #f8fafc;
    padding: 12px 16px;
    border-radius: 6px;
    overflow-x: auto;
    font-family: 'Fira Code', 'Courier New', Courier, monospace;
    font-size: 11.5px;
    line-height: 1.5;
    margin-top: 10px;
    margin-bottom: 12px;
}

pre code {
    background-color: transparent;
    color: inherit;
    padding: 0;
    border: none;
}

blockquote {
    background-color: #f8fafc;
    border-left: 4px solid #64748b;
    margin: 12px 0;
    padding: 8px 16px;
    color: #475569;
}

hr {
    border: 0;
    height: 1px;
    background: #e2e8f0;
    margin: 20px 0;
}
"""

def convert_md_to_pdf():
    md_filepath = "/Users/khach/Documents/HOBO/SOA/Tuan_3/btvn_tuan_3_api_review.md"
    output_pdf_path = "/Users/khach/Documents/HOBO/SOA/Tuan_3/btvn_tuan_3_api_review.pdf"

    with open(md_filepath, "r", encoding="utf-8") as f:
        md_content = f.read()

    html_content = markdown.markdown(
        md_content,
        extensions=["tables", "fenced_code", "codehilite"]
    )

    full_html = f"""<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <title>Báo cáo Review GitHub REST API</title>
    <style>
    {CSS_STYLE}
    </style>
</head>
<body>
    {html_content}
</body>
</html>"""

    temp_html_path = md_filepath + ".tmp.html"
    with open(temp_html_path, "w", encoding="utf-8") as f:
        f.write(full_html)

    chrome_path = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    cmd = [
        chrome_path,
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={output_pdf_path}",
        temp_html_path
    ]

    subprocess.run(cmd, check=True)
    if os.path.exists(temp_html_path):
        os.remove(temp_html_path)

    print(f"Successfully generated PDF: {output_pdf_path}")

if __name__ == "__main__":
    convert_md_to_pdf()
