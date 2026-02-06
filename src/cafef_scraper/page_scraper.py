from bs4 import BeautifulSoup
from tqdm import tqdm
from mongodb_config import cafeF
from utils import get_metadata, request_with_retry
from detail_scraper import scrape_detail

def scrape_pages(
    keyword: str,
    vn30_idx: str,
    vn30_name: str,
    start_page: int = 1
) -> list:
    """
        Scrape 
    """
    # Logs of failed URLs
    failed_url = []
    
    base_url = "https://cafef.vn"
    for page_index in tqdm(range(start_page, 200), desc="Trang", unit="trang"):
        search_url = f"{base_url}/tim-kiem/trang-{page_index}.chn?keywords={keyword}"
        # try:
        #     response = requests.get(url, timeout=10)
        #     response.raise_for_status()
        # except requests.RequestException:
        #     tqdm.tqdm.write(f"Lỗi tải trang {page_index}")
        #     continue
        response = request_with_retry(search_url, max_retries=3, delay=2)
        if response is None:
            print(f"Bỏ qua trang {page_index} vì lỗi liên tục.")
            continue
        
        soup = BeautifulSoup(response.text, "html.parser")
        confirmed_tag = soup.select_one("div[class='search-content-wrap'] > span")
        if confirmed_tag != None:
            print(f"End keyword: {keyword}!")
            return
        else:
            articles = soup.select("div[class='list-main'] > div[class='search-content-wrap'] > div[class='timeline list-bytags'] > div[class='item']")
            for article in articles:
                # Url
                link = article.select_one("h3[class='titlehidden'] > a").get('href')
                # Summary of a paper
                text_summary = article.select_one("div[class='item-content'] > p[class='sapo']").get_text()
                
                if link and link.startswith("/"):
                    link = base_url + link
                    
                metadata = get_metadata()
                context, post_date, title = scrape_detail(link)
                if context == None and post_date == None and title == None:
                    print(f"Lỗi ở bài đăng {link}")
                    failed_url.append(link)
                
                data = {
                # metadata
                    "metadata": metadata,
                # Information
                    "link": link,
                    "title": title,
                    "post date": post_date,
                    "summary": text_summary,
                    "context": context,
                    "ticket symbol": vn30_idx,
                    "ticket name": vn30_name,
                    
                # Accessory
                    "keyword": keyword,
                    "page" : page_index
                }
                try:
                    cafeF.insert_one (data)
                except Exception as e:
                    print (f"Lỗi ở bài đăng, trang thứ {page_index}, link: {link}: {e}.")
                
            # time.sleep(uniform(*delay)) # NHÂN ĐẠO 
    return failed_url