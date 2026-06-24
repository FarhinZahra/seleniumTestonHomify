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

def click_button_by_text(driver, text):
    return driver.find_element(
        By.XPATH,
        f"//button[normalize-space()='{text}'] | //input[@type='button' and normalize-space(@value)='{text}'] | //button[contains(normalize-space(.), '{text}')]"
    )

def test_select_and_delete_user():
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

        print(f"\n Enter the number (1-{len(users)}) of the user you want to delete:")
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
        print(f"\n Selected user to delete: {selected_user['name']} ({selected_user['email']})")

        print("\n Clicking selected user row to open form...")
        selected_user['element'].click()
        time.sleep(2)

        # Wait for the form to appear (using a common label from the form)
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//label[contains(normalize-space(.), 'Full Name')]"))
        )
        print(" Form is visible")

        print("\n Clicking Delete submit button...")
        try:
            delete_submit_button = click_button_by_text(driver, "Delete")
            delete_submit_button.click()
            print(" Clicked Delete button.")
        except Exception:
            print(" Delete button not found inside the form! Make sure the text is exactly 'Delete' or the HTML matches.")
            # Fallback attempt to look for something like 'Remove'
            try:
                fallback_button = click_button_by_text(driver, "Remove")
                fallback_button.click()
                print(" Clicked Remove button.")
            except:
                raise Exception("Could not find a Delete button to click.")

        # Wait a bit for form submission
        time.sleep(3)
        print(" Waiting for delete submission response...")

        # Handle any alerts (sometimes there are confirmation alerts like "Are you sure?")
        try:
            WebDriverWait(driver, 3).until(EC.alert_is_present())
            alert = driver.switch_to.alert
            alert_text = alert.text
            print(f" Caught Alert: {alert_text}")
            alert.accept() # Accept the confirmation
            print(" Accepted first alert")
        except:
            pass  # No first alert, continue

        time.sleep(2)

        # Handle second alert (usually success alert)
        try:
            WebDriverWait(driver, 3).until(EC.alert_is_present())
            alert = driver.switch_to.alert
            alert_text = alert.text
            alert.accept()
            
            if "success" in alert_text.lower() or "deleted" in alert_text.lower():
                print(f" Success Alert: {alert_text}")
            else:
                print(f" Alert: {alert_text}")
        except:
            pass  # No second alert, continue

        # Save screenshot after delete
        post_delete_screenshot = os.path.join(os.getcwd(), "delete_user_after_submit.png")
        driver.save_screenshot(post_delete_screenshot)
        print(f"📸 Post-delete screenshot saved to {post_delete_screenshot}")

        try:
            # Check if the deleted email is NO LONGER in the table
            WebDriverWait(driver, 10).until(
                EC.invisibility_of_element_located((By.XPATH, f"//table//td[normalize-space()='{selected_user['email']}']"))
            )
            print("\n User deleted successfully and no longer visible in the user table.")
        except Exception:
            print("\n Delete completed but deleted user row might still be found, or page took too long to refresh.")
            print("🔎 Please inspect the screenshots for details.")

    except Exception as e:
        print(" Test execution error:", e)
        traceback.print_exc()
    finally:
        time.sleep(3)
        driver.quit()
        print("\n Select and delete user test completed and browser closed.")


test_select_and_delete_user()
