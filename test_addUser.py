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

print(" Enter new user details:")
try:
    new_full_name = input("Full Name: ")
    new_email = input("Email: ")
    new_phone = input("Phone: ")
    new_role = input("Role (Admin/Customer): ")
    new_gender = input("Gender (Male/Female): ")
    new_password = input("Password: ")
    new_confirm_password = input("Confirm Password: ")
    nid_file_path = input("NID File Path (or press Enter to skip): ").strip()
except EOFError:
    print(" No interactive input available; using fallback test values.")
    new_full_name = "Test User"
    new_email = "newuser@example.com"
    new_phone = "01726530440"
    new_role = "Customer"
    new_gender = "Male"
    new_password = "password123"
    new_confirm_password = "password123"
    nid_file_path = ""


def find_input_after_label(driver, label_text, index=1):
    return driver.find_element(
        By.XPATH,
        f"//label[contains(normalize-space(.), '{label_text}')]/following::input[{index}]"
    )


def find_select_after_label(driver, label_text):
    return driver.find_element(
        By.XPATH,
        f"//label[contains(normalize-space(.), '{label_text}')]/following::select[1]"
    )


def click_button_by_text(driver, text):
    return driver.find_element(
        By.XPATH,
        f"//button[normalize-space()='{text}'] | //input[@type='button' and normalize-space(@value)='{text}'] | //button[contains(normalize-space(.), '{text}')]"
    )

def find_file_input(driver):
    candidates = driver.find_elements(By.XPATH, "//input[@type='file']")
    print(f" Found {len(candidates)} file input(s) on the page.")
    if not candidates:
        return None

    # Prefer an input that clearly matches NID/upload naming
    for i, element in enumerate(candidates):
        attrs = " ".join(filter(None, [
            element.get_attribute("id"),
            element.get_attribute("name"),
            element.get_attribute("class")
        ])).lower()
        print(f"  File input {i+1}: id='{element.get_attribute('id')}', name='{element.get_attribute('name')}', class='{element.get_attribute('class')}', visible={element.is_displayed()}")
        if "nid" in attrs or "upload" in attrs or "file" in attrs:
            print(f"  Selected file input {i+1} (matches NID/upload criteria)")
            return element

    print("   No file input matches NID/upload criteria; using first one")
    return candidates[0]

def test_add_user(new_full_name, new_email, new_phone, new_role, new_gender, new_password, new_confirm_password, nid_file_path):
    options = Options()
    service = Service(ChromeDriverManager().install())
    print(" ChromeDriver path:", service.path)
    driver = webdriver.Chrome(service=service, options=options)
    print(" WebDriver started")

    try:
        print(" Opening admin dashboard page...")
        driver.get(ADMIN_DASHBOARD_URL)
        print("Page load requested")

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
            EC.presence_of_element_located((By.XPATH, "//label[contains(normalize-space(.), 'Full Name')]/following::input[1]"))
        )
        print(" User Management form is visible")

        # Debug: Save screenshot of the form
        debug_screenshot = os.path.join(os.getcwd(), "user_management_form.png")
        driver.save_screenshot(debug_screenshot)
        print(f" Form screenshot saved to {debug_screenshot}")

        print(" Filling user management form...")
        find_input_after_label(driver, "Full Name").send_keys(new_full_name)
        find_input_after_label(driver, "Email").send_keys(new_email)
        find_input_after_label(driver, "Phone").send_keys(new_phone)

        role_select = find_select_after_label(driver, "Role")
        role_select.click()
        WebDriverWait(driver, 5).until(
            EC.element_to_be_clickable((By.XPATH, f"//option[normalize-space()='{new_role}']"))
        ).click()

        gender_select = find_select_after_label(driver, "Gender")
        gender_select.click()
        WebDriverWait(driver, 5).until(
            EC.element_to_be_clickable((By.XPATH, f"//option[normalize-space()='{new_gender}']"))
        ).click()

        find_input_after_label(driver, "Password").send_keys(new_password)
        # Confirm password field - try different approaches
        try:
            find_input_after_label(driver, "Confirm Password").send_keys(new_confirm_password)
        except Exception:
            # Fallback: find the second password input
            password_inputs = driver.find_elements(By.XPATH, "//input[@type='password']")
            if len(password_inputs) >= 2:
                password_inputs[1].send_keys(new_confirm_password)
                print(" Entered confirm password (fallback method)")
            else:
                print(" Could not find confirm password field")

        file_input = find_file_input(driver)
        if file_input is None:
            print(" Could not find any file input on the User Management form.")
        elif nid_file_path and os.path.exists(nid_file_path):
            try:
                print(f" Attempting to upload: {os.path.abspath(nid_file_path)}")
                driver.execute_script("arguments[0].style.display='block'; arguments[0].style.visibility='visible';", file_input)
                file_input.send_keys(os.path.abspath(nid_file_path))
                print(" Uploaded NID file:", nid_file_path)
            except Exception as ex:
                print(" Could not upload NID file:", ex)
        else:
            if nid_file_path:
                print(" NID file path provided but file does not exist")
            else:
                print(" No NID file path provided. Skipping NID upload.")

        time.sleep(2)

        add_button = click_button_by_text(driver, "Add")
        add_button.click()
        print(" Clicked Add button.")

        # Wait a bit for form submission
        time.sleep(5)
        print(" Waiting for form submission response...")

        # Save screenshot after click
        post_click_screenshot = os.path.join(os.getcwd(), "add_user_after_click.png")
        driver.save_screenshot(post_click_screenshot)
        print(f" Post-click screenshot saved to {post_click_screenshot}")

        screenshot_path = os.path.join(os.getcwd(), "add_user_result.png")
        driver.save_screenshot(screenshot_path)
        print(f" Final screenshot saved to {screenshot_path}")

        try:
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.XPATH, f"//table//td[normalize-space()='{new_email}']"))
            )
            print(" User added successfully and visible in the user table.")
        except Exception:
            print(" Add user completed but new user row was not immediately found.")
            print(" Please inspect the screenshots for details.")

    except Exception as e:
        print(" Test execution error:", e)
        traceback.print_exc()
    finally:
        time.sleep(3)
        driver.quit()


test_add_user(new_full_name, new_email, new_phone, new_role, new_gender, new_password, new_confirm_password, nid_file_path)
