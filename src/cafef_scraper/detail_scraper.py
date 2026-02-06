from bs4 import BeautifulSoup
from utils import request_with_retry

def scrape_detail(
    link: str
) -> dict:
    """
    """
    response = request_with_retry(link, max_retries=3, delay=2)
    if response is None:
        return None, None, None
    
    soup_detail = BeautifulSoup(response.text, "html.parser")
    
    is_magazine_tag = soup_detail.select_one("div[class='detail__magazine']")
    
    # title
    title_tag = soup_detail.select_one("h1[class='title']")
    title = title_tag.get_text(strip=True) if title_tag else None
    
    # Whether the paper is a magazine or not
    # Scrape paper details
    if is_magazine_tag is None:
        # Post date
        # "p.dateandcat > span.pdate"
        post_date_tag = soup_detail.select_one("p[class='dateandcat'] > span[class='pdate']")
        post_date = post_date_tag.get_text(strip=True) if post_date_tag else None
        # Context of a paper
        try:
            container = soup_detail.select("div.w640.fr.clear")[0]
            details = container.select(
                "div[class='contentdetail'] > div[class='detail-cmain ss'] > div[class='detail-content afcbc-body'] p"
            )
        except:
            return None, None, title
        
        if not details:
            details = container.select(
                "table[style='border-collapse: collapse;'] > tbody > tr > td > span"
            )
            context = "\n".join(d.get_text(strip=True) for d in details) if details else None
        else:
            context = "\n".join(d.get_text(strip=True) for d in details) if details else None
    
    # Scrape magazine details
    else:
        container = soup_detail.select_one("div[class='detail__magazine']")
        details = container.select("p")
        context = "\n".join(d.get_text(strip=True) for d in details) if details else None
        post_date = soup_detail.select_one("a[class='link-source-name'] > span[class='time-source-detail']")
        if post_date is None:
            post_date = None
        else:
            post_date = post_date.get_text(strip=True)
    
    return context, post_date, title