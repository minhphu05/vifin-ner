import requests
from datetime import datetime
# import tqdm
import time
from mongodb_config import cafeF

def get_metadata():
    """
    Hàm trả về metadata thu thập dữ liệu
    """
    now = datetime.now()
    metadata = {
        "Date": now.strftime("%Y-%m-%d"),       # ví dụ: '2025-06-11'
        "Time": now.strftime("%H:%M:%S")        # ví dụ: '17:36:27'
    }
    return metadata

def request_with_retry(url, max_retries=3, delay=2):
    """
    Gửi request với cơ chế thử lại tối đa max_retries lần.
    delay: số giây chờ giữa các lần thử.
    """
    for attempt in range(1, max_retries + 1):
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return response
        
        except Exception as e:
            if attempt < max_retries:
                print(f"Lỗi khi tải {url} (attempt {attempt}/{max_retries}). Thử lại sau {delay}s...")
                time.sleep(delay)
            else:
                print(f"Lỗi không thể tải sau {max_retries} lần: {url}")
                return None