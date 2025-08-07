import time
import traceback
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

# Constants
URL = "https://careers.zimmerbiomet.com/us/en/all-jobs?utm_source=HelloBar&utm_campaign=AllSearch"
CSV_FILE = 'zimmerbiomet_openings.csv'

# Chrome options
options = webdriver.ChromeOptions()
options.add_argument('--no-sandbox')
options.add_argument('--disable-dev-shm-usage')
options.add_argument('--start-maximized')
options.add_experimental_option("excludeSwitches", ["enable-automation"])
options.add_experimental_option('useAutomationExtension', False)

# Data dictionary
zimmerbiomet = {
    "Job Title": [],
    "Location": [],
    "Category": [],
    "URL": [],
    "Job Type": [],
    "Date Posted": [],
    "Job Description" : []
}

def pop_upcookies(driver):
# Handle first popup
        try:
            close_popup_btn = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, "//button[@aria-label='close']"))
            )
            close_popup_btn.click()
            print("Closed initial popup.")
        except:
            print("Initial popup not present.")

        # Handle cookie popup
        try:
            cookie_btn = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, "//button[.//ppc-content[contains(text(), 'Allow')]]"))
            )
            cookie_btn.click()
            print("Closed cookie banner.")
        except:
            print("Cookie banner not present.")


# def extract_text(driver, xpath, replace_from="", replace_to=""):
#     try:
#         text = driver.find_element(By.XPATH, xpath).text
#         return text.replace(replace_from, replace_to).strip()
#     except:
#         return ""

def get_all_jobs():
    print("🚀 Launching browser...")
    driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()), options=options)

    try:
        driver.get(URL)
        wait = WebDriverWait(driver, 20)
        time.sleep(5)
        pop_upcookies(driver)

        while True:
            time.sleep(3)  # Let job cards load
            jobs = driver.find_elements(By.XPATH, "//div[contains(@class, 'content-block')]/ul/li/div/div/span/a")
            job_desc = driver.find_elements(By.XPATH,"//p[@data-ph-at-id='jobdescription-text']")
            for desc_txt in job_desc:
                desc = desc_txt.text
                zimmerbiomet["Job Description"].append(desc)
            jobs_url = [job.get_attribute("href") for job in jobs]

            for job_url in jobs_url:
                driver.execute_script("window.open(arguments[0]);", job_url)
                driver.switch_to.window(driver.window_handles[-1])
                time.sleep(3)

                try:
                    # job_title = extract_text(driver, "//div[contains(@class, 'job-info')]/@data-ph-at-job-title-text")

                    # title = job_title.split(' -')[0].strip()

                    # # Extract job location
                    # location = extract_text(driver, "//div[contains(@class, 'job-info')]/@data-ph-at-job-location-text")

                    # # Extract job category
                    # category =  extract_text(driver, "//div[contains(@class, 'job-info')]/@data-ph-at-job-category-text")


                    # # Extract job type (employment type)
                    # job_type = extract_text(driver, "//div[contains(@class, 'job-info')]/@data-ph-at-job-type-text")

                    # post_date = extract_text(driver, "//div[contains(@class, 'job-info')]/@data-ph-at-job-post-date-text")

                    job_info_div = driver.find_element(By.XPATH, "//div[contains(@class, 'job-info')]")

                    title = job_info_div.get_attribute("data-ph-at-job-title-text")
                    location = job_info_div.get_attribute("data-ph-at-job-location-text")
                    category = job_info_div.get_attribute("data-ph-at-job-category-text")
                    job_type = job_info_div.get_attribute("data-ph-at-job-type-text")
                    post_date = job_info_div.get_attribute("data-ph-at-job-post-date-text")


                    # Close job tab and switch back
                    driver.close()
                    driver.switch_to.window(driver.window_handles[0])

                    # Append data
                    zimmerbiomet["Job Title"].append(title)
                    zimmerbiomet["Location"].append(location)
                    zimmerbiomet["Category"].append(category)
                    zimmerbiomet["URL"].append(job_url)
                    zimmerbiomet["Job Type"].append(job_type)
                    zimmerbiomet["Date Posted"].append(post_date)


                except Exception as e:
                    print(f"❌ Error parsing job: {e}")
                    driver.close()
                    driver.switch_to.window(driver.window_handles[0])

            # Pagination
            try:
                next_button = driver.find_element(By.XPATH, "//a[@data-ph-at-id='pagination-next-link' and not(contains(@class, 'aurelia-hide'))]")
                driver.execute_script("arguments[0].scrollIntoView(true);", next_button)
                time.sleep(1)
                next_button.click()
                time.sleep(3)  # Wait for new page to load
            except:
                print("Reached last page.")
                break

    except Exception as e:
        print("🚨 Fatal error occurred!")
        traceback.print_exc()
    finally:
        driver.quit()
        print("🛑 Browser closed")

if __name__ == "__main__":
    get_all_jobs()
    pd.DataFrame(zimmerbiomet).to_csv(CSV_FILE, index=False, encoding='utf-8')
    print(f"✅ Data saved to {CSV_FILE}")
