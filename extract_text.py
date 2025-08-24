import os
import json
from pathlib import Path
import PyPDF2
import openpyxl
from datetime import datetime

def extract_text_from_pdf(file_path):
    try:
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            text = []
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                text.append(page.extract_text())
            return '\n'.join(text)
    except Exception as e:
        return f"Error reading PDF {file_path}: {str(e)}"

def extract_text_from_excel(file_path):
    try:
        workbook = openpyxl.load_workbook(file_path, data_only=True)
        text = []
        for sheet_name in workbook.sheetnames:
            sheet = workbook[sheet_name]
            text.append(f"\n=== Sheet: {sheet_name} ===\n")
            for row in sheet.iter_rows(values_only=True):
                row_text = '\t'.join([str(cell) if cell is not None else '' for cell in row])
                if row_text.strip():
                    text.append(row_text)
        return '\n'.join(text)
    except Exception as e:
        return f"Error reading Excel {file_path}: {str(e)}"

def extract_text_from_txt(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            return file.read()
    except UnicodeDecodeError:
        try:
            with open(file_path, 'r', encoding='shift-jis') as file:
                return file.read()
        except Exception as e:
            return f"Error reading text file {file_path}: {str(e)}"

def extract_text_from_md(file_path):
    return extract_text_from_txt(file_path)

def process_directory(directory_path):
    all_text = []
    all_text.append("=" * 80)
    all_text.append(f"HUMAN CAPITAL DATA EXTRACTION - NITTOC")
    all_text.append(f"Extraction Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    all_text.append(f"Source Directory: {directory_path}")
    all_text.append("=" * 80)
    all_text.append("\n")
    
    for root, dirs, files in os.walk(directory_path):
        for file_name in files:
            file_path = os.path.join(root, file_name)
            relative_path = os.path.relpath(file_path, directory_path)
            
            all_text.append("\n" + "=" * 80)
            all_text.append(f"FILE: {relative_path}")
            all_text.append("=" * 80)
            
            if file_name.lower().endswith('.pdf'):
                all_text.append("\n[PDF Content]\n")
                all_text.append(extract_text_from_pdf(file_path))
            elif file_name.lower().endswith(('.xlsx', '.xls')):
                all_text.append("\n[Excel Content]\n")
                all_text.append(extract_text_from_excel(file_path))
            elif file_name.lower().endswith('.txt'):
                all_text.append("\n[Text Content]\n")
                all_text.append(extract_text_from_txt(file_path))
            elif file_name.lower().endswith('.md'):
                all_text.append("\n[Markdown Content]\n")
                all_text.append(extract_text_from_md(file_path))
            elif file_name.lower().endswith('.ps1'):
                all_text.append("\n[PowerShell Script Content]\n")
                all_text.append(extract_text_from_txt(file_path))
            else:
                all_text.append(f"\n[Skipped: Unsupported file type]\n")
    
    return '\n'.join(all_text)

def main():
    base_dir = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\1000_company_report_consulting\1929_日特建設\0000_Project\integrated_report\data\2025\2025.07.11　研修関連データ-selected"
    
    print(f"Starting text extraction from: {base_dir}")
    
    extracted_text = process_directory(base_dir)
    
    output_file = "human_capital_nittoc.txt"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(extracted_text)
    
    print(f"\nExtraction complete! Text saved to: {output_file}")
    print(f"Total size: {len(extracted_text)} characters")

if __name__ == "__main__":
    main()