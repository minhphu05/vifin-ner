import ast
import pandas as pd
from page_scraper import scrape_pages

def main():
    """
    Đọc danh sách mã cổ phiếu từ file vn30.xlsx.
    Scrape dữ liệu theo các keywords đã được liệt kê trong file.
    """
    
    df = pd.read_excel("/Users/kittnguyen/Documents/DS201_Finance/data/raw/vn30.xlsx", header=0)
    df["Keywords"] = df["Keywords"].apply(lambda x: ast.literal_eval(x))
    full_failed_urls = []
    for index, row in df.iterrows():
        if row["ticket_symbol"] != "BCM":
            continue
        ticket_symbol = row["ticket_symbol"]
        company_name_vi = row['company_name_vi']
        print(f"Cào dữ liệu với mã cổ phiếu {ticket_symbol}...")
        for keyword in row['Keywords']:
            print(f"Cào dữ liệu với từ khoá {keyword}...")
            failed_urls = scrape_pages(
                keyword=keyword,
                vn30_idx=ticket_symbol,
                vn30_name=company_name_vi
            )
        full_failed_urls.append(failed_urls)
    print(full_failed_urls)

if __name__ == "__main__":
    main()
