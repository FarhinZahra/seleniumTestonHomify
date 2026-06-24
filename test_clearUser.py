import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import traceback

# This test script assumes the admin dashboard is already active for the session.
ADMIN_DASHBOARD_URL = "http://localhost/Homyfi_/Homyfi/view/admindashboard.php"

def find_input_after_label(driver, label_text, index=1):
    return driver.find_element(
        By.XPATH,
        f"//label[contains(normalize-space(.), '{label_text}')]/following::input[{index}]"
    )

def click_button_by_text(driver, text):
    return driver.find_element(
        By.XPATH,
        f"//button[normalize-space()='{text}'] | //input[@type='button' and normalize-space(@value)='{text}'] | //button[contains(normalize-space(.), '{text}')]"
    )

def test_select_and_clear_user_form():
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
        print("User Management tab selected")

        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.XPATH, "//table"))
        )
        print(" User Management table is visible")

        print("\n Retrieving all users from table...")
        # Get all user rows from the table
        user_rows = driver.find_elements(By.XPATH, "//table/tbody/tr")
        print(f" Found {len(user_rows)} users in the table\n")

        if len(user_rows) == 0:
            print(" No users found in the table!")
            return

        # Parse user data
        users = []
        for idx, row in enumerate(user_rows, 1):
            tds = row.find_elements(By.TAG_NAME, "td")
            if len(tds) >= 3:
                user_id = tds[0].text
                full_name = tds[1].text
                email = tds[2].text
                role = tds[7].text if len(tds) > 7 else "N/A"

                users.append({
                    'id': user_id,
                    'name': full_name,
                    'email': email,
                    'role': role,
                    'element': row
                })

                print(f"{idx}. ID: {user_id} | Name: {full_name} | Email: {email} | Role: {role}")

        print(f"\n Enter the number (1-{len(users)}) of the user to open and clear the form:")
        try:
            user_choice = int(input("Choose user number: "))
            if user_choice < 1 or user_choice > len(users):
                print(f" Invalid choice! Please enter a number between 1 and {len(users)}")
                return
        except EOFError:
            print(" No interactive input available; selecting the first user by default.")
            user_choice = 1
        except ValueError:
            print(" Invalid input! Please enter a number")
            return

        selected_user = users[user_choice - 1]
        print(f"\n Selected user to test clear: {selected_user['name']} ({selected_user['email']})")

        print("\n Clicking selected user row to open form...")
        selected_user['element'].click()
        time.sleep(2)

        # Wait for the form to appear
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//label[contains(normalize-space(.), 'Full Name')]"))
        )
        print(" Form is visible and populated with user data")

        print("\n Clicking Clear button...")
        try:
            clear_button = click_button_by_text(driver, "Clear")
            # Sometimes Clear buttons are standard forms inputs of type reset
            clear_button.click()
            print(" Clicked Clear button.")
        except Exception:
            print(" Clear button not found inside the form! Make sure the text is exactly 'Clear' or the HTML matches.")
            # Fallback attempt
            try:
                fallback_button = click_button_by_text(driver, "Reset")
                fallback_button.click()
                print(" Clicked Reset button.")
            except:
                raise Exception("Could not find a Clear or Reset button to click.")

        # Wait for JavaScript to clear the fields
        time.sleep(1)
        
        print("\n Verifying that the fields are cleared...")
        name_val = find_input_after_label(driver, "Full Name").get_attribute("value")
        email_val = find_input_after_label(driver, "Email").get_attribute("value")
        phone_val = find_input_after_label(driver, "Phone").get_attribute("value")

        all_cleared = True
        if name_val and name_val.strip() != "":
            print(f" Full Name was not cleared: '{name_val}'")
            all_cleared = False
        else:
            print(" Full Name field is cleared.")
            
        if email_val and email_val.strip() != "":
            print(f" Email was not cleared: '{email_val}'")
            all_cleared = False
        else:
            print(" Email field is cleared.")
            
        if phone_val and phone_val.strip() != "":
            print(f" Phone was not cleared: '{phone_val}'")
            all_cleared = False
        else:
            print(" Phone field is cleared.")
        
        # Save screenshot after clear
        post_clear_screenshot = os.path.join(os.getcwd(), "clear_user_form_after_click.png")
        driver.save_screenshot(post_clear_screenshot)
        print(f" Post-clear screenshot saved to {post_clear_screenshot}")

        if all_cleared:
             print("\n SUCCESS: All checked text fields have been cleared successfully!")
        else:
             print("\n FAILURE: Some fields were not successfully cleared. See screenshot for details.")

    except Exception as e:
        print(" Test execution error:", e)
        traceback.print_exc()
    finally:
        time.sleep(3)
        driver.quit()
        print("\n Select and clear user form test completed and browser closed.")


test_select_and_clear_user_form()
