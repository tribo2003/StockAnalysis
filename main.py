from download_file_v1 import DownloadFile
from companies import companies


def main():

    downloader = DownloadFile()

    for company in companies:

        company_id = company["id"]

        print("\n開始處理公司:", company_id)

        downloader.get_financial_report(company_id)



if __name__ == "__main__":
    main()