import time
import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Get credentials from user input
print("Enter your login credentials: ")
username = input("Email: ")
password = input("Password: ")

LOGIN_URL = "http://localhost/Homyfi_/Homyfi/view/login.php"
DASHBOARD_URL = "http://localhost/Homyfi_/Homyfi/view/userdashboard.php"

print(f"Testing login with username: {username}")

# Check if server is accessible
print("Checking server connectivity...........")
try:
    response = requests.get(LOGIN_URL, timeout=5)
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

def test_login(username, password):

    options = Options()
    driver = webdriver.Chrome(options=options)

    try:
        print("@@@@  Opening login page.........")
        driver.get(LOGIN_URL)
        
        # Save screenshot for debugging
        driver.save_screenshot("page_load.png")
        print(" Screenshot saved as 'page_load.png'")
        
        # Wait for page to load completely - look for any input field
        print("#### Waiting for page to load...")
        try:
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "input"))
            )
            print(" Page loaded successfully!")
        except:
            print(" Form elements not found after 15 seconds")
            print(f"Page title: {driver.title}")
            print(f"Page URL: {driver.current_url}")
            driver.save_screenshot("error_page.png")
            raise

        # Try multiple selector approaches
        print("Entering credentials......")
        
        # Try to find and fill email field
        email_selectors = ["input[type='email']", "input[name='email']", "input[name='username']", "input[placeholder*='mail']"]
        password_selectors = ["input[type='password']", "input[name='password']"]
        
        email_field = None
        password_field = None
        
        for selector in email_selectors:
            try:
                email_field = driver.find_element(By.CSS_SELECTOR, selector)
                print(f" Found email field with selector: {selector}")
                break
            except:
                continue
        
        if not email_field:
            # Try by X-path or text
            try:
                email_field = driver.find_element(By.XPATH, "//input[contains(@placeholder, 'mail') or contains(@placeholder, 'email') or contains(@placeholder, 'Email')]")
                print(" Found email field by XPath")
            except:
                pass
        
        for selector in password_selectors:
            try:
                password_field = driver.find_element(By.CSS_SELECTOR, selector)
                print(f" Found password field with selector: {selector}")
                break
            except:
                continue
        
        if email_field:
            email_field.send_keys(username)
        else:
            print(" Could not find email field!")
            return
            
        if password_field:
            password_field.send_keys(password)
        else:
            print(" Could not find password field!")
            return
        
        time.sleep(1)
        print("Clicking login button........")
        
        # Find and click login button
        login_button_selectors = ["button:contains('Login')", "input[type='button']", "button", "input[value='Login']"]
        button_found = False
        
        for selector in login_button_selectors:
            try:
                if selector.startswith("button:contains"):
                    button = driver.find_element(By.XPATH, "//button[contains(text(), 'Login')]")
                else:
                    button = driver.find_element(By.CSS_SELECTOR, selector)
                button.click()
                button_found = True
                print(f" Clicked login with selector: {selector}")
                break
            except:
                continue
        
        if not button_found:
            try:
                driver.find_element(By.XPATH, "//button[text()='Login']").click()
                print(" Clicked login button")
            except:
                print(" Could not find login button")
        
        time.sleep(3)

        try:
            # SUCCESSFUL LOGIN: check if redirected to Home
            WebDriverWait(driver, 5).until(
                EC.url_to_be(DASHBOARD_URL)
            )
            print(" Login successful! Test passed.")
            driver.save_screenshot("login_success.png")
            print("....... :) :) Success screenshot saved as 'login_success.png'")
            time.sleep(2)

        except:
            # UNSUCCESSFUL LOGIN: look for error message
            try:
                driver.save_screenshot("login_fail.png")
                print(" Failure screenshot saved as 'login_fail.png'")
                WebDriverWait(driver, 5).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "span[style='color:red;']"))
                )
                print(" Login failed! Invalid username or password.")
            except:
                print(" Login attempt completed but no redirect or error message found.")
                print(f"Current URL: {driver.current_url}")
            time.sleep(2)

    except Exception as e:
        print(" Test execution error:", str(e))

    finally:
        driver.quit()
        print(" Test completed and browser closed.") 

test_login(username, password)
