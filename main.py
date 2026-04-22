#!/usr/bin/env python3
from channel_extractor import ChannelExtractor
from channel_subscriber import ChannelSubscriber
from history_trainer import HistoryTrainer
import os
import time
import zipfile
import shutil
import sys

TAKEOUT_URL = "https://takeout.google.com/settings/takeout"

def handle_zip(zip_path):
    """Unzip the takeout archive into takeout_data folder."""
    target_dir = os.path.join(os.getcwd(), "takeout_data")
    if os.path.exists(target_dir):
        print(f"\n[!] Warning: {target_dir} already exists. Overwriting...")
        shutil.rmtree(target_dir)
    
    print(f"Extracting {zip_path} to {target_dir}...")
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(target_dir)
        print("Extraction complete!")
        return True
    except Exception as e:
        print(f"Error extracting zip: {e}")
        return False

def main():
    print("\n" + "=" * 58)
    print("Welcome to YouTubeTransfer!".center(58))
    print("=" * 58)
    print("\n[Recommended] GOOGLE TAKEOUT METHOD:")
    print(f"  - Request your data at: {TAKEOUT_URL}")
    print("  - Once you have the ZIP file, this tool processes it automatically.")
    print("\n[Fallback] BROWSER EXTRACTION METHOD:")
    print("  - Directly extract from your old account via browser.")
    print("-" * 58)

    # 1. DATA SOURCE SELECTION
    takeout_base = os.path.join(os.getcwd(), "takeout_data")
    
    print("\nStep 1: Choose your data source")
    print("1) Google Takeout ZIP file (Best)")
    print("2) Existing 'takeout_data' folder")
    print("3) Browser Extraction (Subscriptions only)")
    
    source_choice = input("\nSelect source (1-3): ").strip()

    channels = []
    history_videos = []
    can_train = False

    if source_choice == '1':
        zip_path = input("Enter the path to your Takeout ZIP file: ").strip().replace('"', '').replace("'", "")
        if not os.path.exists(zip_path) or not handle_zip(zip_path):
            print("Zip file error. Exiting.")
            return
        can_train = True
    elif source_choice == '2':
        if not os.path.exists(takeout_base):
            print(f"Error: {takeout_base} not found.")
            return
        can_train = True
    elif source_choice == '3':
        print("\nExtracting subscriptions via browser...")
        extractor = ChannelExtractor()
        channels = extractor.get_channel_list()
        can_train = False
    else:
        print("Invalid choice.")
        return

    # Load Takeout data
    if can_train:
        takeout_csv = os.path.join(takeout_base, "Takeout/YouTube and YouTube Music/subscriptions/subscriptions.csv")
        takeout_history = os.path.join(takeout_base, "Takeout/YouTube and YouTube Music/history/watch-history.html")
        
        if os.path.exists(takeout_csv):
            extractor = ChannelExtractor()
            channels = extractor.extract_channels_from_csv(takeout_csv)
        
        if not os.path.exists(takeout_history):
            can_train = False

    # 2. THE THREE POINT MENU (Action Selection)
    print("\n" + "=" * 58)
    print("Step 2: What would you like to do?")
    print("=" * 58)
    print("1) Full Migration (Subscriptions + Algorithm Training)")
    print("2) Transfer Subscriptions Only")
    print("3) Train Algorithm Only")
    
    action_choice = input("\nSelect action (1-3): ").strip()

    do_subscribe = action_choice in ['1', '2']
    do_train = action_choice in ['1', '3']

    if do_train and not can_train:
        print("\n[!] Error: Algorithm training requires Google Takeout data.")
        print("Falling back to Subscriptions Only.")
        do_train = False
        do_subscribe = True

    # 3. CONFIGURE TASKS
    if do_subscribe:
        if not channels:
            print("No subscriptions found to transfer.")
            do_subscribe = False
        else:
            print("\n" + "=" * 58)
            print("REVIEW: Subscriptions to Transfer")
            print("=" * 58)
            while True:
                display_channels(channels)
                print("-" * 58)
                print("Options: (A)ll, (D)eactivate all, (Index) to toggle, (C)ontinue")
                choice = input("Choice: ").strip().upper()
                if choice == "A": toggle_all_channels(channels, True)
                elif choice == "D": toggle_all_channels(channels, False)
                elif choice == "C": break
                else:
                    try: toggle_channel(channels, int(choice))
                    except: print("Invalid input.")

    if do_train:
        print("\n" + "-" * 58)
        print("CONFIGURE ALGORITHM TRAINING")
        print("-" * 58)
        print("1) Last N videos")
        print("2) Videos since a certain date (e.g., '3 days ago')")
        train_type = input("\nSelect training type (1-2): ").strip()
        
        trainer = HistoryTrainer()
        all_videos = trainer.parse_history(takeout_history) # Already reversed (oldest first)
        
        if train_type == '2':
            days = input("How many days back? (e.g., 7): ").strip()
            days = int(days) if days.isdigit() else 7
            from datetime import datetime, timedelta
            cutoff = datetime.now() - timedelta(days=days)
            
            filtered = []
            for v in all_videos:
                try:
                    # Date format: Apr 10, 2026, 5:45:05 PM CEST
                    # We take the first 3 parts: Apr 10, 2026
                    date_part = " ".join(v['date'].replace(',', '').split()[:3])
                    v_date = datetime.strptime(date_part, "%b %d %Y")
                    if v_date >= cutoff:
                        filtered.append(v)
                except:
                    continue
            history_videos = filtered
            print(f"\nFound {len(history_videos)} videos from the last {days} days.")
            if not history_videos:
                do_train = False
            else:
                confirm = input("Continue? (Y/N): ").strip().upper()
                if confirm != 'Y': do_train = False
        else:
            limit = input("How many recent videos to 'watch'? (Default 100): ").strip()
            limit = int(limit) if limit.isdigit() else 100
            history_videos = all_videos[-limit:] if len(all_videos) > limit else all_videos
            print(f"\nSelected the last {len(history_videos)} videos.")

        if not history_videos:
            print("No history videos found. Skipping training.")
            do_train = False

    if not do_subscribe and not do_train:
        print("\nNo tasks to perform. Exiting.")
        return

    # 4. EXECUTION
    print("\n" + "=" * 58)
    print("FINAL PHASE: Transfer to NEW account")
    print("=" * 58)
    print(f"Tasks to perform:")
    if do_subscribe: print(f"  [+] Transfer {len([c for c in channels if c[2]])} subscriptions")
    if do_train: print(f"  [+] Train algorithm with {len(history_videos)} videos")
    
    print("\nIMPORTANT: You will now login to your NEW account.")
    input("Press Enter when ready...")

    # Shared driver for both tasks
    subscriber = ChannelSubscriber()
    driver = subscriber.get_secure_driver()
    
    try:
        # 1. SHARED LOGIN PHASE
        driver.get("https://www.youtube.com")
        subscriber.driver = driver
        if not subscriber.wait_for_login():
            print("Login failed or cancelled.")
            return

        # 2. PERFORM SUBSCRIPTIONS
        if do_subscribe:
            # We skip the wait_for_login inside subscribe_to_channels since we just did it
            # But subscriber.subscribe_to_channels handles it fine as it checks for existing sessions
            subscriber.subscribe_to_channels(channels)

        # 3. PERFORM TRAINING
        if do_train:
            print("\n" + "-" * 58)
            print("Starting Algorithm Training Phase")
            print("-" * 58)
            trainer = HistoryTrainer(driver=driver)
            trainer.train(history_videos)

    finally:
        print("\nAll tasks completed. Closing browser.")
        driver.quit()

def display_channels(channels):
    if not channels: return
    max_name_length = max(len(channel[0]) for channel in channels)
    for i, (name, url, active) in enumerate(channels, 1):
        status = "Y" if active else "N"
        print(f"{str(i).rjust(3)}. [{status}] {name.ljust(max_name_length)} {url}")

def toggle_channel(channels, index):
    if 1 <= index <= len(channels):
        name, url, active = channels[index - 1]
        channels[index - 1] = (name, url, not active)

def toggle_all_channels(channels, state):
    for i in range(len(channels)):
        channels[i] = (channels[i][0], channels[i][1], state)

if __name__ == "__main__":
    main()
