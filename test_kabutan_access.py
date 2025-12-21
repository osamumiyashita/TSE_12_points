"""
Test Kabutan access and check what content we can retrieve
"""

import requests
from bs4 import BeautifulSoup

# Cookie string from user
COOKIE_STRING = """kensaku_stock_url=; _gcl_au=1.1.385585176.1764877041; SIT-e90c9ba9-b7f1-4c7f-a705-76d4af95a310=%7B%22data%22%3A%22H4sIAAAAAAAAA6tWyknMS1eyUspKjPcKUNJRKihNik8sUbIyNDczNDQ0NrU0szQ011EqSy0CKjLUMwAqSUxOhikxsTA3NzAxrAUANAnH6EcAAAA%3D%22%2C%22cmd%22%3A%22kabutan.jp%22%7D; cookie_consent_data=%7B%22consent_id%22%3A%22CST-6a679f39-5291-4ba8-964c-6069a26a4723%22%2C%22data%22%3A%22H4sIAAAAAAAAA3WQS0%2FDMBCE%2F8ueE8kWTp3kFnqil6LCLaqsjR%2BVwUqieMNDiP%2BO01RQCTjuzOzo2%2F2A6Mkqb6CGh7vH3FZMVx1WeScdz4WWLkfJilxujEBXFXjDGWTwNE%2FKvpFCgprLjSilZIKv%2BrlrV2nOlqQflUFCqFs4FK4sZdJ295D1cwjHDPTQqw5jIujd8F8I1e9eNEoHjDFpTQjNycazmEYMQeE6ayQVCWlOsbaFLWdiWV5qs0TbhFd8j40m%2F2LhmKVAJfA6sB9pP9NqWcv%2Bsi43XPCvf%2FGNesX3g3bLS5fctO78FEkZH0f13PXpgO3QR9vTwZ58JDtZA59fcas3eqcBAAA%3D%22%2C%22cmd%22%3A%22kabutan.jp%22%7D; _im_vid=01KBNDWZXNTWE8A6F2SQPXN9F2; _ga=GA1.1.419317917.1764877042; met_session=c938ae03602a21666caa9b7f218b9631ff2eac71; _unv_id=_unv_id; _clck=o8ypvt%5E2%5Eg1k%5E0%5E2164; FPLC=AANlm0UFojLas4S38R8tiKAgdjOAxJHzQs2kkA3DD9GHChxf2QXRxtSnUytfTiteHBadVMjFcDEGbBH%2BN%2BAsgR0JdnqlKGgHB078pfwX9uzF%2B8ziwVeetqQo3Gl91Q%3D%3D; _im_vid.1007135=01kbndx3v4ep9wv3; __gads=ID=13381f811cf771a5:T=1764877040:RT=1764877606:S=ALNI_MZbNt-ThMSIZjpGvYxA9Q8o11IbLA; __gpi=UID=0000104228a11450:T=1764877040:RT=1764877606:S=ALNI_MYWtm9tJh2yE0bQc4Pq5y1pjtVtnw; __eoi=ID=ae9b408336bb7e8c:T=1764877040:RT=1764877606:S=AA-AfjbXakwUiAqXTDdPN2wEcWyr; __qca=I0-1159946392-1764877610241; _unv_aid=1c99bba33ecc6e4e644f2d382d6ab60c; _ga_T4WG70S1DQ=GS2.1.s1764877041$o1$g1$t1764877838$j20$l0$h1683837789; _ga_QS6D4V0TQ9=GS2.1.s1764877043$o1$g1$t1764877839$j19$l0$h0; _ga_H7DJK5BYFD=GS2.1.s1764877045$o1$g1$t1764877841$j17$l0$h681878258; cto_bundle=Ely28l9oSjVQd0MwaW9tJTJGUHNYU3lYc1RlNWNTTSUyRm9NaXFlOXdVVzRCQlJCOXB0dXNDR25ZTk1UcUp3T0l2dXElMkZFdGJYVFM2WjRoc1BPemE3OXNWMkJ1Qlo3ak43bTI3QWk4ZWJoTmRPbENSOFU4cWE5YmZmTlh0SXlablh3NlMyMGZTWHcxbTl5Rko1S2Y1MSUyQkdGblRJZVNYdyUzRCUzRA; _clsk=f4cz4p%5E1764877843216%5E4%5E0%5Eh.clarity.ms%2Fcollect"""

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
    'Accept-Language': 'ja-JP,ja;q=0.9,en;q=0.8',
    'Cookie': COOKIE_STRING
}

# Test different URLs
test_urls = [
    ('Disclosures page', 'https://kabutan.jp/disclosures/?code=9252'),
    ('Finance page', 'https://kabutan.jp/stock/finance?code=9252'),
    ('Main stock page', 'https://kabutan.jp/stock/?code=9252'),
]

for name, url in test_urls:
    print(f"\nTesting {name}: {url}")
    print("-" * 60)

    try:
        response = requests.get(url, headers=headers, timeout=30)
        print(f"Status Code: {response.status_code}")
        print(f"Content Length: {len(response.content)} bytes")

        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')

            # Check for any links with "決算" or "短信"
            kessan_related = []
            for link in soup.find_all('a', href=True):
                text = link.get_text(strip=True)
                if '決算' in text or '短信' in text or 'kessan' in text.lower():
                    kessan_related.append(text[:100])

            if kessan_related:
                print(f"Found {len(kessan_related)} kessan-related links:")
                for i, text in enumerate(kessan_related[:5], 1):
                    print(f"  {i}. {text}")
                if len(kessan_related) > 5:
                    print(f"  ... and {len(kessan_related) - 5} more")
            else:
                print("No kessan-related links found")

            # Check for any disclosure-related content
            tables = soup.find_all('table')
            print(f"Found {len(tables)} tables on the page")

            # Look for title
            title = soup.find('title')
            if title:
                print(f"Page title: {title.text[:100]}")

        else:
            print(f"Failed to access page")

    except Exception as e:
        print(f"Error: {str(e)}")

print("\n" + "="*60)
print("Test complete")