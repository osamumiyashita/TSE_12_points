import markdown2
from weasyprint import HTML, CSS
import os
import re

def preprocess_markdown(content):
    """Preprocess markdown content to fix formatting issues"""
    # Fix escaped underscores in code blocks
    content = re.sub(r'\\\_', '_', content)
    
    # Fix escaped brackets in code blocks
    content = re.sub(r'\\\[', '[', content)
    content = re.sub(r'\\\]', ']', content)
    
    # Fix escaped asterisks in tables
    content = re.sub(r'\\\*\\\*', '**', content)
    
    # Fix &nbsp; entities
    content = re.sub(r'\\&nbsp;', '&nbsp;', content)
    
    return content

def markdown_to_pdf(md_file_path, pdf_output_path):
    """Convert markdown file to PDF with custom styling"""
    
    # Read the markdown file
    with open(md_file_path, 'r', encoding='utf-8') as f:
        md_content = f.read()
    
    # Preprocess the markdown content
    md_content = preprocess_markdown(md_content)
    
    # Convert markdown to HTML with extensions
    html_content = markdown2.markdown(
        md_content, 
        extras=[
            'tables', 
            'fenced-code-blocks', 
            'header-ids',
            'strike',
            'footnotes',
            'smarty-pants',
            'code-friendly'
        ]
    )
    
    # Add HTML structure with better formatting
    full_html = f"""
    <!DOCTYPE html>
    <html lang="ja">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>エージェント構築実践ガイド | A practical guide to building agents</title>
    </head>
    <body>
        {html_content}
    </body>
    </html>
    """
    
    # Define custom CSS for better PDF formatting
    css_content = """
    @page {
        size: A4;
        margin: 2.5cm 2cm 2.5cm 2cm;
        @bottom-right {
            content: counter(page);
            font-size: 10px;
            color: #666;
        }
    }
    
    body {
        font-family: 'Noto Sans JP', 'Helvetica Neue', Arial, sans-serif;
        font-size: 11pt;
        line-height: 1.6;
        color: #333;
        text-align: justify;
    }
    
    h1 {
        font-size: 24pt;
        font-weight: bold;
        color: #1a1a1a;
        margin-top: 30px;
        margin-bottom: 20px;
        page-break-after: avoid;
        border-bottom: 3px solid #366092;
        padding-bottom: 10px;
    }
    
    h2 {
        font-size: 18pt;
        font-weight: bold;
        color: #2c2c2c;
        margin-top: 25px;
        margin-bottom: 15px;
        page-break-after: avoid;
        border-bottom: 2px solid #5a8ab9;
        padding-bottom: 8px;
    }
    
    h3 {
        font-size: 14pt;
        font-weight: bold;
        color: #3c3c3c;
        margin-top: 20px;
        margin-bottom: 12px;
        page-break-after: avoid;
    }
    
    p {
        margin-bottom: 12px;
        text-align: justify;
    }
    
    strong {
        font-weight: bold;
        color: #1a1a1a;
    }
    
    em {
        font-style: italic;
    }
    
    /* Tables */
    table {
        width: 100%;
        border-collapse: collapse;
        margin: 20px 0;
        page-break-inside: avoid;
    }
    
    th, td {
        border: 1px solid #ddd;
        padding: 10px;
        text-align: left;
    }
    
    th {
        background-color: #f0f4f8;
        font-weight: bold;
        color: #2c2c2c;
    }
    
    tr:nth-child(even) {
        background-color: #f9f9f9;
    }
    
    /* Code blocks */
    pre {
        background-color: #f5f5f5;
        border: 1px solid #ddd;
        border-radius: 4px;
        padding: 15px;
        font-family: 'Courier New', Consolas, monospace;
        font-size: 10pt;
        line-height: 1.4;
        overflow-x: auto;
        page-break-inside: avoid;
        margin: 15px 0;
    }
    
    code {
        font-family: 'Courier New', Consolas, monospace;
        font-size: 10pt;
        background-color: #f0f0f0;
        padding: 2px 4px;
        border-radius: 2px;
    }
    
    pre code {
        background-color: transparent;
        padding: 0;
    }
    
    /* Lists */
    ul, ol {
        margin-left: 25px;
        margin-bottom: 12px;
    }
    
    li {
        margin-bottom: 6px;
    }
    
    /* Blockquotes */
    blockquote {
        border-left: 4px solid #366092;
        padding-left: 15px;
        margin: 15px 0;
        color: #555;
        font-style: italic;
    }
    
    /* Horizontal rules */
    hr {
        border: none;
        border-top: 2px solid #e0e0e0;
        margin: 25px 0;
    }
    
    /* Links */
    a {
        color: #366092;
        text-decoration: none;
    }
    
    a:hover {
        text-decoration: underline;
    }
    
    /* Page numbers div */
    div[style*="text-align: right"] {
        text-align: right;
        font-size: 10pt;
        color: #666;
        margin: 10px 0;
        padding-top: 10px;
        border-top: 1px solid #e0e0e0;
    }
    
    /* Special formatting for Japanese/English parallel text */
    p:lang(ja) {
        font-family: 'Noto Sans JP', 'Yu Gothic', sans-serif;
    }
    
    /* Improve readability */
    @media print {
        body {
            font-size: 10pt;
        }
        
        h1 {
            page-break-before: always;
        }
        
        h1:first-child {
            page-break-before: avoid;
        }
    }
    """
    
    # Create PDF
    print("Converting markdown to PDF...")
    html = HTML(string=full_html)
    css = CSS(string=css_content)
    
    # Generate PDF
    html.write_pdf(pdf_output_path, stylesheets=[css])
    
    print(f"PDF created successfully at: {pdf_output_path}")
    return pdf_output_path

def main():
    # Input and output paths
    md_file_path = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\docs\openai_guide\integrated_complete_guide.md"
    pdf_output_path = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\docs\openai_guide\integrated_complete_guide.pdf"
    
    try:
        # Convert markdown to PDF
        markdown_to_pdf(md_file_path, pdf_output_path)
        
        print("\n✅ Conversion completed successfully!")
        print(f"📄 PDF file location:\n{pdf_output_path}")
        
        # Get file size
        file_size = os.path.getsize(pdf_output_path)
        print(f"📊 File size: {file_size / 1024:.2f} KB")
        
    except Exception as e:
        print(f"❌ Error during conversion: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()