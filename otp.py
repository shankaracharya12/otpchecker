from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
import time
import pytesseract  # For OCR
from PIL import Image

class OTPChecker:
    def __init__(self, driver_path=None, timeout=10):
        """Initialize with optional custom driver path"""
        self.driver = webdriver.Chrome(executable_path=driver_path) if driver_path else webdriver.Chrome()
        self.timeout = timeout
        
    def wait_for_element(self, locator, condition=EC.presence_of_element_located):
        """Wait for element with configurable condition"""
        try:
            return WebDriverWait(self.driver, self.timeout).until(
                condition(locator)
            )
        except TimeoutException:
            raise Exception(f"Element not found within {self.timeout}s")
            
    def check_text_otp(self, locator, digits=6, max_retries=3):
        """Check standard text-based OTP with retry logic"""
        for attempt in range(max_retries):
            try:
                element = self.wait_for_element(locator)
                value = element.get_attribute("value")
                
                if len(value) == digits and value.isdigit():
                    return True
            except Exception as e:
                print(f"Attempt {attempt+1} failed: {e}")
                time.sleep(1)
        return False
        
    def check_image_otp(self, img_locator, digits=6, max_retries=3):
        """Check OCR-based OTP with retry logic"""
        for attempt in range(max_retries):
            try:
                img_element = self.wait_for_element(img_locator)
                # Take screenshot of image
                img_element.screenshot("otp.png")
                # Use OCR to extract text
                ocr_text = pytesseract.image_to_string(Image.open("otp.png")).strip()
                
                if len(ocr_text) == digits and ocr_text.isdigit():
                    return True
            except Exception as e:
                print(f"Attempt {attempt+1} failed: {e}")
                time.sleep(1)
        return False
        
    def close(self):
        self.driver.quit()

# Example usage
checker = OTPChecker(timeout=15)

try:
    checker.driver.get("https://example.com/otp-page")
    
    # Text-based OTP check
    if checker.check_text_otp((By.ID, "otp-input"), 4):
        print("Valid text OTP detected!")
    
    # Image-based OTP check
    elif checker.check_image_otp((By.ID, "otp-image"), 6):
        print("Valid OCR OTP detected!")
        
finally:
    checker.close()
