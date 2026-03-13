import os
import re
import requests
from bs4 import BeautifulSoup

class DownloadFile:
    def __init__(self):
        self.base_url = "https://doc.twse.com.tw/server-java/t57sb01"
        self.headers = {
            "User-Agent": "Mozilla/5.0"
        }

    def get_financial_report(self, company_id):
        folder = f"downloads/{company_id}"
        os.makedirs(folder, exist_ok=True)

        company_url = f"{self.base_url}?step=1&colorchg=1&seamon=&mtype=A&co_id={company_id}"
        try:
            r = requests.get(company_url, headers=self.headers, timeout=30)
            r.encoding = "utf-8"
            soup = BeautifulSoup(r.text, "html.parser")

            link_tags = soup.find_all("a", href=lambda x: x and x.startswith("javascript:readfile"))
            if not link_tags:
                print(f"{company_id} 沒有可下載檔案")
                return

            for link_tag in link_tags:
                href = link_tag['href']
                match = re.search(r'readfile\d*\("(.+?)","(.+?)","(.+?)"\)', href)
                if not match:
                    print(f"解析失敗: {href}")
                    continue
                mtype, co_id, file_name = match.groups()

                filepath = os.path.join(folder, file_name)
                if os.path.exists(filepath):
                    print(f"{file_name} 已存在，跳過")
                    continue

                # 直接把 jump_page_url 當檔案下載 URL
                file_url = f"{self.base_url}?step=1&colorchg=1&seamon=&mtype={mtype}&co_id={co_id}&file_name={file_name}"
                file_data = requests.get(file_url, headers=self.headers, timeout=30)
                
                if file_data.status_code != 200 or len(file_data.content) < 100:
                    print(f"{file_name} 下載失敗，可能檔案不存在")
                    continue

                with open(filepath, "wb") as f:
                    f.write(file_data.content)
                print(f"下載完成: {file_name}")

        except Exception as e:
            print(f"{company_id} 下載失敗:", e)