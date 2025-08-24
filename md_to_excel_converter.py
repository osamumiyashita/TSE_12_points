import pandas as pd
import re
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows
import os

def parse_markdown_to_structured_data(md_file_path):
    """Parse markdown file and convert to structured data for Excel"""
    
    with open(md_file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Split content into lines
    lines = content.split('\n')
    
    structured_data = []
    current_section = ""
    current_subsection = ""
    in_code_block = False
    code_content = []
    code_language = ""
    
    for i, line in enumerate(lines):
        # Check for code blocks
        if line.strip().startswith('```'):
            if not in_code_block:
                in_code_block = True
                code_language = line.strip()[3:].strip()
                code_content = []
            else:
                in_code_block = False
                # Add the complete code block
                if code_content:
                    structured_data.append({
                        'Line_Number': i + 1,
                        'Type': 'Code',
                        'Level': 'Code Block',
                        'Japanese': '',
                        'English': '\n'.join(code_content),
                        'Section': current_section,
                        'Subsection': current_subsection,
                        'Language': code_language
                    })
                code_content = []
                code_language = ""
            continue
        
        if in_code_block:
            code_content.append(line)
            continue
        
        # Skip empty lines
        if not line.strip():
            continue
        
        # Skip divider lines
        if line.strip() == '---':
            continue
        
        # Skip page number lines (in div tags)
        if '<div style=' in line or '</div>' in line:
            continue
        
        # Check for headers
        if line.startswith('#'):
            header_level = len(re.match(r'^#+', line).group())
            header_text = line.lstrip('#').strip()
            
            # Split Japanese and English headers
            if header_level <= 2:
                current_section = header_text
                current_subsection = ""
            elif header_level == 3:
                current_subsection = header_text
            
            structured_data.append({
                'Line_Number': i + 1,
                'Type': 'Header',
                'Level': f'H{header_level}',
                'Japanese': header_text if any(ord(c) > 127 for c in header_text) else '',
                'English': header_text if not any(ord(c) > 127 for c in header_text) else '',
                'Section': current_section,
                'Subsection': current_subsection,
                'Language': ''
            })
        
        # Check for table rows
        elif '|' in line:
            # Parse table row
            cells = [cell.strip() for cell in line.split('|')]
            cells = [cell for cell in cells if cell]  # Remove empty cells
            
            if cells:
                structured_data.append({
                    'Line_Number': i + 1,
                    'Type': 'Table',
                    'Level': 'Row',
                    'Japanese': '',
                    'English': ' | '.join(cells),
                    'Section': current_section,
                    'Subsection': current_subsection,
                    'Language': ''
                })
        
        # Check for bold text (starts with **)
        elif line.strip().startswith('**'):
            # This is likely a paragraph with bold text
            structured_data.append({
                'Line_Number': i + 1,
                'Type': 'Paragraph',
                'Level': 'Bold',
                'Japanese': line.strip() if any(ord(c) > 127 for c in line) else '',
                'English': line.strip() if not any(ord(c) > 127 for c in line) else '',
                'Section': current_section,
                'Subsection': current_subsection,
                'Language': ''
            })
        
        # Regular text
        else:
            structured_data.append({
                'Line_Number': i + 1,
                'Type': 'Text',
                'Level': 'Normal',
                'Japanese': line.strip() if any(ord(c) > 127 for c in line) else '',
                'English': line.strip() if not any(ord(c) > 127 for c in line) else '',
                'Section': current_section,
                'Subsection': current_subsection,
                'Language': ''
            })
    
    return structured_data

def create_excel_from_structured_data(structured_data, output_path):
    """Create a formatted Excel file from structured data"""
    
    # Create workbook and worksheet
    wb = Workbook()
    ws = wb.active
    ws.title = "OpenAI Agent Guide"
    
    # Set column headers
    headers = ['Line #', 'Type', 'Level', 'Section', 'Subsection', 'Japanese Content', 'English Content', 'Code Language']
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = Font(bold=True, size=12)
        cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        cell.font = Font(bold=True, color="FFFFFF", size=12)
        cell.alignment = Alignment(horizontal='center', vertical='center')
    
    # Add data
    row_num = 2
    for item in structured_data:
        ws.cell(row=row_num, column=1, value=item.get('Line_Number', ''))
        ws.cell(row=row_num, column=2, value=item.get('Type', ''))
        ws.cell(row=row_num, column=3, value=item.get('Level', ''))
        ws.cell(row=row_num, column=4, value=item.get('Section', ''))
        ws.cell(row=row_num, column=5, value=item.get('Subsection', ''))
        ws.cell(row=row_num, column=6, value=item.get('Japanese', ''))
        ws.cell(row=row_num, column=7, value=item.get('English', ''))
        ws.cell(row=row_num, column=8, value=item.get('Language', ''))
        
        # Apply formatting based on type
        if item['Type'] == 'Header':
            for col in range(1, 9):
                cell = ws.cell(row=row_num, column=col)
                if item['Level'] == 'H1':
                    cell.font = Font(bold=True, size=14)
                    cell.fill = PatternFill(start_color="E7E6E6", end_color="E7E6E6", fill_type="solid")
                elif item['Level'] == 'H2':
                    cell.font = Font(bold=True, size=12)
                    cell.fill = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid")
                elif item['Level'] == 'H3':
                    cell.font = Font(bold=True, size=11)
        
        elif item['Type'] == 'Code':
            for col in range(1, 9):
                cell = ws.cell(row=row_num, column=col)
                cell.font = Font(name='Courier New', size=10)
                cell.fill = PatternFill(start_color="F5F5DC", end_color="F5F5DC", fill_type="solid")
                cell.alignment = Alignment(wrap_text=True, vertical='top')
        
        elif item['Type'] == 'Table':
            for col in range(1, 9):
                cell = ws.cell(row=row_num, column=col)
                cell.border = Border(
                    left=Side(style='thin'),
                    right=Side(style='thin'),
                    top=Side(style='thin'),
                    bottom=Side(style='thin')
                )
        
        # Set text wrapping for content columns
        ws.cell(row=row_num, column=6).alignment = Alignment(wrap_text=True, vertical='top')
        ws.cell(row=row_num, column=7).alignment = Alignment(wrap_text=True, vertical='top')
        
        row_num += 1
    
    # Adjust column widths
    ws.column_dimensions['A'].width = 8   # Line #
    ws.column_dimensions['B'].width = 12  # Type
    ws.column_dimensions['C'].width = 12  # Level
    ws.column_dimensions['D'].width = 30  # Section
    ws.column_dimensions['E'].width = 30  # Subsection
    ws.column_dimensions['F'].width = 60  # Japanese Content
    ws.column_dimensions['G'].width = 60  # English Content
    ws.column_dimensions['H'].width = 15  # Code Language
    
    # Add filters
    ws.auto_filter.ref = f"A1:H{row_num-1}"
    
    # Freeze the header row
    ws.freeze_panes = 'A2'
    
    # Save the workbook
    wb.save(output_path)
    print(f"Excel file created successfully at: {output_path}")
    return output_path

def main():
    # Input and output paths
    md_file_path = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\docs\openai_guide\integrated_complete_guide.md"
    excel_output_path = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\docs\openai_guide\integrated_complete_guide.xlsx"
    
    # Parse markdown and create Excel
    print("Parsing markdown file...")
    structured_data = parse_markdown_to_structured_data(md_file_path)
    print(f"Parsed {len(structured_data)} items from markdown")
    
    print("Creating Excel file...")
    create_excel_from_structured_data(structured_data, excel_output_path)
    
    print("\nConversion completed successfully!")
    print(f"You can now open the Excel file at:\n{excel_output_path}")

if __name__ == "__main__":
    main()