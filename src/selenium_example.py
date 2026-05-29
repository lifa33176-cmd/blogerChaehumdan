# 로직 히스토리:
# 1. Selenium Edge 드라이버로 강남맛집.net 열기
# 2. 헤드리스 모드 해제하여 실제 브라우저 창을 표시
# 3. 브라우저 종료 로직은 주석 처리하여 화면을 유지
# 4. 화면에서 "로그인" 버튼을 찾아 클릭
# 5. 로그인 화면에서 네이버 로그인 버튼을 찾아 클릭
# 6. 네이버 로그인 팝업이 뜨면 사용자가 직접 로그인하도록 대기
# 7. InPrivate 모드로 실행하여 기존 프로필을 건드리지 않음

import time

from selenium import webdriver
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.edge.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.microsoft import EdgeChromiumDriverManager

login_completed = False


def click_login_button(driver: webdriver.Edge) -> None:
    login_locator = (
        "//button[contains(normalize-space(.), '로그인')]"
        " | //a[contains(normalize-space(.), '로그인')]"
        " | //input[@type='submit' and (contains(@value,'로그인') or contains(@aria-label,'로그인') or contains(@title,'로그인'))]"
        " | //button[contains(@aria-label,'로그인')]"
        " | //button[contains(@title,'로그인')]"
        " | //a[contains(@aria-label,'로그인')]"
        " | //a[contains(@title,'로그인')]"
    )

    wait = WebDriverWait(driver, 10)
    button = wait.until(EC.element_to_be_clickable((By.XPATH, login_locator)))
    print("로그인 버튼을 찾았습니다. 클릭합니다.")
    button.click()


def click_naver_login_button(driver: webdriver.Edge) -> None:
    naver_locator = (
        "//button[contains(normalize-space(.), '네이버')]"
        " | //a[contains(normalize-space(.), '네이버')]"
        " | //input[@type='button' and (contains(@value,'네이버') or contains(@aria-label,'네이버') or contains(@title,'네이버'))]"
        " | //button[contains(@aria-label,'네이버')]"
        " | //button[contains(@title,'네이버')]"
        " | //a[contains(@aria-label,'네이버')]"
        " | //a[contains(@title,'네이버')]"
    )

    wait = WebDriverWait(driver, 10)
    button = wait.until(EC.element_to_be_clickable((By.XPATH, naver_locator)))
    print("네이버 로그인 버튼을 찾았습니다. 클릭합니다.")
    button.click()


def is_naver_login_url(url: str) -> bool:
    url = url.lower()
    return ("nid.naver.com" in url or "naver.com" in url) and "login" in url


def is_logged_in(driver: webdriver.Edge) -> bool:
    try:
        profile_elements = driver.find_elements(
            By.XPATH,
            "//*[@id='profile_image' or contains(@class, 'profile') or contains(@class, 'profile_image') or contains(@class, 'profile-img')]",
        )
        return len(profile_elements) > 0
    except Exception:
        return False


def wait_for_manual_login(driver: webdriver.Edge, timeout: int = 300) -> bool:
    original_handles = set(driver.window_handles)
    print("네이버 로그인 팝업 창이 나타나면 직접 로그인해 주세요.")
    start = time.time()
    popup_handle = None
    login_detected = False

    global login_completed
    while time.time() - start < timeout:
        handles = driver.window_handles
        extra_handles = [h for h in handles if h not in original_handles]
        if extra_handles:
            popup_handle = extra_handles[0]
            login_detected = True
            print("로그인 팝업 창이 열렸습니다. 창이 닫힐 때까지 대기합니다...")
            break

        try:
            if is_naver_login_url(driver.current_url):
                login_detected = True
                print("로그인 페이지로 이동이 감지되었습니다. 계속 기다립니다...")
                break
        except Exception:
            pass

        time.sleep(0.5)

    while time.time() - start < timeout:
        handles = driver.window_handles
        extra_handles = [h for h in handles if h not in original_handles]

        if popup_handle:
            if popup_handle in handles:
                pass
            elif extra_handles:
                popup_handle = extra_handles[0]
                print("로그인 팝업 핸들이 변경되었습니다. 여전히 로그인 창을 대기합니다...")
            else:
                login_completed = True
                print("로그인 팝업 창이 닫혔습니다. 로그인이 완료된 것으로 내부에 기록합니다.")
                return True
        elif login_detected:
            try:
                if is_logged_in(driver):
                    login_completed = True
                    print("로그인 완료 상태가 확인되었습니다. 내부에 기록합니다.")
                    return True
                if not is_naver_login_url(driver.current_url):
                    print("로그인 페이지가 벗어났습니다. 로그인 완료 여부를 다시 확인합니다...")
                    if is_logged_in(driver):
                        login_completed = True
                        print("로그인 완료 상태가 확인되었습니다. 내부에 기록합니다.")
                        return True
                # 계속 대기
            except Exception:
                pass
        elif extra_handles:
            popup_handle = extra_handles[0]
            login_detected = True
            print("로그인 팝업 창이 열렸습니다. 창이 닫힐 때까지 대기합니다...")

        time.sleep(0.5)

    print("로그인 대기 시간이 초과되었습니다. 창 상태를 확인해 주세요.")
    return False


def post_login_campaign_click(driver: webdriver.Edge) -> None:
    wait = WebDriverWait(driver, 20)
    profile_xpath = (
        "//*[contains(@id, 'profile') or contains(@class, 'profile') or contains(@class, 'profile_image')]"
    )
    profile = wait.until(EC.visibility_of_element_located((By.XPATH, profile_xpath)))
    print("프로필 이미지를 찾았습니다. 메뉴를 표시하기 위해 마우스를 올립니다.")
    ActionChains(driver).move_to_element(profile).pause(0.5).perform()

    campaign_locator = (
        "//a[contains(normalize-space(.), '나의 캠페인')]"
        " | //button[contains(normalize-space(.), '나의 캠페인')]"
        " | //span[contains(normalize-space(.), '나의 캠페인')]"
        " | //div[contains(normalize-space(.), '나의 캠페인')]"
    )
    menu_item = wait.until(EC.element_to_be_clickable((By.XPATH, campaign_locator)))
    print("나의 캠페인 메뉴를 찾았습니다. 클릭합니다.")
    menu_item.click()


def create_driver() -> webdriver.Edge:
    options = webdriver.EdgeOptions()
    # 실제 브라우저 창을 보고 싶을 때는 헤드리스 옵션을 제거
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    # 기본 동작: InPrivate 모드로 브라우저 실행하여 사용자 프로필을 건드리지 않음
    options.add_argument("--inprivate")
    print("InPrivate 모드로 Edge 브라우저를 실행합니다.")
    return webdriver.Edge(
        service=Service(EdgeChromiumDriverManager().install()),
        options=options,
    )


def main() -> str:
    driver = create_driver()

    driver.get("https://강남맛집.net")
    title = driver.title
    print(f"Page title: {title}")

    try:
        click_login_button(driver)
        click_naver_login_button(driver)
        if wait_for_manual_login(driver):
            try:
                post_login_campaign_click(driver)
            except Exception as exc:
                print(f"나의 캠페인 클릭 실패: {exc}")
        else:
            print("로그인 완료 상태가 확인되지 않았습니다. 이후 단계는 실행하지 않습니다.")
    except Exception as exc:
        print(f"로그인 클릭 흐름 실패: {exc}")

    # 브라우저 종료를 방지하려면 프로그램 종료 전에 대기합니다.
    input("브라우저를 확인한 후 종료하려면 Enter 키를 누르세요...")
    # driver.quit()
    return title


if __name__ == "__main__":
    main()
