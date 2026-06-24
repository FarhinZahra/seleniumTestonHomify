from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By

url = 'http://localhost/Homyfi_/Homyfi/view/login.php'
options = Options()
service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service, options=options)
try:
    driver.get(url)
    inputs = driver.find_elements(By.TAG_NAME, 'input')
    print('INPUTS:')
    for inp in inputs:
        print('-', inp.get_attribute('name'), inp.get_attribute('type'), inp.get_attribute('id'), inp.get_attribute('placeholder'))
    buttons = driver.find_elements(By.TAG_NAME, 'button')
    print('BUTTONS:')
    for btn in buttons:
        print('-', btn.text, btn.get_attribute('type'))
    submits = driver.find_elements(By.CSS_SELECTOR, "input[type='submit']")
    print('SUBMITS:', len(submits))
    for s in submits:
        print('-', s.get_attribute('value'), s.get_attribute('name'))
finally:
    driver.quit()
