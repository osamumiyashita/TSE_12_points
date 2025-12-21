# -*- coding: utf-8 -*-
from docx import Document
import sys

docx_path = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\9900_情報管理\9999_総務法務\9600_法務\契約書\3083_スターシーズ\IR支援業務委託契約_スターシーズ様_JPR_レポート_2025-09-11.docx"

try:
    doc = Document(docx_path)
    for paragraph in doc.paragraphs:
        print(paragraph.text)
except Exception as e:
    print(f"Error: {e}", file=sys.stderr)
    sys.exit(1)
