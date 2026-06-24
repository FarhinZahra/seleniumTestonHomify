import time
import requests
import os
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoAlertPresentException, UnexpectedAlertPresentException
import re

# Get user input for registration
print(" Enter registration details:")
try:
    fullName = input(" Full Name: ")
    email = input(" Email: ")
    phone = input(" Phone: ")
    role = input(" Role (Admin/Customer): ")
    gender = input(" Gender (Male/Female): ")
    password = input(" Password: ")
    confirmPass = input(" Confirm Password: ")
    nidFilePath = input(" NID File Path (optional, press Enter to skip): ")
except EOFError:
    print(" Input cancelled. Using test data instead...")
    # Fallback test data
    fullName = "Test User"
    email = "testuser@example.com"
    phone = "01726530439"
    role = "Customer"
    gender = "Male"
    password = "testpass123"
    confirmPass = "testpass123"
    nidFilePath = ""

REGISTRATION_URL = "http://localhost/Homyfi_/Homyfi/view/registration.php"
LOGIN_URL = "http://localhost/Homyfi_/Homyfi/view/login.php"

print(f" Testing registration for: {fullName} ({email})")

# Validation functions
def validate_email(email):
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(pattern, email)

def validate_phone(phone):
    return phone.isdigit() and len(phone) >= 11

def validate_registration_data(fullName, email, phone, role, gender, password, confirmPass):
    errors = []

    if not fullName.strip():
        errors.append(" Full Name cannot be empty!")

    if not validate_email(email):
        errors.append(" Invalid email format!")

    if not validate_phone(phone):
        errors.append(" Phone number must be at least 11 digits!")

    if role not in ["Admin", "Customer"]:
        errors.append(" Role must be 'Admin' or 'Customer'!")

    if gender not in ["Male", "Female"]:
        errors.append(" Gender must be 'Male' or 'Female'!")

    if len(password) < 6:
        errors.append(" Password must be at least 6 characters long!")

    if password != confirmPass:
        errors.append(" Password and confirm password do not match!")

    return errors

# Check if server is accessible
print("Checking server connectivity............")
try:
    response = requests.get(REGISTRATION_URL, timeout=5)
    if response.status_code == 200:
        print(" Server is accessible!")
    else:
        print(f" Server returned status {response.status_code}")
except requests.exceptions.ConnectionError:
    print(" ERROR: Cannot connect to server at http://localhost")
    print(" Please ensure the application is running on localhost")
    exit(1)
except Exception as e:
    print(f" Server check error: {e}")

# Validate input data
validation_errors = validate_registration_data(fullName, email, phone, role, gender, password, confirmPass)

if validation_errors:
    print("\n Validation Errors:")
    for error in validation_errors:
        print(error)
    print("\n Registration test cancelled due to validation errors.")
    exit(1)

print(" All validation passed! Starting registration test...")

def test_registration(fullName, email, phone, role, gender, password, confirmPass, nidFilePath):

    options = Options()
    driver = webdriver.Chrome(options=options)

    try:
        print("Opening registration page...")
        driver.get(REGISTRATION_URL)

        # Save screenshot for debugging
        driver.save_screenshot("registration_page_load.png")
        print("Screenshot saved as 'registration_page_load.png'")

        # Wait for page to load completely
        print("Waiting for page to load...")
        try:
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "input"))
            )
            print(" Page loaded successfully!")
        except:
            print(" Form elements not found after 15 seconds")
            print(f" Page title: {driver.title}")
            print(f" Page URL: {driver.current_url}")
            driver.save_screenshot("registration_error_page.png")
            raise

        # Fill registration form
        print(" Filling registration form...")

        # Full Name
        try:
            fullName_field = driver.find_element(By.ID, "fullName")
            fullName_field.clear()
            fullName_field.send_keys(fullName)
            print(" Entered full name")
        except:
            print(" Could not find full name field")

        # Email
        try:
            email_field = driver.find_element(By.ID, "email")
            email_field.clear()
            email_field.send_keys(email)
            print(" Entered email")
        except:
            print(" Could not find email field")

        # Phone
        try:
            phone_field = driver.find_element(By.ID, "phone")
            phone_field.clear()
            phone_field.send_keys(phone)
            print(" Entered phone")
        except:
            print(" Could not find phone field")

        # Role (Select dropdown)
        try:
            role_select = driver.find_element(By.ID, "role")
            # Click to open dropdown and select option
            role_select.click()
            time.sleep(0.5)
            if role == "Admin":
                driver.find_element(By.XPATH, "//option[text()='Admin']").click()
            else:
                driver.find_element(By.XPATH, "//option[text()='Customer']").click()
            print(f" Selected role: {role}")
        except:
            print(" Could not find or select role field")

        # Gender (Radio buttons)
        try:
            if gender == "Male":
                male_radio = driver.find_element(By.ID, "male")
                male_radio.click()
            else:
                female_radio = driver.find_element(By.ID, "female")
                female_radio.click()
            print(f" Selected gender: {gender}")
        except:
            print(" Could not find or select gender radio buttons")

        # Password
        try:
            password_field = driver.find_element(By.ID, "password")
            password_field.clear()
            password_field.send_keys(password)
            print(" Entered password")
        except:
            print(" Could not find password field")

        # Confirm Password
        try:
            confirm_field = driver.find_element(By.ID, "confirmPass")
            confirm_field.clear()
            confirm_field.send_keys(confirmPass)
            print(" Entered confirm password")
        except:
            print(" Could not find confirm password field")

        # NID File Upload (optional)
        if nidFilePath and os.path.exists(nidFilePath):
            try:
                file_input = driver.find_element(By.ID, "uploadFile")
                file_input.send_keys(os.path.abspath(nidFilePath))
                print(" Uploaded NID file")
            except:
                print(" Could not find or upload NID file")
        elif nidFilePath:
            print(" NID file path provided but file does not exist")

        time.sleep(2)

        # Submit form
        print("Submitting registration form...")
        try:
            submit_button = driver.find_element(By.ID, "button1")
            submit_button.click()
            print(" Clicked submit button")
        except:
            print(" Could not find submit button")

        time.sleep(3)  # Wait for processing

        # Check for success or errors
        print(" Checking registration result...")
        time.sleep(2)  # Give extra time for processing

        try:
            # Check for successful redirect to login page
            WebDriverWait(driver, 5).until(
                EC.url_to_be(LOGIN_URL)
            )
            print(" Registration successful! Redirected to login page.")
            driver.save_screenshot("registration_success.png")
            print(" Success screenshot saved as 'registration_success.png'")

        except TimeoutException:
            # Check for PHP validation errors in the spans
            try:
                error_spans = driver.find_elements(By.CSS_SELECTOR, "span[style*='color:red']")
                error_messages = [span.text.strip() for span in error_spans if span.text.strip()]

                if error_messages:
                    print(" Registration failed! Validation errors:")
                    for error in error_messages:
                        print(f"   - {error}")
                    driver.save_screenshot("registration_validation_errors.png")
                    print(" Validation errors screenshot saved as 'registration_validation_errors.png'")
                else:
                    # Check for success message or any indication
                    success_indicators = [
                        driver.find_elements(By.XPATH, "//*[contains(text(), 'success')]"),
                        driver.find_elements(By.XPATH, "//*[contains(text(), 'Success')]"),
                        driver.find_elements(By.XPATH, "//*[contains(text(), 'registered')]"),
                        driver.find_elements(By.XPATH, "//*[contains(text(), 'Registered')]")
                    ]

                    found_success = False
                    for indicators in success_indicators:
                        if indicators:
                            print(" Registration appears successful! Found success message.")
                            driver.save_screenshot("registration_success_message.png")
                            print(" Success message screenshot saved as 'registration_success_message.png'")
                            found_success = True
                            break

                    if not found_success:
                        # Check for any alert
                        try:
                            WebDriverWait(driver, 2).until(EC.alert_is_present())
                            alert = driver.switch_to.alert
                            alert_text = alert.text
                            alert.accept()
                            if "success" in alert_text.lower():
                                print(" Registration successful! Alert message:", alert_text)
                                driver.save_screenshot("registration_alert_success.png")
                                print(" Alert success screenshot saved as 'registration_alert_success.png'")
                            else:
                                print(" Registration failed! Alert message:", alert_text)
                                driver.save_screenshot("registration_alert_error.png")
                                print(" Alert error screenshot saved as 'registration_alert_error.png'")
                        except TimeoutException:
                            print(" Registration completed but no clear success/failure indication found.")
                            print(f" Current URL: {driver.current_url}")
                            print(" The form may have processed successfully but stayed on the same page.")
                            driver.save_screenshot("registration_unknown_result.png")
                            print(" Unknown result screenshot saved as 'registration_unknown_result.png'")
            except Exception as e:
                print(f" Error checking validation messages: {str(e)}")

    except Exception as e:
        print(" Test execution error:", str(e))
        try:
            driver.save_screenshot("registration_test_error.png")
            print(" Test error screenshot saved as 'registration_test_error.png'")
        except:
            pass

    finally:
        driver.quit()
        print(" Registration test completed and browser closed.")

test_registration(fullName, email, phone, role, gender, password, confirmPass, nidFilePath)