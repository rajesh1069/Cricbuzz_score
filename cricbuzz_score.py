
# ==========================================
# Project: Cricbuzz Cricket Score Bot
# Author: Rajagopal
# Course: Generative AI - Day 3
# Library: Playwright Sync API
# ==========================================

from playwright.sync_api import sync_playwright
from playwright.sync_api import TimeoutError
from pathlib import Path
from datetime import datetime
import re

# Configuration

URL = "https://www.cricbuzz.com/"

HEADLESS = False

MATCH_SELECTOR = ".carousal-list a"

SCORE_SELECTOR = (
    "span.font-medium.text-cbTxtPrim.truncate"
)

SCREENSHOT = (
    Path(__file__).resolve().parent / "score.png"
)


# Function to identify match status

def identify_status(match_text):

    text = match_text.lower()

    completed_keywords = [
        "won by",
        "match drawn",
        "match tied",
        "no result",
        "abandoned",
        "match cancelled"
    ]

    if any(word in text for word in completed_keywords):
        return "Completed / Ended"

    if "stumps" in text:
        return "In Progress - Stumps"

    if "lunch" in text or "tea break" in text:
        return "In Progress - Break"

    if re.search(r"\blive\b", text):
        return "Live"

    if "yet to begin" in text or "starts at" in text:
        return "Upcoming"

    return "Status Unconfirmed"


# Main automation function

def main():

    print("=" * 55)
    print("CRICBUZZ CRICKET SCORE AUTOMATION")
    print("=" * 55)

    print(
        "Captured at:",
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )

    print(
        "Browser mode:",
        "Headless" if HEADLESS else "Headed"
    )

    with sync_playwright() as p:

        browser = p.chromium.launch(
            headless=HEADLESS
        )

        page = None

        try:

            page = browser.new_page(
                viewport={
                    "width": 1440,
                    "height": 900
                }
            )

            print("\n[INFO] Opening Cricbuzz...")

            response = page.goto(
                URL,
                wait_until="domcontentloaded",
                timeout=60000
            )

            if response and response.status >= 400:
                raise RuntimeError(
                    f"Website returned HTTP {response.status}"
                )

            print("[INFO] Waiting for match cards...")

            matches = page.locator(MATCH_SELECTOR)

            matches.first.wait_for(
                state="visible",
                timeout=20000
            )

            print("[INFO] Waiting for score elements...")

            scores = page.locator(
                f"{MATCH_SELECTOR} {SCORE_SELECTOR}"
            )

            try:
                scores.first.wait_for(
                    state="attached",
                    timeout=15000
                )
            except TimeoutError:
                print("[INFO] No score elements found yet.")

            total_matches = matches.count()

            print(f"[INFO] Match links found: {total_matches}")

            live_count = 0
            ongoing_count = 0
            score_count = 0
            seen_matches = set()

            for index in range(total_matches):

                match = matches.nth(index)

                match_text = match.inner_text().strip()

                if not match_text:
                    continue

                if match_text in seen_matches:
                    continue

                seen_matches.add(match_text)

                score_elements = match.locator(
                    SCORE_SELECTOR
                )

                score_values = [
                    value.strip()
                    for value in score_elements.all_inner_texts()
                    if re.fullmatch(
                        r"\d+(?:[-/]\d+)?"
                        r"(?:\s*\([\d.]+\))?",
                        value.strip()
                    )
                ]

                status = identify_status(match_text)

                if status == "Live":
                    live_count += 1

                elif status.startswith("In Progress"):
                    ongoing_count += 1

                if not score_values:
                    continue

                score_count += 1

                print("\n" + "-" * 55)
                print(f"MATCH {score_count}")
                print("-" * 55)

                print(match_text)

                print(
                    "\nExtracted Scores:",
                    " | ".join(score_values)
                )

                print("Detected Status:", status)

            # Display summary

            print("\n" + "=" * 55)
            print("CRICKET MATCH SUMMARY")
            print("=" * 55)

            print(f"Matches with scores : {score_count}")
            print(f"Confirmed live      : {live_count}")
            print(f"Ongoing at break    : {ongoing_count}")

            if live_count == 0:
                print(
                    "\n[INFO] No explicitly live match "
                    "was identified in the captured cards."
                )

            if score_count == 0:
                print(
                    "[INFO] No valid cricket scores found."
                )

        except TimeoutError:

            print("\n[INFO] Match data could not be located.")
            print(
                "There may be no matches, the website "
                "may be slow, or the layout may have changed."
            )

        except Exception as error:

            print(f"\n[ERROR] {error}")

        finally:

            # Save screenshot even if no scores are found

            if page is not None:

                try:

                    page.screenshot(
                        path=str(SCREENSHOT),
                        full_page=True,
                        timeout=30000
                    )

                    print(
                        f"\n[SUCCESS] Screenshot saved: "
                        f"{SCREENSHOT}"
                    )

                except Exception as error:

                    print(
                        f"[ERROR] Screenshot failed: {error}"
                    )

            browser.close()

            print("[INFO] Browser closed.")


if __name__ == "__main__":
    main()
HEADLESS = False