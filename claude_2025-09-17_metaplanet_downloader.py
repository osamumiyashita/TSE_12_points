import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'kabutan', 'source'))

from kabutan_universal_downloader import KabutanUniversalDownloader

cookie = """_gcl_au=1.1.741095121.1758069698; SIT-e90c9ba9-b7f1-4c7f-a705-76d4af95a310=%7B%22data%22%3A%22H4sIAAAAAAAAA6tWyknMS1eyUspKjPcKUNJRKihNik8sUbIyNDc1tjA1N7M0sbQw1FEqSy0CKjLUMwAqSUxOhimxMDCzNLM0rwUASm5EP0cAAAA%3D%22%2C%22cmd%22%3A%22kabutan.jp%22%7D; cookie_consent_data=%7B%22consent_id%22%3A%22CST-7440cf5e-907a-4049-90b2-54baaff5da51%22%2C%22data%22%3A%22H4sIAAAAAAAAA3VQy2rDMBD8lz3LIFHbsnJLc2ouKWlvJoi1LAWlwjbWug9K%2F71yHJpA2%2BPOi5n9hOjJat%2FCCp4enjOruFENqqyRTmS5kS5DyYtMlm2OThV4JzgwOE2jtu%2BkkWAlZFHxUpVKLvg5a6uM4LPSD7pFQljVsC9cVcmEbR%2BBdVMIBwam73SDMTXoXP%2BfCPXvXGy1CRhjwtYhrI82nsF0Yggal9sg6UhIU5LVNWwEz2fzHMsES8Y3%2FIhrQ%2F7VwoElgcrxVrAbaDfRQlnL%2F6IuGy71f35RsWvVm37XaveicolNdufHSLr1cdAvTZcGbPou2o729ugj2dG28PUNudUXHacBAAA%3D%22%2C%22cmd%22%3A%22kabutan.jp%22%7D; _im_vid=01K5AHXBJABQ2NV57ZZMQWCT1H; _ga=GA1.1.491063490.1758069698; met_session=78e3ca8da11af7ae365697090115cc823f41be5b; _clck=1bstyms%5E2%5Efze%5E0%5E2086; __gads=ID=6756d20a3cfa864f:T=1758069698:RT=1758069698:S=ALNI_MYI0W1cbKmlsS3rczcoP_HfNTYpxg; __gpi=UID=0000114c374d486a:T=1758069698:RT=1758069698:S=ALNI_MYENJck1i4Fw2De0RccoUgCGFiYLg; __eoi=ID=377d0d99b5a380fe:T=1758069698:RT=1758069698:S=AA-AfjaZDYwOxjl0bfYgcKN4yuiD; _im_vid.1007135=01k5ahxdj0rx0xna; _oboe_login=true; disc=1; _ga_C1R7ZQ4VZ6=GS2.1.s1758069700$o1$g0$t1758069701$j59$l0$h0; FPLC=Z1YjHU7zPsSoAfCAxvAiVeAXvz43tszLXOGtyBPh5XRhV%2BgU0Wb77OLBc7WErSvV1GkPGmAjsXjm5r4MjG8HUJE2sJZ%2BLe5YwsiaLX8LfMJDMYQgNP6uVYyhw5Gn7Q%3D%3D; ajs_user_id=14404; ajs_anonymous_id=34d3fe7e-a495-4e46-8af2-93861ac455d1; kensaku_stock_url=/stock/?code=3083; _ga_T4WG70S1DQ=GS2.1.s1758069698$o1$g1$t1758069865$j59$l0$h223671169; _ga_QS6D4V0TQ9=GS2.1.s1758069698$o1$g1$t1758069865$j59$l0$h0; _ga_H7DJK5BYFD=GS2.1.s1758069698$o1$g1$t1758069865$j59$l0$h953841173; _clsk=132tr9w%5E1758074271988%5E1%5E0%5Eh.clarity.ms%2Fcollect; _oboe_jwt=eyJhbGciOiJIUzI1NiJ9.eyJpc3MiOiJvYm9lIiwic3ViIjoxNDQwNCwiZXhwIjoxNzU4MDc3ODgyfQ.PtwJ-RZcGy5zFsSaADeei3xGM0ALExuPu9YWpofpyKs"""

downloader = KabutanUniversalDownloader("3350", "メタプラネット", cookie)

print(f"Downloading PDFs for company 3350 (メタプラネット)...")
print(f"Output directory: {downloader.company_dir}")
print("-" * 50)

success = downloader.download_all()

if success:
    print(f"\n✅ Successfully downloaded PDFs for 3350 (メタプラネット)")
    print(f"Files saved to: {downloader.company_dir}")
else:
    print(f"\n❌ Failed to download PDFs for 3350 (メタプラネット)")