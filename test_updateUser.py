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
            print(f"   Selected file input {i+1} (matches NID/upload criteria)")
            return element

    print("   No file input matches NID/upload criteria; using first one")
    return candidates[0]


def test_select_and_update_user():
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

        print("🔎 Selecting User Management section...")
        user_management_tab = WebDriverWait(driver, 15).until(
            EC.element_to_be_clickable((By.XPATH, "//li[@onclick=\"loadContent('user')\"]"))
        )
        user_management_tab.click()
        print(" User Management tab selected")

        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.XPATH, "//table"))
        )
        print(" User Management table is visible")

        # Debug: Save screenshot of the table
        debug_screenshot = os.path.join(os.getcwd(), "user_management_table_selection.png")
        driver.save_screenshot(debug_screenshot)
        print(f" Table screenshot saved to {debug_screenshot}")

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
                phone = tds[3].text if len(tds) > 3 else "N/A"
                gender = tds[4].text if len(tds) > 4 else "N/A"
                role = tds[7].text if len(tds) > 7 else "N/A"

                users.append({
                    'id': user_id,
                    'name': full_name,
                    'email': email,
                    'phone': phone,
                    'gender': gender,
                    'role': role,
                    'element': row
                })

                print(f"{idx}. ID: {user_id} | Name: {full_name} | Email: {email} | Role: {role}")

        print(f"\n Enter the number (1-{len(users)}) of the user you want to update:")
        try:
            user_choice = int(input("Choose user number: "))
            if user_choice < 1 or user_choice > len(users):
                print(f"Invalid choice! Please enter a number between 1 and {len(users)}")
                return
        except EOFError:
            print(" No interactive input available; selecting the first user by default.")
            user_choice = 1
        except ValueError:
            print(" Invalid input! Please enter a number")
            return

        selected_user = users[user_choice - 1]
        print(f"\n Selected user: {selected_user['name']} ({selected_user['email']})")

        print("\n Enter updated user details (press Enter to keep current values):")
        try:
            temp_full_name = input("Updated Full Name: ").strip()
            temp_email = input("Updated Email: ").strip()
            temp_phone = input("Updated Phone: ").strip()
            temp_role = input("Updated Role (Admin/Customer): ").strip()
            temp_gender = input("Updated Gender (Male/Female): ").strip()
            temp_password = input("Updated Password (8+ chars): ").strip()
            temp_confirm_password = input("Updated Confirm Password: ").strip()
            nid_file_path = input("Updated NID File Path (or press Enter to skip): ").strip()
        except EOFError:
            print(" No interactive input available; using default values.")
            temp_full_name = ""
            temp_email = ""
            temp_phone = ""
            temp_role = ""
            temp_gender = ""
            temp_password = ""
            temp_confirm_password = ""
            nid_file_path = ""

        # Use user input or fall back to current values
        updated_full_name = temp_full_name if temp_full_name else selected_user['name']
        updated_email = temp_email if temp_email else selected_user['email']
        updated_phone = temp_phone if temp_phone else selected_user['phone']
        updated_role = temp_role if temp_role else selected_user['role']
        updated_gender = temp_gender if temp_gender else selected_user['gender']
        updated_password = temp_password if temp_password else ""
        updated_confirm_password = temp_confirm_password if temp_confirm_password else updated_password

        print("\n Clicking selected user row to open update form...")
        selected_user['element'].click()
        time.sleep(2)

        # Wait for the update form to appear
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//label[contains(normalize-space(.), 'Full Name')]/following::input[1]"))
        )
        print(" Update form is visible")

        # Debug: Save screenshot of the update form
        form_screenshot = os.path.join(os.getcwd(), "update_user_form_selected.png")
        driver.save_screenshot(form_screenshot)
        print(f" Update form screenshot saved to {form_screenshot}")

        print(" Filling update form...")
        
        find_input_after_label(driver, "Full Name").clear()
        find_input_after_label(driver, "Full Name").send_keys(updated_full_name)
        print(f" Updated Full Name: {updated_full_name}")

        find_input_after_label(driver, "Email").clear()
        find_input_after_label(driver, "Email").send_keys(updated_email)
        print(f" Updated Email: {updated_email}")

        find_input_after_label(driver, "Phone").clear()
        find_input_after_label(driver, "Phone").send_keys(updated_phone)
        print(f" Updated Phone: {updated_phone}")

        role_select = find_select_after_label(driver, "Role")
        role_select.click()
        WebDriverWait(driver, 5).until(
            EC.element_to_be_clickable((By.XPATH, f"//option[normalize-space()='{updated_role}']"))
        ).click()
        print(f" Updated Role: {updated_role}")

        gender_select = find_select_after_label(driver, "Gender")
        gender_select.click()
        WebDriverWait(driver, 5).until(
            EC.element_to_be_clickable((By.XPATH, f"//option[normalize-space()='{updated_gender}']"))
        ).click()
        print(f" Updated Gender: {updated_gender}")

        if updated_password:
            find_input_after_label(driver, "Password").clear()
            find_input_after_label(driver, "Password").send_keys(updated_password)
            print(f" Updated Password")

            # Confirm password field - try different approaches
            try:
                find_input_after_label(driver, "Confirm Password").clear()
                find_input_after_label(driver, "Confirm Password").send_keys(updated_confirm_password)
                print(f" Updated Confirm Password")
            except Exception:
                # Fallback: find the second password input
                password_inputs = driver.find_elements(By.XPATH, "//input[@type='password']")
                if len(password_inputs) >= 2:
                    password_inputs[1].clear()
                    password_inputs[1].send_keys(updated_confirm_password)
                    print("Entered confirm password (fallback method)")

        # Handle NID file upload
        file_input = find_file_input(driver)
        if file_input is None:
            print(" Could not find file input on the Update form.")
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

        print("\n Clicking Update submit button...")
        update_submit_button = click_button_by_text(driver, "Update")
        update_submit_button.click()
        print(" Clicked Update button.")

        # Wait a bit for form submission
        time.sleep(5)
        print(" Waiting for update submission response...")

        # Handle any alerts
        try:
            WebDriverWait(driver, 3).until(EC.alert_is_present())
            alert = driver.switch_to.alert
            alert_text = alert.text
            alert.accept()
            
            if "success" in alert_text.lower() or "updated" in alert_text.lower():
                print(f" Success Alert: {alert_text}")
            else:
                print(f" Validation Alert: {alert_text}")
                return
        except:
            pass  # No alert, continue

        # Save screenshot after update
        post_update_screenshot = os.path.join(os.getcwd(), "update_user_after_submit_selected.png")
        driver.save_screenshot(post_update_screenshot)
        print(f" Post-update screenshot saved to {post_update_screenshot}")

        try:
            # Check if the updated email appears in the table
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.XPATH, f"//table//td[normalize-space()='{updated_email}']"))
            )
            print("\n User updated successfully and visible in the user table.")
        except Exception:
            print("\n Update completed but updated user row was not immediately found.")
            print(" Please inspect the screenshots for details.")

    except Exception as e:
        print(" Test execution error:", e)
        traceback.print_exc()
    finally:
        time.sleep(3)
        driver.quit()
        print("\n Select and update user test completed and browser closed.")


test_select_and_update_user()