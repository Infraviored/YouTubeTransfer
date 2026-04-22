# YouTubeTransfer

Effortlessly migrate your YouTube subscriptions when switching to a more affordable Premium account.

## Why Use YouTubeTransfer?

- **Significant Cost Savings**: 
  - German YouTube Premium: €155.88/year (€12.99/month)
  - Turkish YouTube Premium: Approximately €22/year
  - **Annual Savings**: €133.88 (85.9% reduction)

- **Easy Access to Affordable Accounts**: 
  - Purchase fresh Turkish YouTube Premium accounts from platforms like [Kinguin](https://www.kinguin.net/)
  - Note: These are new accounts, requiring an annual switch

- **Preserve Your YouTube Experience**:
  - Automatically transfer all your subscribed channels to the new account
  - Avoid the tedious process of manually resubscribing to potentially hundreds of channels
  - Ensure you don't miss content from your favorite creators after switching accounts

- **Hassle-Free Annual Transition**:
  - Streamline the yearly account switch process
  - Save hours of manual work and potential oversights
  - Maintain your personalized YouTube ecosystem effortlessly

- **Flexible Channel Selection**:
  - Choose which channels to transfer
  - Opportunity to curate your subscriptions during the transfer process

By using YouTubeTransfer, you can take advantage of more affordable YouTube Premium options without sacrificing your carefully curated subscription list. The tool automates an otherwise time-consuming and error-prone process, making the annual account switch a breeze rather than a chore.

## Features

- Fast and efficient subscription transfer
- **Algorithm Training**: Seed your new account's watch history to preserve your personalized recommendations
- Secure operation (doesn't store login information)
- Visual feedback on subscription progress
- Option to choose which channels to transfer

## 💡 Why use Google Takeout? (Highly Recommended)

While this tool can extract your subscriptions directly from the browser, we **strongly recommend** using [Google Takeout](https://takeout.google.com/settings/takeout) for the best experience:

1.  **Cleaner Data**: The `subscriptions.csv` from Takeout is 100% accurate and faster to parse than browser HTML.
2.  **Algorithm Training**: The Takeout archive includes your `watch-history.html`, which is **required** if you want to transfer your video history and "train" your new account's algorithm.
3.  **Reliability**: Browser-based extraction can sometimes fail if YouTube updates its UI. Takeout data is static and reliable.

## Quick Start

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
2. Run the script:
   ```
   python ytt.py
   ```
3. Follow on-screen instructions to transfer your subscriptions.

## Detailed Guide

### Prerequisites

- Python 3.6+
- Chrome browser
- ChromeDriver (matching your Chrome version)

### Installation

#### Linux

1. Install Python and pip:
   ```
   sudo apt-get update && sudo apt-get install python3 python3-pip
   ```
2. Clone the repository:
   ```
   git clone https://github.com/yourusername/YouTubeTransfer.git
   cd YouTubeTransfer
   ```
3. Set up a virtual environment (optional):
   ```
   python3 -m venv venv
   source venv/bin/activate
   ```
4. Install required packages:
   ```
   pip install -r requirements.txt
   ```
5. Install Chrome and ChromeDriver (if not already installed).

#### Windows

1. Install Python from the [official website](https://www.python.org/downloads/).
2. Download and extract the repository.
3. Set up a virtual environment (optional):
   ```
   python -m venv venv
   venv\Scripts\activate
   ```
4. Install required packages:
   ```
   pip install -r requirements.txt
   ```
5. Install Chrome and ChromeDriver (if not already installed).

### Usage

1. Run `python main.py`
2. **Choose Data Source**: Select "Google Takeout" (unzip your archive into `takeout_data/` first) or "Browser Extraction".
3. **Phase 1: Subscriptions**: Review and select channels to transfer.
4. **Phase 2: Algorithm Training** (Takeout only): Choose how many recent videos to "watch" on your new account to seed the recommendation algorithm.
5. **Log in**: Log in to your new YouTube account when prompted.
6. **Wait**: The tool will automatically subscribe to channels and "watch" history videos.

## Troubleshooting

- Ensure ChromeDriver version matches your Chrome browser version.
- Adjust `BUTTON_WAIT_TIME` and `PAGE_LOAD_WAIT_TIME` in `ytt.py` if needed.
- Check `youtube_subscription.log` for detailed error messages.

## Contributing

Contributions are welcome! Please submit a Pull Request.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
