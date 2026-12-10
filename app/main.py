import os
import datetime
import requests
from bs4 import BeautifulSoup

try:
    from dotenv import load_dotenv
except ImportError:  # python-dotenv 없이도 동작하도록
    load_dotenv = None

if load_dotenv:
    # 저장소 루트의 .env 와 실행 위치의 .env 를 함께 읽는다
    load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".env"))
    load_dotenv()

APP_ICON = os.path.join(os.path.dirname(__file__), "icons", 'lunch-time.png')

MENU_PATH = "/app/service/carte/view/detail"


def build_menu_url(year, week):
    """식단 페이지 주소를 환경변수(MEAL_INTRANET_URL)로부터 만든다."""
    base = os.getenv("MEAL_INTRANET_URL", "").strip().rstrip("/")
    if not base:
        raise RuntimeError(
            "MEAL_INTRANET_URL 환경변수가 설정되지 않았습니다. "
            ".env.example을 참고해 실행 환경에 식단 페이지 기본 주소를 지정하세요."
        )
    return f"{base}{MENU_PATH}?plant=S&year={year}&week={week}"


class LUNCH:
    def __init__(self):
        self.day_list = ['월', '화', '수', '목', '금', '토', '일']
        self.day_list_en = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN']
        self.menu_dict = {day: {'한식': [], '일품식': [], '간편식': []} for day in self.day_list}
        self.week_day = ''
        self.dates_days = []

    def find_ww(self, add_week=0):
        today = datetime.datetime.today()
        print(today)
        self.week_day = self.day_list[today.weekday()]
        week_num = today.isocalendar()[1]
        site_url = build_menu_url(today.year, week_num + add_week)
        print(f"[INFO] Site URL : {site_url}")
        return site_url

    # @staticmethod
    def open_site(self, url):
        res = requests.get(url)
        res.raise_for_status()  # 정상 200
        if res.status_code != 200:
            print("[CONNECTION ERROR] Cannot connect menu site.")
            return []
        try:
            soup = BeautifulSoup(res.text, "html.parser")
            menu_table = soup.find('table')
            header_row = menu_table.find('tr')
            headers = header_row.find_all('td')
            self.dates_days = [header.text.strip() for header in headers[1:]]  # 첫 번째 헤더는 제외

            # 오후 2시 이후에는 저녁 메뉴, 그 전에는 점심 메뉴
            current_hour = datetime.datetime.now().hour
            if current_hour >= 14:
                print("[INFO] Loading dinner menu.")
                lunch_menu = soup.find_all('tr', attrs={"class": f"tr-row-2"})
            else:
                print("[INFO] Loading lunch menu.")
                lunch_menu = soup.find_all('tr', attrs={"class": f"tr-row-1"})

            err_page = soup.find('title').text
            if err_page == 'error page':
                print("[PAGE ERROR] No menu for this week. :(")
        except Exception as e:
            print(e)
            return []
        return lunch_menu

    def make_menu_dict(self, menu_rows):
        menu_data = {'한식': [], '일품식': [], '간편식': []}
        categories = ['한식', '일품식', '간편식']
        for i, row in enumerate(menu_rows):
            if i >= len(categories):
                break  # Avoid IndexError
            columns = row.find_all('td')
            for j in range(1, min(len(columns), len(self.dates_days) + 1)):
                date_day = self.dates_days[j - 1]
                menu_items = columns[j].decode_contents().split('<br/>')
                category = categories[i]
                menu_data[category].append({
                    'date_day': date_day,
                    'menu': [item.strip() for item in menu_items if item.strip()]
                })
        return menu_data

    def find_menu(self, lunch_menu):
        category = ''
        for menu in lunch_menu:
            day = 0
            menu_items = menu.find_all('td')
            for detail in menu_items:
                if detail.text == 'PLUS':   # if detail.text == '간편식' or detail.text == 'PLUS':
                    break
                elif detail.text == '중식': continue
                elif detail.text == '석식': continue
                elif detail.text == '한식' or detail.text == '일품식' or detail.text == '간편식':
                    category = detail.text
                    continue
                for idx, menu in enumerate(detail.contents):
                    if idx % 2 != 0: continue
                    self.menu_dict[self.day_list[day]][category].append(menu)
                day += 1

    def print_day_menu(self, week_day):
        text = f'*** {week_day} 요 일 ***\n'
        for cat in self.menu_dict[week_day].keys():
            text += f'<{cat}>\n'
            for me in self.menu_dict[week_day][cat]:
                text += me + '\n'
            text += '\n'
        print(text)
        return text

    def print_week_menu(self):
        for day in self.menu_dict.keys():
            if day == '토':
                return
            print(f'*** {day} 요 일 ***')
            for cat in self.menu_dict[day].keys():
                print(f'<{cat}>')
                for me in self.menu_dict[day][cat]:
                    print(me)
                print()
            print()

    def get_input(self):
        while (True):
            param = input(">> Type examples : 'exit', 'thisweek', 'tomorrow', 'yesterday', 'MON', 'TUE'... : ")
            if param == 'exit':
                break
            elif param.upper() in lu.day_list_en:
                idx = lu.day_list_en.index(param.upper())
                text = lu.print_day_menu(lu.day_list[idx])
            elif param in lu.day_list:
                idx = lu.day_list.index(param)
                text = lu.print_day_menu(lu.day_list[idx])
            elif param == 'thisweek':
                lu.print_week_menu()
            elif param == 'tomorrow':
                tom_idx = lu.day_list.index(lu.week_day) + 1
                if tom_idx >= 7:
                    print("[PAGE ERROR] No menu for next week. :(")
                else:
                    text = lu.print_day_menu(lu.day_list[tom_idx])
            elif param == 'yesterday':
                yes_idx = lu.day_list.index(lu.week_day) - 1
                if yes_idx == 0:
                    print("Yesterday was SUNDAY.")
                else:
                    text = lu.print_day_menu(lu.day_list[yes_idx])
            elif param == 'help':
                print('Enter what you want to know.')
                print("EX) 'thisweek', 'tomorrow', 'yesterday', 'MON', 'TUE'...")
            else:
                print(f'No {param}.')
        print('Exit the program. BYE!! :)')


if __name__ == '__main__':
    lu = LUNCH()
    try:
        site_url = lu.find_ww(0)
    except RuntimeError as err:
        print(f"[CONFIG ERROR] {err}")
        os.system("pause")
        raise SystemExit(1)
    menu = lu.open_site(url=site_url)
    menu_data = lu.make_menu_dict(menu)

    if menu == []:
        print("☺ : Let's go out!!!")
    else:
        lu.find_menu(lunch_menu=menu)
        text = lu.print_day_menu(lu.week_day)

    # lu.get_input()
    os.system("pause")


