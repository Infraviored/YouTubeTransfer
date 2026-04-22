import time
import os
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

class HistoryTrainer:
    def __init__(self, driver=None):
        self.driver = driver
        self.WATCH_DURATION = 3  # Seconds to "watch" each video

    def find_chrome_binary(self):
        """Find Chrome binary location on the system."""
        possible_locations = [
            "/opt/google/chrome/google-chrome",
            "/usr/bin/google-chrome-stable",
            "/usr/bin/google-chrome",
            "/usr/bin/chromium-browser",
            "/usr/bin/chromium",
            "/snap/bin/chromium",
            "/usr/local/bin/chrome",
            "/opt/google/chrome/chrome",
        ]
        for location in possible_locations:
            if os.path.isfile(location) or os.path.islink(location):
                try:
                    real_path = os.path.realpath(location)
                    if os.path.isfile(real_path):
                        return real_path
                except:
                    return location
        return None

    def get_secure_driver(self):
        """Create a new Chrome driver with security bypasses."""
        options = Options()
        chrome_binary = self.find_chrome_binary()
        if chrome_binary:
            options.binary_location = chrome_binary
        
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("--mute-audio")
        options.add_argument("--start-maximized")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36")
        options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
        options.add_experimental_option("useAutomationExtension", False)

        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=options)
        except:
            self.driver = webdriver.Chrome(options=options)

        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        return self.driver

    def parse_history(self, html_path, limit=None):
        """Parse watch-history.html and return a list of video titles and URLs."""
        if not os.path.exists(html_path):
            print(f"Error: History file not found at {html_path}")
            return []

        print(f"Parsing history file: {html_path}...")
        with open(html_path, "r", encoding="utf-8") as f:
            soup = BeautifulSoup(f, "html.parser")

        video_entries = []
        content_cells = soup.find_all("div", class_="content-cell")
        
        for cell in content_cells:
            if limit and len(video_entries) >= limit:
                break
                
            links = cell.find_all("a")
            video_link = None
            video_title = "Unknown Title"
            
            for link in links:
                href = link.get("href", "")
                if "watch?v=" in href:
                    video_link = href
                    video_title = link.get_text()
                    break

            if video_link:
                # The date is usually the last text node in the cell
                # We'll keep it as a string for now and parse in main.py
                date_str = cell.get_text(separator="|").split("|")[-1].strip()
                video_entries.append({
                    "title": video_title,
                    "url": video_link,
                    "date": date_str
                })

        print(f"Found {len(video_entries)} videos in history.")
        # Start with the OLDEST (Takeout is newest first)
        video_entries.reverse()
        return video_entries

    def train(self, video_entries):
        """Iterate through videos and load them in the browser."""
        if not self.driver:
            self.get_secure_driver()
            self.driver.get("https://www.youtube.com")
            print("Please log in to your NEW account to start training.")
            input("Press Enter once you are logged in and ready...")
        
        # We assume main.py or the previous step handled the login wait
        total = len(video_entries)
        print(f"\nStarting algorithm training with {total} videos...")
        
        for i, entry in enumerate(video_entries, 1):
            print(f"[{i}/{total}] Watching: {entry['title']} ({entry['date']})")
            try:
                self.driver.get(entry['url'])
                # Wait for video player or a specific time
                time.sleep(self.WATCH_DURATION)
            except Exception as e:
                print(f"Error loading video {i}: {e}")
                
        print("\nAlgorithm training complete!")
