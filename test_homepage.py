import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
import traceback

HOMEPAGE_URL = "http://localhost/Homyfi_/Homyfi/view/homyfipage.php"

def test_homepage_direct_load():
    options = Options()
    service = Service(ChromeDriverManager().install())
    print(" ChromeDriver path:", service.path)
    driver = webdriver.Chrome(service=service, options=options)
    print(" WebDriver started")

    try:
        print(f" Navigating directly to the homepage: {HOMEPAGE_URL}")
        driver.get(HOMEPAGE_URL)
        
        print(" Waiting for the homepage to load...")
        time.sleep(3)
        
        # Verification
        current_url = driver.current_url
        print(f" You are currently at: {current_url}")
        
        if "homyfipage" in current_url.lower() or "index" in current_url.lower() or "home" in current_url.lower():
            print(" SUCCESS: You have successfully landed on the homepage!")
        else:
            print(" FAILURE: The current URL does not appear to be the homepage.")
            print(" The link might be broken or redirecting incorrectly.")
            
        # Verify if some homepage content exists (e.g. body tag)
        if driver.find_elements(By.TAG_NAME, "body"):
            print(" Webpage body is loaded and visible.")
            
        # Save screenshot
        screenshot = os.path.join(os.getcwd(), "homepage_direct_load_result.png")
        driver.save_screenshot(screenshot)
        print(f" Screenshot saved to {screenshot}")

    except Exception as e:
        print(" Test execution error:", e)
        traceback.print_exc()
    finally:
        time.sleep(3)
        driver.quit()
        print("\n Homepage direct load test completed and browser closed.")

test_homepage_direct_load()
