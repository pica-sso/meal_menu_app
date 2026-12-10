import datetime
import requests
from bs4 import BeautifulSoup

from config import MEAL_INTRANET_URL

MENU_PATH = "/app/service/carte/view/detail"


def build_menu_url(year, week):
    """식단 페이지 주소를 환경변수(MEAL_INTRANET_URL)로부터 만든다."""
    base = (MEAL_INTRANET_URL or "").strip().rstrip("/")
    if not base:
        raise RuntimeError(
            "MEAL_INTRANET_URL 환경변수가 설정되지 않았습니다. "
            ".env.example을 참고해 .env 파일에 식단 페이지 기본 주소를 지정하세요."
        )
    return f"{base}{MENU_PATH}?plant=S&year={year}&week={week}"


class LunchScraper:
    def __init__(self):
        self.day_list = ['월', '화', '수', '목', '금', '토', '일']
        self.day_list_en = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN']
        self.menu_dict = {day: {'한식': [], '일품식': [], '간편식': []} for day in self.day_list}
        self.week_day = ''
        self.dates_days = []

    def find_ww(self, add_week=0):
        today = datetime.datetime.today()
        self.week_day = self.day_list[today.weekday()]
        week_num = today.isocalendar()[1]
        site_url = build_menu_url(today.year, week_num + add_week)
        print(f"site_url : {site_url}")
        return site_url

    def open_site(self, url):
        res = requests.get(url)
        res.raise_for_status()
        if res.status_code != 200:
            return []

        try:
            soup = BeautifulSoup(res.text, "html.parser")
            menu_table = soup.find('table')
            header_row = menu_table.find('tr')
            headers = header_row.find_all('td')
            self.dates_days = [header.text[0] for header in headers[1:]]
            lunch_menu = soup.find_all('tr', attrs={"class": f"tr-row-1"})
            err_page = soup.find('title').text
            if err_page == 'error page':
                return []
        except Exception:
            return []

        return lunch_menu

    def make_menu_dict(self, menu_rows):
        print(f"[DEBUG] Received menu_rows: {menu_rows}")  # 디버깅용

        if not menu_rows:
            print("[DEBUG] No menu_rows received!")
            return {}

        menu_data = {day: {'한식': [], '일품식': [], '간편식': []} for day in self.dates_days}
        print(f"[DEBUG] Initialized menu_data: {menu_data}")

        categories = ['한식', '일품식', '간편식']

        for i, row in enumerate(menu_rows):
            if i >= len(categories):
                break
            columns = row.find_all('td')

            print(f"[DEBUG] Row {i} columns: {[col.text.strip() for col in columns]}")
            remove_list = ["조식", "중식", "석식", "야식"]
            columns = [col for col in columns if col.text.strip() not in remove_list]

            for j in range(1, len(columns)):  # 날짜 개수와 맞춰서 루프
                if j - 1 >= len(self.dates_days):
                    break  # 방어 코드

                date_day = self.dates_days[j - 1]  # j-1을 사용해 맞춰줌
                category = categories[i]
                menu_items = columns[j].decode_contents().split('<br/>')

                menu_data[date_day][category] = [item.strip() for item in menu_items if item.strip()]
                print(f"[DEBUG] Added menu items for {date_day} - {category}: {menu_data[date_day][category]}")

        print(f"[DEBUG] Final menu_data: {menu_data}")
        self.menu_dict = menu_data
        return menu_data

    def get_week_menu(self, add_week=0):
        url = self.find_ww(add_week)
        menu_rows = self.open_site(url)

        if not menu_rows:
            print("[DEBUG] No menu rows found.")
            return {"error": "No menu available for this week."}

        menu_data = self.make_menu_dict(menu_rows)
        print(f"[DEBUG] Menu data created: {menu_data}")
        return menu_data

    def get_day_menu(self, day):
        menu_data = self.get_week_menu()
        return menu_data.get(day, {"error": "Invalid day."})
