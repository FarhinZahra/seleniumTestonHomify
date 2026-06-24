import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
import traceback

# This test script assumes the admin dashboard is already active for the session.
ADMIN_DASHBOARD_URL = "http://localhost/Homyfi_/Homyfi/view/admindashboard.php"

def test_search_user():
    options = Options()
    service = Service(ChromeDriverManager().install())
    print(" ChromeDriver path:", service.path)
    driver = webdriver.Chrome(service=service, options=options)
    print(" WebDriver started")

    try:
        print(" Opening admin dashboard page...")
        driver.get(ADMIN_DASHBOARD_URL)
        print(" Page load requested")

        # Verify whether the admin dashboard is already available
        if "login.php" in driver.current_url or driver.find_elements(By.NAME, "email"):
            print(" Admin dashboard is not active; session may not be logged in.")
            print(" Current URL:", driver.current_url)
            return

        print(" Selecting User Management section...")
        user_management_tab = WebDriverWait(driver, 15).until(
            EC.element_to_be_clickable((By.XPATH, "//li[@onclick=\"loadContent('user')\"]"))
        )
        user_management_tab.click()
        print(" User Management tab selected")

        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.XPATH, "//table"))
        )
        print(" User Management table is visible")

        print("\n Finding the search input field...")
        # Common ways to find a search box (DataTables default search, placeholder, id, name)
        search_xpaths = [
            "//input[@type='search']",
            "//input[contains(translate(@placeholder, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'search')]",
            "//input[contains(translate(@id, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'search')]",
            "//input[contains(translate(@name, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'search')]"
        ]
        
        search_input = None
        for xpath in search_xpaths:
            elements = driver.find_elements(By.XPATH, xpath)
            for el in elements:
                if el.is_displayed():
                    search_input = el
                    break
            if search_input:
                break
        
        if not search_input:
            print(" Could not find a search input field using generic selectors.")
            return

        print(" Search input field found!")

        try:
            search_term = input("\n📝 Enter the name (or part of it) you want to search for: ").strip()
        except EOFError:
            print(" No interactive input available; searching for 'zahra' by default.")
            search_term = "zahra"

        if not search_term:
            print(" Search term cannot be empty.")
            return

        print(f"\nTyping '{search_term}' into the search field...")
        search_input.clear()
        search_input.send_keys(search_term)
        
        # Sometime a UI needs enter key to search, sometimes it live-searches. We'll send an Enter just in case.
        time.sleep(1)
        search_input.send_keys(Keys.RETURN)
        
        # Give JS time to filter the table
        print(" Waiting for table to update...")
        time.sleep(3)
        
        # Check the table rows after filtering
        print("\n Checking the updated table rows...")
        all_rows = driver.find_elements(By.XPATH, "//table/tbody/tr")
        visible_rows = [row for row in all_rows if row.is_displayed()]
        print(f" Found {len(visible_rows)} row(s) actually visible in the table after search.\n")
        
        if len(visible_rows) == 0:
            print(" No users found matching the search term.")
        elif "no matching" in visible_rows[0].text.lower() or "no data" in visible_rows[0].text.lower():
            print(f" Table shows 'No matching records found' for '{search_term}'.")
        else:
            first_row_text = visible_rows[0].text
            print(f" First visible row contents: '{first_row_text}'")
            
            if search_term.lower() in first_row_text.lower():
                print(f" SUCCESS: The search term '{search_term}' was successfully matched in the first row!")
            else:
                print(f" FAILURE: The search term '{search_term}' was NOT found in the first row.")
                
            # Log all resulting rows
            print("\nList of shortlisted rows:")
            for idx, row in enumerate(visible_rows, 1):
                print(f"{idx}. {row.text}")

        # Save screenshot
        search_screenshot = os.path.join(os.getcwd(), "search_user_result.png")
        driver.save_screenshot(search_screenshot)
        print(f"\n Search result screenshot saved to {search_screenshot}")

    except Exception as e:
        print(" Test execution error:", e)
        traceback.print_exc()
    finally:
        time.sleep(3)
        driver.quit()
        print("\n Search user test completed and browser closed.")


test_search_user()
