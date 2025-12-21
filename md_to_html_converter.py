import markdown2
import os
import re

def preprocess_markdown(content):
    """Preprocess markdown content to fix formatting issues"""
    # Fix escaped underscores
    content = re.sub(r'\\\_', '_', content)
    
    # Fix escaped brackets
    content = re.sub(r'\\\[', '[', content)
    content = re.sub(r'\\\]', ']', content)
    
    # Fix escaped asterisks
    content = re.sub(r'\\\*\\\*', '**', content)
    
    # Fix &nbsp; entities
    content = re.sub(r'\\&nbsp;', '&nbsp;', content)
    
    return content

def markdown_to_html(md_file_path, html_output_path):
    """Convert markdown file to styled HTML that can be printed to PDF"""
    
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
    
    # Create full HTML document with print-optimized CSS
    full_html = f"""<!DOCTYPE html>
<html lang="ja">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>エージェント構築実践ガイド | A practical guide to building agents</title>
    <style>
        /* Reset and base styles */
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        /* Print settings */
        @page {{
            size: A4;
            margin: 20mm 15mm 20mm 15mm;
        }}
        
        @media print {{
            body {{
                font-size: 10pt !important;
            }}
            
            h1 {{
                page-break-before: always;
                page-break-after: avoid;
            }}
            
            h1:first-child {{
                page-break-before: avoid;
            }}
            
            h2, h3 {{
                page-break-after: avoid;
            }}
            
            table, pre, blockquote {{
                page-break-inside: avoid;
            }}
            
            .page-number {{
                display: none;
            }}
        }}
        
        /* Body styles */
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans JP', 'Yu Gothic', 'Helvetica Neue', Arial, sans-serif;
            font-size: 11pt;
            line-height: 1.7;
            color: #333;
            max-width: 900px;
            margin: 0 auto;
            padding: 40px 20px;
            background: white;
        }}
        
        /* Headings */
        h1 {{
            font-size: 28pt;
            font-weight: bold;
            color: #1a1a1a;
            margin: 40px 0 25px 0;
            padding-bottom: 12px;
            border-bottom: 3px solid #366092;
        }}
        
        h2 {{
            font-size: 20pt;
            font-weight: bold;
            color: #2c2c2c;
            margin: 35px 0 20px 0;
            padding-bottom: 8px;
            border-bottom: 2px solid #5a8ab9;
        }}
        
        h3 {{
            font-size: 16pt;
            font-weight: bold;
            color: #3c3c3c;
            margin: 25px 0 15px 0;
        }}
        
        /* Paragraphs */
        p {{
            margin-bottom: 15px;
            text-align: justify;
        }}
        
        strong {{
            font-weight: bold;
            color: #1a1a1a;
        }}
        
        em {{
            font-style: italic;
        }}
        
        /* Tables */
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 25px 0;
            font-size: 10pt;
        }}
        
        th, td {{
            border: 1px solid #ddd;
            padding: 12px;
            text-align: left;
        }}
        
        th {{
            background-color: #f0f4f8;
            font-weight: bold;
            color: #2c2c2c;
        }}
        
        tr:nth-child(even) {{
            background-color: #f9f9f9;
        }}
        
        /* Code blocks */
        pre {{
            background-color: #f8f8f8;
            border: 1px solid #e0e0e0;
            border-radius: 4px;
            padding: 15px;
            font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
            font-size: 9pt;
            line-height: 1.4;
            overflow-x: auto;
            margin: 20px 0;
        }}
        
        code {{
            font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
            font-size: 9pt;
            background-color: #f0f0f0;
            padding: 2px 5px;
            border-radius: 3px;
        }}
        
        pre code {{
            background-color: transparent;
            padding: 0;
        }}
        
        /* Lists */
        ul, ol {{
            margin-left: 30px;
            margin-bottom: 15px;
        }}
        
        li {{
            margin-bottom: 8px;
        }}
        
        /* Blockquotes */
        blockquote {{
            border-left: 4px solid #366092;
            padding-left: 20px;
            margin: 20px 0;
            color: #555;
            font-style: italic;
            background-color: #f9f9f9;
            padding: 15px 20px;
        }}
        
        /* Horizontal rules */
        hr {{
            border: none;
            border-top: 2px solid #e0e0e0;
            margin: 30px 0;
        }}
        
        /* Links */
        a {{
            color: #366092;
            text-decoration: none;
        }}
        
        a:hover {{
            text-decoration: underline;
        }}
        
        /* Page number divs */
        div[style*="text-align: right"] {{
            text-align: right;
            font-size: 10pt;
            color: #666;
            margin: 15px 0;
            padding-top: 10px;
            border-top: 1px solid #e0e0e0;
        }}
        
        /* Special styles for bilingual content */
        .japanese {{
            font-family: 'Noto Sans JP', 'Yu Gothic', 'Hiragino Sans', sans-serif;
        }}
        
        /* Print button */
        .print-button {{
            position: fixed;
            top: 20px;
            right: 20px;
            background-color: #366092;
            color: white;
            padding: 12px 24px;
            border: none;
            border-radius: 5px;
            font-size: 14pt;
            cursor: pointer;
            box-shadow: 0 2px 5px rgba(0,0,0,0.2);
            z-index: 1000;
        }}
        
        .print-button:hover {{
            background-color: #2a4d6f;
        }}
        
        @media print {{
            .print-button {{
                display: none;
            }}
        }}
        
        /* Title page styling */
        .title-page {{
            text-align: center;
            padding: 100px 20px;
            page-break-after: always;
        }}
        
        .title-page h1 {{
            border: none;
            font-size: 36pt;
            margin-bottom: 20px;
        }}
        
        .title-page .subtitle {{
            font-size: 24pt;
            color: #555;
            margin-bottom: 50px;
        }}
        
        .title-page .author {{
            font-size: 18pt;
            color: #666;
        }}
    </style>
    <script>
        function printDocument() {{
            window.print();
        }}
    </script>
</head>
<body>
    <button class="print-button" onclick="printDocument()">📄 Print to PDF</button>
    
    <div class="content">
        {html_content}
    </div>
    
    <script>
        // Add smooth scrolling
        document.querySelectorAll('a[href^="#"]').forEach(anchor => {{
            anchor.addEventListener('click', function (e) {{
                e.preventDefault();
                const target = document.querySelector(this.getAttribute('href'));
                if (target) {{
                    target.scrollIntoView({{
                        behavior: 'smooth',
                        block: 'start'
                    }});
                }}
            }});
        }});
        
        // Add syntax highlighting classes
        document.querySelectorAll('pre code').forEach((block) => {{
            // Try to detect language from class or content
            const className = block.className;
            if (className.includes('python') || block.textContent.includes('def ') || block.textContent.includes('import ')) {{
                block.classList.add('language-python');
            }}
        }});
    </script>
</body>
</html>"""
    
    # Write HTML file
    with open(html_output_path, 'w', encoding='utf-8') as f:
        f.write(full_html)
    
    print(f"HTML file created successfully at: {html_output_path}")
    return html_output_path

def main():
    # Input and output paths
    md_file_path = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\docs\openai_guide\integrated_complete_guide.md"
    html_output_path = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\docs\openai_guide\integrated_complete_guide.html"
    
    try:
        # Convert markdown to HTML
        output_path = markdown_to_html(md_file_path, html_output_path)
        
        print("\n✅ Conversion completed successfully!")
        print(f"📄 HTML file location:\n{output_path}")
        
        # Get file size
        file_size = os.path.getsize(output_path)
        print(f"📊 File size: {file_size / 1024:.2f} KB")
        
        print("\n📌 Instructions to create PDF:")
        print("1. Open the HTML file in your web browser (Chrome, Edge, Firefox)")
        print("2. Click the 'Print to PDF' button in the top-right corner")
        print("3. Or press Ctrl+P and select 'Save as PDF' as the printer")
        print("4. Choose your preferred settings and save the PDF")
        
    except Exception as e:
        print(f"❌ Error during conversion: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()