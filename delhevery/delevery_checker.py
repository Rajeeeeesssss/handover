import csv
import time

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException


# =====================================================
# CONFIGURATION
# =====================================================

DELHIVERY_URL = "https://www.delhivery.com/tracking"

INPUT_FILE = "1.txt"

PICKED_UP_FILE = "delhivery_picked_up_shipments.csv"

FAILED_FILE = "delhivery_not_picked_shipments.csv"


# =====================================================
# READ AWB NUMBERS
# =====================================================

def read_awbs():

    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        awbs = [

            line.strip()

            for line in file

            if line.strip()

        ]

    # Remove duplicate AWBs

    return list(

        dict.fromkeys(

            awbs

        )

    )


# =====================================================
# CLASSIFY STATUS
# =====================================================

def classify_status(status):

    status = status.lower().strip()


    if status == "in transit":

        return "Picked Up"


    elif status == "out for delivery":

        return "Picked Up"


    elif status == "delivered":

        return "Picked Up"


    elif status == "received at hub":

        return "Picked Up"


    elif status == "arrived at hub":

        return "Picked Up"


    elif status == "picked up":

        return "Picked Up"


    elif status == "pickup completed":

        return "Picked Up"


    elif status == "pending":

        return "Not Picked Up"


    elif status == "ready to ship":

        return "Not Picked Up"


    elif status == "ready for pickup":

        return "Not Picked Up"


    elif status == "shipment created":

        return "Not Picked Up"


    elif status == "manifested":

        return "Not Picked Up"


    elif status == "cancelled":

        return "Not Picked Up"


    elif status == "cancelled & rto":

        return "Not Picked Up"


    elif status == "rto":

        return "Not Picked Up"


    elif status == "lost":

        return "Not Picked Up"


    else:

        return "Unknown"


# =====================================================
# SELECT AWB TAB
# =====================================================

def select_awb_tab(driver, wait):

    awb_tab = wait.until(

        EC.element_to_be_clickable(

            (

                By.XPATH,

                "//a[contains(@class, 'tab-link') "
                "and normalize-space()='AWB']"

            )

        )

    )


    driver.execute_script(

        "arguments[0].scrollIntoView({block: 'center'});",

        awb_tab

    )


    time.sleep(

        0.3

    )


    try:

        awb_tab.click()

    except Exception:

        driver.execute_script(

            "arguments[0].click();",

            awb_tab

        )


# =====================================================
# FIND AWB INPUT
# =====================================================

def find_awb_input(driver, wait):

    inputs = wait.until(

        EC.presence_of_all_elements_located(

            (

                By.XPATH,

                "//input"

            )

        )

    )


    for input_element in inputs:

        if (

            input_element.is_displayed()

            and

            input_element.is_enabled()

        ):

            return input_element


    raise Exception(

        "AWB input field not found"

    )


# =====================================================
# FIND EXACT TRACK ORDER BUTTON
# =====================================================

def find_track_button(driver, wait):

    return wait.until(

        EC.presence_of_element_located(

            (

                By.XPATH,

                "//button[contains("
                "@class, 'otp-button') "
                "and normalize-space()='Track Order']"

            )

        )

    )


# =====================================================
# CLICK EXACT TRACK ORDER BUTTON
# =====================================================

def click_track_order(driver, wait):

    track_button = find_track_button(

        driver,

        wait

    )


    # Wait until visible

    wait.until(

        EC.visibility_of(

            track_button

        )

    )


    # Scroll into view

    driver.execute_script(

        "arguments[0].scrollIntoView({block: 'center'});",

        track_button

    )


    time.sleep(

        0.5

    )


    # Normal Selenium click

    try:

        track_button.click()


    except Exception:

        # JavaScript fallback

        driver.execute_script(

            "arguments[0].click();",

            track_button

        )


# =====================================================
# WAIT FOR TRACKING RESULT
# =====================================================

def wait_for_tracking_result(driver):

    def result_loaded(driver):

        page_text = driver.find_element(

            By.TAG_NAME,

            "body"

        ).text.lower()


        keywords = [

            "in transit",

            "out for delivery",

            "delivered",

            "received at hub",

            "arrived at hub",

            "picked up",

            "pickup completed",

            "ready for pickup",

            "ready to ship",

            "shipment created",

            "pending",

            "cancelled",

            "rto",

            "lost",

            "shipment not found",

            "tracking details not found"

        ]


        return any(

            keyword in page_text

            for keyword in keywords

        )


    WebDriverWait(

        driver,

        20,

        poll_frequency=0.2

    ).until(

        result_loaded

    )


# =====================================================
# EXTRACT STATUS
# =====================================================

def extract_status(driver):

    page_text = driver.find_element(

        By.TAG_NAME,

        "body"

    ).text.lower()


    statuses = [

        "out for delivery",

        "pickup completed",

        "picked up",

        "delivered",

        "in transit",

        "received at hub",

        "arrived at hub",

        "ready for pickup",

        "ready to ship",

        "shipment created",

        "pending",

        "cancelled & rto",

        "cancelled",

        "rto",

        "lost"

    ]


    for status in statuses:

        if status in page_text:

            return status


    return "Unknown"


# =====================================================
# SAVE CSV RESULTS
# =====================================================

def save_results(

    filename,

    results

):

    with open(

        filename,

        "w",

        newline="",

        encoding="utf-8"

    ) as file:


        writer = csv.DictWriter(

            file,

            fieldnames=[

                "AWB",

                "Actual Status",

                "Pickup Status"

            ]

        )


        writer.writeheader()


        writer.writerows(

            results

        )


# =====================================================
# MAIN PROGRAM
# =====================================================

def main():

    awbs = read_awbs()


    print("=" * 60)

    print(

        "DELHIVERY AWB CHECKER"

    )

    print("=" * 60)


    print(

        f"Total AWBs: {len(awbs)}"

    )


    # Chrome options

    chrome_options = Options()


    chrome_options.add_argument(

        "--start-maximized"

    )


    chrome_options.add_argument(

        "--disable-notifications"

    )


    chrome_options.add_argument(

        "--disable-popup-blocking"

    )


    chrome_options.add_argument(

        "--disable-extensions"

    )


    # Do NOT use eager page loading

    # because the Delhivery page is dynamically rendered.


    driver = webdriver.Chrome(

        options=chrome_options

    )


    wait = WebDriverWait(

        driver,

        20

    )


    picked_up = []


    not_picked_up = []


    try:


        # ---------------------------------------------
        # OPEN DELHIVERY
        # ---------------------------------------------

        driver.get(

            DELHIVERY_URL

        )


        # Wait for AWB tab

        wait.until(

            EC.presence_of_element_located(

                (

                    By.XPATH,

                    "//a[contains(@class, 'tab-link') "
                    "and normalize-space()='AWB']"

                )

            )

        )


        for index, awb in enumerate(

            awbs,

            start=1

        ):


            print()

            print(

                f"[{index}/{len(awbs)}] "

                f"Checking: {awb}"

            )


            try:


                # =====================================
                # STEP 1: SELECT AWB TAB
                # =====================================

                select_awb_tab(

                    driver,

                    wait

                )


                # =====================================
                # STEP 2: FIND AWB INPUT
                # =====================================

                tracking_input = find_awb_input(

                    driver,

                    wait

                )


                # =====================================
                # STEP 3: ENTER AWB
                # =====================================

                tracking_input.click()


                tracking_input.clear()


                tracking_input.send_keys(

                    awb

                )


                print(

                    "AWB entered"

                )


                # =====================================
                # STEP 4: CLICK TRACK ORDER
                # =====================================

                print(

                    "Clicking Track Order..."

                )


                click_track_order(

                    driver,

                    wait

                )


                print(

                    "Track Order clicked"

                )


                # =====================================
                # STEP 5: WAIT FOR RESULT
                # =====================================

                print(

                    "Reading result..."

                )


                wait_for_tracking_result(

                    driver

                )


                # Small wait for Vue rendering

                time.sleep(

                    0.8

                )


                # =====================================
                # STEP 6: EXTRACT STATUS
                # =====================================

                actual_status = extract_status(

                    driver

                )


                # =====================================
                # STEP 7: CLASSIFY STATUS
                # =====================================

                pickup_status = classify_status(

                    actual_status

                )


                print(

                    f"Actual Status: "

                    f"{actual_status.upper()}"

                )


                print(

                    f"Pickup Status: "

                    f"{pickup_status}"

                )


                result = {


                    "AWB": awb,


                    "Actual Status":

                        actual_status,


                    "Pickup Status":

                        pickup_status

                }


                if pickup_status == "Picked Up":


                    picked_up.append(

                        result

                    )


                else:


                    not_picked_up.append(

                        result

                    )


                # =====================================
                # STEP 8: RELOAD TRACKING PAGE
                # =====================================

                driver.get(

                    DELHIVERY_URL

                )


                wait.until(

                    EC.presence_of_element_located(

                        (

                            By.XPATH,

                            "//a[contains("
                            "@class, 'tab-link') "
                            "and "
                            "normalize-space()='AWB']"

                        )

                    )

                )


            except TimeoutException:


                print(

                    f"TIMEOUT: {awb}"

                )


                not_picked_up.append(

                    {


                        "AWB": awb,


                        "Actual Status":

                            "Timeout",


                        "Pickup Status":

                            "Unknown"

                    }

                )


                driver.get(

                    DELHIVERY_URL

                )


            except Exception as error:


                print(

                    f"ERROR: {awb}"

                )


                print(

                    error

                )


                not_picked_up.append(

                    {


                        "AWB": awb,


                        "Actual Status":

                            "Error",


                        "Pickup Status":

                            "Error"

                    }

                )


                driver.get(

                    DELHIVERY_URL

                )


    finally:


        driver.quit()


    # =============================================
    # SAVE RESULTS
    # =============================================

    save_results(

        PICKED_UP_FILE,

        picked_up

    )


    save_results(

        FAILED_FILE,

        not_picked_up

    )


    # =============================================
    # SUMMARY
    # =============================================

    print()

    print("=" * 60)

    print(

        "PROCESS COMPLETED"

    )

    print("=" * 60)


    print(

        f"Total Checked: {len(awbs)}"

    )


    print(

        f"Picked Up: {len(picked_up)}"

    )


    print(

        f"Not Picked / Unknown: "

        f"{len(not_picked_up)}"

    )


    print()

    print(

        f"Saved: {PICKED_UP_FILE}"

    )


    print(

        f"Saved: {FAILED_FILE}"

    )


# =====================================================
# RUN
# =====================================================

if __name__ == "__main__":

    main()