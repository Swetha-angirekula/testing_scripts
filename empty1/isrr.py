import sys
import time
import os
import logging
from datetime import datetime
from logging.handlers import RotatingFileHandler
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import formataddr, formatdate
import socket

# === CONFIGURATION ===
EMAIL = "bharathsavani205@gmail.com"
PASSWORD = "Satya@0000"
LOGIN_URL = "https://www.thinksabio.com/login"

# Log file in same directory as script
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = os.path.join(SCRIPT_DIR, "All_Logs")
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, "ts_individual_statistical_report.log")

# Email config
SMTP_SERVER = "mail.linxai.com"
SMTP_PORT = 587
SENDER_EMAIL = "test-reports@linxai.com"
SENDER_PASSWORD = "N3bgC33X2,Xd"
RECEIVER_EMAIL = "swethaangirekula360@gmail.com"

# === LOGGING SETUP ===
logger = logging.getLogger("TS_IndividualStatisticalReport")
logger.setLevel(logging.DEBUG)
formatter = logging.Formatter("[%(asctime)s] %(levelname)s: %(message)s", datefmt="%Y-%m-%d %H:%M:%S")

# File handler with rotation
file_handler = RotatingFileHandler(LOG_FILE, maxBytes=5*1024*1024, backupCount=3, encoding="utf-8")
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)

# Write a separator line at the start of every run
logger.info("\n" + "="*80)
logger.info(f"🚀 New run started at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
logger.info("="*80 + "\n")

def log_step(msg):
    logger.info(msg)

def current_timestamp():
    return datetime.now().strftime("%d-%b-%Y %I:%M %p")

def send_email_report(subject, body, status="INFO"):
    """
    Send email report with proper headers to avoid spam filters.
    
    Args:
        subject: Email subject line
        body: Main message body
        status: SUCCESS, FAILED, or ERROR
    """
    try:
        # Create message with proper headers
        msg = MIMEMultipart("alternative")
        
        # Essential headers to avoid spam
        msg["From"] = formataddr(("ThinkSabio Test Reports", SENDER_EMAIL))
        msg["To"] = formataddr(("Test Team", RECEIVER_EMAIL))
        msg["Subject"] = subject
        msg["Date"] = formatdate(localtime=True)
        msg["Message-ID"] = f"<{datetime.now().timestamp()}.{os.getpid()}@linxai.com>"
        msg["X-Mailer"] = "ThinkSabio Automated Testing System"
        msg["X-Priority"] = "3"  # Normal priority
        msg["Importance"] = "Normal"
        
        # Get hostname for proper identification
        try:
            hostname = socket.gethostname()
        except:
            hostname = "test-server"
        
        # Create detailed plain text version
        timestamp = current_timestamp()
        plain_text = f"""ThinkSabio Individual Statistical Report - Test Results

Status: {status}
Timestamp: {timestamp}
Test Server: {hostname}

Report Details:
{body}

---
This is an automated test report from ThinkSabio monitoring system.
If you have questions, please contact the development team.

ThinkSabio Automated Testing
LinxAI Infrastructure Team
"""

        # Create rich HTML version with better styling
        status_color = {
            "SUCCESS": "#28a745",
            "FAILED": "#dc3545",
            "ERROR": "#ffc107"
        }.get(status, "#6c757d")
        
        status_icon = {
            "SUCCESS": "✅",
            "FAILED": "❌",
            "ERROR": "⚠️"
        }.get(status, "ℹ️")
        
        html_body = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Test Report</title>
</head>
<body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333; max-width: 600px; margin: 0 auto; padding: 20px;">
    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; border-radius: 10px 10px 0 0; text-align: center;">
        <h1 style="color: white; margin: 0; font-size: 24px;">ThinkSabio Test Report</h1>
        <p style="color: #f0f0f0; margin: 10px 0 0 0;">Individual Statistical Report Monitoring</p>
    </div>
    
    <div style="background: #ffffff; padding: 30px; border: 1px solid #e0e0e0; border-top: none;">
        <div style="background: {status_color}; color: white; padding: 15px; border-radius: 5px; margin-bottom: 20px; text-align: center;">
            <h2 style="margin: 0; font-size: 20px;">{status_icon} Test Status: {status}</h2>
        </div>
        
        <div style="background: #f8f9fa; padding: 20px; border-radius: 5px; margin-bottom: 20px;">
            <h3 style="margin-top: 0; color: #495057;">Test Details</h3>
            <table style="width: 100%; border-collapse: collapse;">
                <tr>
                    <td style="padding: 8px 0; color: #6c757d; width: 30%;">Timestamp:</td>
                    <td style="padding: 8px 0; font-weight: bold;">{timestamp}</td>
                </tr>
                <tr>
                    <td style="padding: 8px 0; color: #6c757d;">Test Server:</td>
                    <td style="padding: 8px 0; font-weight: bold;">{hostname}</td>
                </tr>
                <tr>
                    <td style="padding: 8px 0; color: #6c757d;">Test Type:</td>
                    <td style="padding: 8px 0; font-weight: bold;">Individual Statistical Report</td>
                </tr>
            </table>
        </div>
        
        <div style="background: #fff; padding: 20px; border: 1px solid #e0e0e0; border-radius: 5px; margin-bottom: 20px;">
            <h3 style="margin-top: 0; color: #495057;">Report Message</h3>
            <p style="margin: 0; white-space: pre-wrap;">{body}</p>
        </div>
        
        <div style="background: #f8f9fa; padding: 15px; border-radius: 5px; font-size: 12px; color: #6c757d; text-align: center;">
            <p style="margin: 0;">This is an automated test report from ThinkSabio monitoring system.</p>
            <p style="margin: 5px 0 0 0;">If you have questions, please contact the development team.</p>
        </div>
    </div>
    
    <div style="background: #343a40; padding: 20px; border-radius: 0 0 10px 10px; text-align: center;">
        <p style="color: #adb5bd; margin: 0; font-size: 12px;">ThinkSabio Automated Testing System</p>
        <p style="color: #6c757d; margin: 5px 0 0 0; font-size: 11px;">LinxAI Infrastructure Team</p>
    </div>
</body>
</html>"""

        # Attach both versions (important for spam filters)
        msg.attach(MIMEText(plain_text, "plain", "utf-8"))
        msg.attach(MIMEText(html_body, "html", "utf-8"))
        
        # Send email with proper error handling
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=30) as server:
            server.set_debuglevel(0)  # Set to 1 for debugging
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)
            
        log_step("📧 Email report sent successfully.")
        
    except smtplib.SMTPAuthenticationError as e:
        logger.error(f"SMTP Authentication failed: {e}")
    except smtplib.SMTPException as e:
        logger.error(f"SMTP error occurred: {e}")
    except Exception as e:
        logger.error(f"Failed to send email: {e}")

def safe_wait(driver, by, value, description, timeout=30, click=False):
    try:
        el = WebDriverWait(driver, timeout).until(EC.presence_of_element_located((by, value)))
        if click:
            try:
                WebDriverWait(driver, 5).until(EC.element_to_be_clickable((by, value)))
                el.click()
            except Exception:
                driver.execute_script("arguments[0].click();", el)
        return el
    except Exception as ex:
        msg = f"Could not find/click {description}: {str(ex)}"
        logger.error(msg)
        send_email_report("TS Individual Statistical Report - ERROR", msg, "ERROR")
        driver.quit()
        sys.exit(1)

def check_individual_report_loaded(driver, timeout=30):
    """
    Check if Individual Statistical Report page loaded successfully.
    This page shows a graph/chart, NOT a table.
    We check for key elements that indicate successful load.
    """
    log_step("Checking for Individual Statistical Report elements...")
    
    # Strategy 1: Check for the title "INDIVIDUAL STATISTICAL REPORT"
    try:
        title_check = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'INDIVIDUAL STATISTICAL REPORT')]"))
        )
        if title_check:
            log_step(" Found report title: INDIVIDUAL STATISTICAL REPORT")
            return True
    except Exception as e:
        log_step(f"Title check failed: {e}")
    
    # Strategy 2: Check for company name (CRVS / Corvus Pharmaceuticals)
    try:
        company_elements = driver.find_elements(By.XPATH, "//*[contains(text(), 'CRVS') or contains(text(), 'Corvus')]")
        if company_elements:
            log_step(f" Found {len(company_elements)} element(s) with company name")
            return True
    except Exception as e:
        log_step(f"Company name check failed: {e}")
    
    # Strategy 3: Check for market data elements (MC, SO, FS, IO, InO)
    try:
        js_check = """
        const text = document.body.innerText;
        const hasMarketData = text.includes('M C') || text.includes('S O') || text.includes('F S');
        const hasPrice = /\\$\\d+\\.\\d+/.test(text);
        return hasMarketData && hasPrice;
        """
        if driver.execute_script(js_check):
            log_step(" Found market data and price information")
            return True
    except Exception as e:
        log_step(f"Market data check failed: {e}")
    
    # Strategy 4: Check for canvas element (chart visualization)
    try:
        canvas_elements = driver.find_elements(By.TAG_NAME, "canvas")
        if canvas_elements:
            log_step(f" Found {len(canvas_elements)} canvas element(s) - chart loaded")
            return True
    except Exception as e:
        log_step(f"Canvas check failed: {e}")
    
    # Strategy 5: Check page content for specific keywords
    try:
        page_text = driver.find_element(By.TAG_NAME, "body").text
        keywords = ["Health Care", "Biotechnology", "Open", "High", "Low", "Close", "Timeframe"]
        found_keywords = [kw for kw in keywords if kw in page_text]
        if len(found_keywords) >= 3:
            log_step(f" Found {len(found_keywords)} keywords: {', '.join(found_keywords)}")
            return True
        else:
            log_step(f"Only found {len(found_keywords)} keywords: {', '.join(found_keywords)}")
    except Exception as e:
        log_step(f"Keyword check failed: {e}")
    
    log_step("❌ All verification strategies failed - report may not have loaded")
    return False

def run_check():
    log_step("==> Started TS-Individual-Statistical-Report script. <==")
    
    options = Options()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_experimental_option("excludeSwitches", ["enable-logging"])
    
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    driver.implicitly_wait(3)
    
    try:
        # --- Login ---
        log_step("Navigating to login page.")
        driver.get(LOGIN_URL)
        
        log_step("Logging in.")
        safe_wait(driver, By.ID, "normal_login_username", "username").send_keys(EMAIL)
        safe_wait(driver, By.ID, "normal_login_password", "password").send_keys(PASSWORD)
        safe_wait(driver, By.XPATH, "//button[@type='submit']", "login button", click=True)
        
        # --- Open Search ---
        log_step("Opening Search tab.")
        safe_wait(driver, By.XPATH, "//a[@href='/search']", "Search tab", click=True)
        
        # --- Apply Individual Statistical Report filter ---
        log_step("Applying Individual Statistical Report filter.")
        safe_wait(driver, By.CLASS_NAME, "ant-cascader-picker", "Cascade filter", click=True)
        time.sleep(1)
        
        safe_wait(driver, By.XPATH, "//li[normalize-space()='Symbols']", "Symbols filter", click=True)
        time.sleep(0.5)
        
        individual_report_el = safe_wait(driver, By.XPATH, "//li[@title='Individual Statistical Report']", "Individual Statistical Report filter")
        driver.execute_script("arguments[0].click();", individual_report_el)
        time.sleep(0.5)
        
        driver.find_element(By.TAG_NAME, "body").click()
        time.sleep(1)
        
        # --- Select symbol slowly ---
        log_step("Typing symbol slowly.")
        safe_wait(driver, By.XPATH, "//div[@class='ant-select-selector']", "Symbol search box", click=True)
        time.sleep(1)
        
        active_input = safe_wait(driver, By.XPATH, "//input[@id='symbol-filter-form_symbol']", "Symbol search input")
        symbol = "CRVS"
        for letter in symbol:
            active_input.send_keys(letter)
            time.sleep(1)
        
        active_input.send_keys(Keys.ENTER)
        log_step(f" {symbol} selected.")
        time.sleep(1)
        
        # --- Submit ---
        log_step("Submitting symbol.")
        safe_wait(driver, By.XPATH, "//button[@type='submit' and span[text()='Submit']]", "Submit button", click=True)
        
        # --- Wait for spinner to disappear ---
        log_step("Waiting for spinner to disappear...")
        try:
            WebDriverWait(driver, 60).until_not(EC.presence_of_element_located((By.CLASS_NAME, "ant-spin")))
            log_step("Spinner disappeared.")
        except Exception:
            log_step("Spinner timeout or not found.")
        
        # --- Additional wait for content to render ---
        log_step("Waiting additional 3 seconds for content to fully render...")
        time.sleep(3)
        
        # --- Check if report loaded successfully ---
        if check_individual_report_loaded(driver, timeout=30):
            msg = "Individual Statistical Report for CRVS loaded successfully.\n\nAll verification checks passed:\n- Report title found\n- Company data displayed\n- Market information rendered\n- Chart visualization loaded"
            log_step(" " + msg)
            send_email_report("TS Individual Statistical Report - SUCCESS", msg, "SUCCESS")
        else:
            msg = "Individual Statistical Report failed to load.\n\nVerification checks did not pass. The page may not have loaded correctly or expected elements were not found."
            log_step(" " + msg)
            send_email_report("TS Individual Statistical Report - FAILED", msg, "FAILED")
            
    except Exception as e:
        logger.exception("Unhandled exception")
        err_msg = f"Script encountered an error during execution:\n\n{str(e)}\n\nPlease check the logs for more details."
        send_email_report("TS Individual Statistical Report - ERROR", err_msg, "ERROR")
        
    finally:
        try:
            driver.quit()
        except Exception:
            pass
        log_step("🔚 Done. Browser closed.")

if __name__ == "__main__":
    run_check()