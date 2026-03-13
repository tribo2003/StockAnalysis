import os
import time
import requests
from datetime import datetime

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager


class DownloadFile:

    def __init__(self):

        options = webdriver.ChromeOptions()
        # 可加 headless 模式
        # options.add_argument("--headless")

        service = Service(ChromeDriverManager().install())

        self.driver = webdriver.Chrome(
            service=service,
            options=options
        )

        self.wait = WebDriverWait(self.driver, 15)

    def get_financial_report(self, company_id):

        driver = self.driver
        base_folder = f"downloads/{company_id}"
        os.makedirs(base_folder, exist_ok=True)

        driver.get("https://mops.twse.com.tw/mops/#/web/t57sb01_q1")

        # 等待公司代號欄位
        company_input = self.wait.until(
            EC.presence_of_element_located((By.ID, "companyId"))
        )
        year_input = driver.find_element(By.ID, "year")

        # 輸入公司代號
        company_input.clear()
        company_input.send_keys(company_id)

        # 最近五年
        current_year = datetime.now().year - 1911

        for y in range(current_year, current_year - 5, -1):

            filename = f"{company_id}_{y}.pdf"
            filepath = os.path.join(base_folder, filename)

            if os.path.exists(filepath):
                print("已存在，跳過:", filename)
                continue

            # 填年份，Enter 搜尋
            year_input.clear()
            year_input.send_keys(str(y))
            year_input.send_keys(Keys.ENTER)

            print(f"搜尋 {company_id} - {y}")

            # 等待新視窗或新 tab 出現
            self.wait.until(lambda d: len(d.window_handles) > 1)
            driver.switch_to.window(driver.window_handles[-1])

            try:
                # 等待 PDF 連結出現
                links = self.wait.until(
                    EC.presence_of_all_elements_located(
                        (By.XPATH, "//a[contains(@href,'.pdf')]")
                    )
                )

                pdf_url = links[0].get_attribute("href")
                print("下載:", pdf_url)

                # 下載 PDF
                r = requests.get(pdf_url, timeout=30)
                with open(filepath, "wb") as f:
                    f.write(r.content)

                print("完成:", filepath)

            except Exception as e:
                print("抓取 PDF 失敗:", e)

            finally:
                # 關掉新視窗回到主頁
                driver.close()
                driver.switch_to.window(driver.window_handles[0])
                time.sleep(2)

    def close(self):
        self.driver.quit()