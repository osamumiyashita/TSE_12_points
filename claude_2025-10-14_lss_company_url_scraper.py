#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
LSS Innovation Hub Company URL Scraper
Created: 2025-10-14
Description: Extracts company names from Excel and searches for their official URLs
"""

import pandas as pd
import openpyxl
import re
import time
import json
from typing import List, Dict, Optional, Tuple
import requests
from bs4 import BeautifulSoup
from urllib.parse import quote_plus
import asyncio
import aiohttp
from concurrent.futures import ThreadPoolExecutor

# Mapping of garbled names to clean names based on the Excel data pattern
COMPANY_NAME_MAPPING = {
    1: "Career Art",
    2: "Hitachi",
    3: "PREFAB",
    4: "CO&CO",
    5: "SBI Investment",
    6: "Ignition Point",
    7: "smartround",
    8: "HUSION",
    9: "Innovation Plus",
    10: "Crewto Inc.",
    11: "Yoii",
    12: "Storage",
    13: "Startia Holdings",
    14: "WAmazing",
    15: "TC Consulting",
    16: "Nexus Agent",
    17: "FUNDINNO",
    18: "Hokusei Accounting",
    19: "Re-grit Partners",
    20: "PULSEC",
    21: "Mirai Works",
    22: "Unirobot",
    23: "Falcon Capital",
    24: "Vanguard Industries",
    25: "Mercoin",
    26: "revive",
    27: "First Ascent",
    28: "Core Aid",
    29: "Kasanare",
    30: "TechBiz",
    31: "Nippon Toka",
    32: "NERON",
    33: "KDDI",
    34: "EN Innovation",
    35: "Digital Garage",
    36: "Shunkan AI",
    37: "PRIZMA",
    38: "Broad Enterprise",
    39: "BLANC",
    40: "PEAK WELL",
    41: "Def consulting",
    42: "Deel Japan",
    43: "Money Forward",
    44: "FingerVision",
    45: "SG Incubate",
    46: "Memory Tech",
    47: "MUIP (Mitsubishi UFJ Innovation Partners)",
    48: "Femto Partners",
    49: "Logras",
    50: "HelpTech",
    51: "ANAX",
    52: "KRI",
    53: "Toyota Coniq Alpha",
    54: "Veap Japan",
    55: "Mizkan",
    56: "Benesse",
    57: "SONY",
    58: "I-Tech",
    59: "SAGOJO",
    60: "Milk.",
    61: "Confidence",
    62: "PeopleX",
    63: "Nissay Zurich Insurance",
    64: "TBM",
    65: "Atrae",
    66: "AO",
    67: "All Nippon Airways (ANA)",
    68: "Rovex Ltd.",
    69: "BLUE BEES",
    70: "Kids Door",
    71: "Nikkei (Nihon Keizai Shimbun)",
    72: "ShinMaywa Industries",
    73: "Vector",
    74: "WINWILL",
    75: "Miyamoto Certified Public Accountants",
    76: "Japan Institute of CPAs",
    77: "RAZICAL",
    78: "AIdealize",
    79: "AIONA",
    80: "CoLife",
    81: "issues",
    82: "Incubate Fund",
    83: "Otaac",
    84: "Opt",
    85: "Nikkei Inc.",
    86: "Escare",
    87: "Digital Garage",
    88: "Team Armada",
    89: "LIME",
    90: "Kanaglee",
    91: "Space Pidgin Inc.",
    92: "UD IMPACT",
    93: "OKJCT",
    94: "Actors",
    95: "IVRy",
    96: "Dentsu",
    97: "DTVS",
    98: "IGPVP",
    99: "Unravel Carbon",
    100: "Fruits Honban",
    101: "Strike",
    102: "Tokai Tokyo Securities",
    103: "KAYAC BOND",
    104: "Ax Robotix",
    105: "Kokubu Group",
    106: "Tateoki",
    107: "KUROKO",
    108: "Sansan",
    109: "Counterpart Ventures",
    110: "Accounting Firm",
    111: "Tohmatsu",
    112: "TOPPAN Holdings",
    113: "SeiRogai",
    114: "Hokkaido City Industry Promotion",
    115: "Cannatrek Japan",
    116: "Sony Payment Services",
    117: "HiManager",
    118: "TFP Group",
    119: "PERSOL VENTURE PARTNERS",
    120: "SeiRogai",
    121: "Recept",
    122: "Toyota Coniq",
    123: "Tateoki",
    124: "RAZICAL",
    125: "High Talent",
    126: "Zerofield",
    127: "Vector",
    128: "Atelier",
    129: "EN.",
    130: "Career Art",
    131: "Partner Success",
    132: "PREFAB",
    133: "DELI",
    134: "CO&CO",
    135: "SBI GROUP",
    136: "Ignition Point",
    137: "smartround",
    138: "HUSION",
    139: "Innovation Plus",
    140: "Crewto",
    141: "Yoii",
    142: "Startia Holdings",
    143: "WAAmazing",
    144: "Effectual",
    145: "TC Consulting",
    146: "Aiwa Tax",
    147: "Asuene",
    148: "HiManager",
    149: "Trade Log",
    150: "JLL (Jones Lang LaSalle)",
    151: "CFP Consulting",
    152: "SalesGo",
    153: "CRIACAO",
    154: "Nexus Agent",
    155: "Recursive AI",
    156: "FUNDINNO",
    157: "mineo",
    158: "Regrit Partners",
    159: "Pulsec",
    160: "Mirai Works",
    161: "Unirobot",
    162: "Falcon Capital",
    163: "Vanguard Industries",
    164: "Mercari",
    165: "Howtelevision",
    166: "RVV",
    167: "First Ascent",
    168: "Soramichi",
    169: "BLESS",
    170: "MILK MED",
    171: "DroneSchool",
    172: "Kakushin",
    173: "P-CORE-P",
    174: "Kasanare",
    175: "DXHR",
    176: "TechBiz",
    177: "Linktab",
    178: "NGK/NTK",
    179: "NERON",
    180: "Engineerforce",
    181: "Cybercom",
    182: "BLANC",
    183: "Peakwell",
    184: "COMVAS",
    185: "Sakurajyuji",
    186: "HEROZ",
    187: "GenAI",
    188: "AT OFFICE",
    189: "VESPER",
    190: "Sales no Takumi",
    191: "TouchSpot",
    192: "G&N",
    193: "Storage",
    194: "OH",
    195: "Chiiki News",
    196: "Glamorous",
    197: "Helical Fusion",
    198: "DOOOX",
    199: "AXXIS",
    200: "TAKARA PRINT",
    201: "A1Growth",
    202: "KRONOZ",
    203: "DEF Consulting",
    204: "Deel",
    205: "CXO Search",
    206: "Money Forward",
    207: "FingerVision",
    208: "Sympafit",
    209: "Memory-Tech",
    210: "MUFG",
    211: "Femto Partners",
    212: "ENEOS",
    213: "J-Phoenix Research",
    214: "Cross Border",
    215: "New History",
    216: "TOYOTA CONIQ",
    217: "Helptech",
    218: "SOU Works",
    219: "Digital Plus",
    220: "KRI",
    221: "CrowdWorks",
    222: "Investor Impact",
    223: "PRO-NEXUS",
    224: "Cocoo",
    225: "GYXUS",
    226: "Key Solutions",
    227: "EPS",
    228: "Portray Inc.",
    229: "BCAA-JP",
    230: "HAGAKURE Inc.",
    231: "Prezen",
    232: "SusLab",
    233: "AThreebo",
    234: "AppCycle",
    235: "Kidsdoor",
    236: "Atrae",
    237: "GLOBIS",
    238: "Rakuten",
    239: "Nankai Electric Railway",
    240: "Mitsubishi HC Capital",
    241: "Loglass",
    242: "NITTOC",
    243: "Eight Roads",
    244: "MCIP Hokkaido University",
    245: "Archetype",
    246: "Mizkan",
    247: "Benesse",
    248: "Lead Innovation",
    249: "Sapporo Real Estate",
    250: "Sony",
    251: "i-Tech",
    252: "VEAP",
    253: "CAITA",
    254: "Babu Fund",
    255: "UNITED",
    256: "LeapSec",
    257: "Kaiketsu",
    258: "Seirogai",
    259: "sagojo",
    260: "Bioworks",
    261: "VESPER JAPAN",
    262: "PMF Capital",
    263: "ASTROLAB",
    264: "PeopleX",
    265: "Blue Lab",
    266: "TBM",
    267: "Earth Solar",
    268: "AOAO",
    269: "GREE",
    270: "S-OVATION",
    271: "ROVEX",
    272: "BlueBees",
    273: "NURSY",
    274: "NIKKEI",
    275: "KS Capital",
    276: "ShinMaywa",
    277: "Sapporo City",
    278: "For Startups",
    279: "Wellfort",
    280: "Minority Works",
    281: "Agorize",
    282: "SD-Form",
    283: "Miyako Capital",
    284: "Cannatrek",
    285: "SBank",
    286: "Sony Payment Services",
    287: "Peerly",
    288: "Certified Public Accountant Office",
    289: "TFP Holdings",
    290: "Japan Institute of CPAs (JICPA)",
    291: "Byte-Bites",
    292: "Convention Linkage",
    293: "Accounting Office",
    294: "CoLife",
    295: "THE ISSUES",
    296: "Incubate Fund",
    297: "GARAGE",
    298: "OPT (Digital HD)",
    299: "Act Systems",
    300: "eScare",
    301: "Shimadzu Corporation",
    302: "Limehair",
    303: "Various Robotics",
    304: "ROBOT PAYMENT",
    305: "PMO SQUARE",
    306: "CFR TOKYO",
    307: "OKJCT",
    308: "Inspire Vision",
    309: "AUND",
    310: "Skygrid",
    311: "Actors Inc.",
    312: "Ginco",
    313: "Marubeni",
    314: "IVRY",
    315: "Dentsu",
    316: "Deloitte Tohmatsu",
    317: "Unravel Carbon",
    318: "Recept",
    319: "Nippon RAD",
    320: "Murahata",
    321: "SORA Materials",
    322: "Saleshub",
    323: "Hikari",
    324: "Strike",
    325: "Tokai Tokyo Securities",
    326: "KAYAC",
    327: "PDOLE",
    328: "AXROBOTIX",
    329: "KOKUBU Group",
    330: "DLT",
    331: "Nikon",
    332: "Kuroko",
    333: "MONOUN",
    334: "Sansan",
    335: "GenAI Fund",
    336: "Mitsukaru Japan",
    337: "Accounting Office",
    338: "Quest Research",
    339: "TOPPAN",
    340: "Kyowa House Ventures",
    341: "Sasal Inc.",
    342: "Hajimari"
}

def get_clean_company_name(company_id: int, raw_name: str) -> str:
    """Get the clean company name from mapping or extract from raw"""
    if company_id in COMPANY_NAME_MAPPING:
        return COMPANY_NAME_MAPPING[company_id]

    # Try to extract readable parts from raw name
    readable = re.findall(r'[A-Za-z0-9\s\-\.&()]+', raw_name)
    if readable:
        return ' '.join(readable).strip()
    return raw_name

async def search_company_url_async(session: aiohttp.ClientSession, company_name: str) -> Optional[str]:
    """Async search for company URL"""
    try:
        search_query = f"{company_name} official website"
        if any(japanese_char in company_name for japanese_char in ['株', '会社', '法人']):
            search_query = f"{company_name} 公式サイト"
        else:
            search_query = f"{company_name} 会社 official website 公式"

        url = f"https://www.google.com/search?q={quote_plus(search_query)}"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

        async with session.get(url, headers=headers, timeout=10) as response:
            if response.status == 200:
                text = await response.text()
                soup = BeautifulSoup(text, 'html.parser')

                # Look for official website links
                for link in soup.find_all('a', href=True):
                    href = link['href']
                    if '/url?q=' in href and 'webcache' not in href:
                        actual_url = href.split('/url?q=')[1].split('&')[0]
                        if actual_url.startswith('http'):
                            return actual_url

        await asyncio.sleep(1)  # Rate limiting
    except Exception as e:
        print(f"Error searching for {company_name}: {e}")

    return None

def search_company_url_sync(company_name: str) -> Optional[str]:
    """Synchronous search for company URL using web search"""
    try:
        # Prepare search query with Japanese context
        search_query = f"{company_name} official website"
        if any(japanese_char in company_name for japanese_char in ['株', '会社', '法人']):
            search_query = f"{company_name} 公式サイト"
        else:
            search_query = f"{company_name} 会社 official website 公式"

        url = f"https://www.google.com/search?q={quote_plus(search_query)}"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')

            # Look for official website links
            for link in soup.find_all('a', href=True):
                href = link['href']
                if '/url?q=' in href and 'webcache' not in href:
                    actual_url = href.split('/url?q=')[1].split('&')[0]
                    if actual_url.startswith('http'):
                        return actual_url

        time.sleep(1.5)  # Rate limiting
    except Exception as e:
        print(f"Error searching for {company_name}: {e}")

    return None

def process_companies(file_path: str) -> List[Dict]:
    """Process all companies from Excel file"""
    companies = []

    try:
        wb = openpyxl.load_workbook(file_path)
        ws = wb.active

        for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=1):
            if row[0] is not None:
                company_id = int(row[0])
                raw_name = str(row[1]) if row[1] else ""
                clean_name = get_clean_company_name(company_id, raw_name)

                companies.append({
                    'id': company_id,
                    'raw_name': raw_name,
                    'clean_name': clean_name,
                    'existing_url': row[2] if len(row) > 2 and row[2] else None
                })

        wb.close()
    except Exception as e:
        print(f"Error loading Excel: {e}")

    return companies

def save_markdown(companies: List[Dict], output_file: str):
    """Save results to markdown file"""
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("# LSS Innovation Hub Company Directory\n\n")
        f.write(f"**Generated:** 2025-10-14\n")
        f.write(f"**Total Companies:** {len(companies)}\n\n")

        # Summary statistics
        with_urls = sum(1 for c in companies if c.get('url'))
        f.write(f"**Companies with URLs found:** {with_urls}/{len(companies)}\n\n")

        f.write("## Company List\n\n")
        f.write("| ID | Company Name | URL | Status |\n")
        f.write("|---:|---|---|---|\n")

        for company in companies:
            id_str = str(company['id'])
            name = company.get('clean_name', '')
            url = company.get('url', '')
            status = company.get('status', 'Not searched')

            if url:
                url_str = f"[{url}]({url})"
            else:
                url_str = "-"

            f.write(f"| {id_str} | {name} | {url_str} | {status} |\n")

def main():
    """Main execution"""
    excel_file = r'C:\Users\宮下修\Downloads\LSS Innovation Hub参加者（企業名変更されている方）.xlsx'
    output_md = 'claude_2025-10-14_lss_company_directory.md'
    output_json = 'claude_2025-10-14_lss_companies.json'

    print("Loading companies from Excel...")
    companies = process_companies(excel_file)
    print(f"Loaded {len(companies)} companies")

    # Show sample
    print("\nSample of cleaned company names:")
    for company in companies[:10]:
        print(f"  ID {company['id']:3d}: {company['clean_name']}")

    print("\n Starting URL search for all companies...")
    print("This will take some time due to rate limiting...")

    # Process companies with rate limiting
    for i, company in enumerate(companies):
        if i % 10 == 0:
            print(f"Processing {i}/{len(companies)}...")

        # Skip if URL exists
        if company.get('existing_url'):
            company['url'] = company['existing_url']
            company['status'] = 'From Excel'
        else:
            # Search for URL
            url = search_company_url_sync(company['clean_name'])
            company['url'] = url
            company['status'] = 'Found' if url else 'Not found'

    # Save results
    print(f"\nSaving to {output_md}...")
    save_markdown(companies, output_md)

    # Save JSON backup
    with open(output_json, 'w', encoding='utf-8') as f:
        json.dump(companies, f, ensure_ascii=False, indent=2)

    print(f"Results saved to {output_md} and {output_json}")

    # Summary
    with_urls = sum(1 for c in companies if c.get('url'))
    print(f"\nSummary:")
    print(f"  Total companies: {len(companies)}")
    print(f"  Companies with URLs: {with_urls}")
    print(f"  Companies without URLs: {len(companies) - with_urls}")

if __name__ == "__main__":
    main()