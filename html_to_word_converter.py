import os
import re
from bs4 import BeautifulSoup
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
import glob

class HTMLToWordConverter:
    def __init__(self):
        self.doc = Document()
        self.footnote_counter = 0
        self.footnotes = []
        self.current_section = [0, 0, 0]  # For 1.1.1 style numbering
        
        # Set up styles
        self._setup_styles()
    
    def _setup_styles(self):
        """Set up document styles"""
        # Normal style
        style = self.doc.styles['Normal']
        style.font.name = 'MS Mincho'
        style.font.size = Pt(10.5)
        
        # Heading 1
        style = self.doc.styles['Heading 1']
        style.font.name = 'MS Gothic'
        style.font.size = Pt(16)
        style.font.bold = True
        
        # Heading 2
        style = self.doc.styles['Heading 2']
        style.font.name = 'MS Gothic'
        style.font.size = Pt(14)
        style.font.bold = True
        
        # Heading 3
        style = self.doc.styles['Heading 3']
        style.font.name = 'MS Gothic'
        style.font.size = Pt(12)
        style.font.bold = True
    
    def _get_section_number(self, level):
        """Generate section number like 1.1.1"""
        if level == 1:
            self.current_section[0] += 1
            self.current_section[1] = 0
            self.current_section[2] = 0
            return str(self.current_section[0])
        elif level == 2:
            self.current_section[1] += 1
            self.current_section[2] = 0
            return f"{self.current_section[0]}.{self.current_section[1]}"
        elif level == 3:
            self.current_section[2] += 1
            return f"{self.current_section[0]}.{self.current_section[1]}.{self.current_section[2]}"
        return ""
    
    def _extract_number_with_source(self, text, element):
        """Extract numbers and find their source"""
        # Pattern to find numbers (including percentages, millions, etc.)
        number_patterns = [
            r'\d+[\d,]*\.?\d*%',  # Percentages
            r'\d+[\d,]*億?万?千?百?',  # Japanese numbers
            r'\d+[\d,]*\.?\d*\s*million',  # Millions
            r'\d+[\d,]*\.?\d*\s*billion',  # Billions
            r'\d+[\d,]*',  # Regular numbers
        ]
        
        modified_text = text
        for pattern in number_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                number = match.group()
                # Check if there's a source nearby in the HTML
                source_elem = element.find_next(['span', 'sup', 'cite', 'a'], class_=re.compile('source|cite|ref'))
                if source_elem:
                    source_text = source_elem.get_text(strip=True)
                    self.footnote_counter += 1
                    footnote_num = self.footnote_counter
                    self.footnotes.append(f"注{footnote_num}: {number} - 出典: {source_text}")
                    modified_text = modified_text.replace(number, f"{number}[注{footnote_num}]", 1)
        
        return modified_text
    
    def process_html_file(self, filepath):
        """Process a single HTML file"""
        with open(filepath, 'r', encoding='utf-8') as file:
            content = file.read()
        
        soup = BeautifulSoup(content, 'html.parser')
        
        # Extract filename for main heading
        filename = os.path.basename(filepath).replace('.html', '')
        policy_num = filename.split('-')[1] if '-' in filename else ''
        
        # Add main heading
        heading_text = f"{self._get_section_number(1)}. {soup.find('title').get_text() if soup.find('title') else filename}"
        self.doc.add_heading(heading_text, level=1)
        
        # Process content
        content_div = soup.find('div', class_='content') or soup.find('body')
        if content_div:
            self._process_content(content_div)
    
    def _process_content(self, element):
        """Recursively process HTML content"""
        for child in element.children:
            if hasattr(child, 'name'):
                if child.name == 'h1':
                    text = f"{self._get_section_number(1)}. {child.get_text(strip=True)}"
                    self.doc.add_heading(text, level=1)
                
                elif child.name == 'h2':
                    text = f"{self._get_section_number(2)}. {child.get_text(strip=True)}"
                    self.doc.add_heading(text, level=2)
                
                elif child.name == 'h3':
                    text = f"{self._get_section_number(3)}. {child.get_text(strip=True)}"
                    self.doc.add_heading(text, level=3)
                
                elif child.name == 'p':
                    text = child.get_text(strip=True)
                    if text:
                        # Extract numbers with sources
                        text_with_notes = self._extract_number_with_source(text, child)
                        self.doc.add_paragraph(text_with_notes)
                
                elif child.name == 'ul' or child.name == 'ol':
                    for li in child.find_all('li', recursive=False):
                        text = li.get_text(strip=True)
                        if text:
                            text_with_notes = self._extract_number_with_source(text, li)
                            self.doc.add_paragraph(f"• {text_with_notes}")
                
                elif child.name == 'table':
                    self._process_table(child)
                
                elif child.name == 'div':
                    # Check for special boxes (failure, solution, lesson)
                    if 'failure-box' in child.get('class', []):
                        self.doc.add_heading(f"{self._get_section_number(3)}. 失敗事例", level=3)
                        self._process_content(child)
                    elif 'solution-box' in child.get('class', []):
                        self.doc.add_heading(f"{self._get_section_number(3)}. 解決策", level=3)
                        self._process_content(child)
                    elif 'lesson-box' in child.get('class', []):
                        self.doc.add_heading(f"{self._get_section_number(3)}. 教訓", level=3)
                        self._process_content(child)
                    else:
                        self._process_content(child)
    
    def _process_table(self, table_element):
        """Process HTML table and add to Word document"""
        rows = table_element.find_all('tr')
        if not rows:
            return
        
        # Count columns
        cols = max(len(row.find_all(['td', 'th'])) for row in rows)
        
        # Create table in Word
        word_table = self.doc.add_table(rows=len(rows), cols=cols)
        word_table.style = 'Table Grid'
        
        # Fill table
        for row_idx, row in enumerate(rows):
            cells = row.find_all(['td', 'th'])
            for col_idx, cell in enumerate(cells):
                if col_idx < cols:
                    text = cell.get_text(strip=True)
                    text_with_notes = self._extract_number_with_source(text, cell)
                    word_table.cell(row_idx, col_idx).text = text_with_notes
                    
                    # Bold headers
                    if cell.name == 'th':
                        for paragraph in word_table.cell(row_idx, col_idx).paragraphs:
                            for run in paragraph.runs:
                                run.font.bold = True
        
        # Add spacing after table
        self.doc.add_paragraph()
    
    def add_footnotes(self):
        """Add all footnotes at the end of document"""
        if self.footnotes:
            self.doc.add_page_break()
            self.doc.add_heading("注釈", level=1)
            for footnote in self.footnotes:
                self.doc.add_paragraph(footnote)
    
    def convert_all_files(self, folder_path, output_path):
        """Convert all HTML files in folder to single Word document"""
        # Get all HTML files
        html_files = glob.glob(os.path.join(folder_path, "*.html"))
        # Sort by policy number
        html_files.sort(key=lambda x: int(re.search(r'policy-(\d+)', x).group(1)) if re.search(r'policy-(\d+)', x) else 999)
        
        # Process each file
        for filepath in html_files:
            if 'word_like' not in filepath:  # Skip the output folder
                print(f"Processing: {os.path.basename(filepath)}")
                self.process_html_file(filepath)
                self.doc.add_page_break()
        
        # Add footnotes
        self.add_footnotes()
        
        # Save document
        self.doc.save(output_path)
        print(f"Document saved: {output_path}")

# Main execution
if __name__ == "__main__":
    converter = HTMLToWordConverter()
    
    input_folder = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\1000_company_report_consulting\kitakyushu-circular\NRI公募マスタープラン\mマスタープランの作成\iインフォーマルセクターからの移行\html\失敗"
    output_file = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\policy_analysis_simple.docx"
    
    converter.convert_all_files(input_folder, output_file)
    print(f"Conversion complete! Output saved to: {output_file}")