import requests
from twilio.rest import Client
import smtplib

STOCK_NAME = "TSLA"
COMPANY_NAME = "Tesla Inc"

STOCK_ENDPOINT = "https://www.alphavantage.co/query"
NEWS_ENDPOINT = "https://newsapi.org/v2/everything"

# ------------------ STOCK API ------------------ #
stock_params = {
    "apikey": "M2DQZJQX4NYKPXSD",   # Replace with your own API key
    "function": "TIME_SERIES_INTRADAY",
    "symbol": STOCK_NAME,
    "interval": "60min",
}

stock_response = requests.get(STOCK_ENDPOINT, params=stock_params)
stock_data = stock_response.json()["Time Series (60min)"]

yesterday_close = float(stock_data["2025-08-22 19:00:00"]["4. close"])
day_before_close = float(stock_data["2025-08-21 18:00:00"]["4. close"])

difference = yesterday_close - day_before_close
percent_diff = (difference / day_before_close) * 100

up_down = "🔺" if difference > 0 else "🔻"
print(f"Change detected: {up_down}{round(percent_diff, 2)}%")

# ------------------ NEWS API ------------------ #
if abs(percent_diff) > 2:  # Alert only if >2% change
    news_params = {
        "apiKey": "YOUR_NEWS_API_KEY",
        "qInTitle": COMPANY_NAME,
    }

    news_response = requests.get(NEWS_ENDPOINT, params=news_params)
    news_data = news_response.json()["articles"][:3]

    formatted_articles = [
        f"{STOCK_NAME}: {up_down}{round(percent_diff, 2)}%\n"
        f"Headline: {article['title']}\n"
        f"Brief: {article['description']}"
        for article in news_data
    ]

    # ------------------ SEND ALERT ------------------ #

    # Option 1: Twilio SMS
    # account_sid = "YOUR_TWILIO_SID"
    # auth_token = "YOUR_TWILIO_AUTH_TOKEN"
    # client = Client(account_sid, auth_token)
    # for article in formatted_articles:
    #     message = client.messages.create(
    #         body=article,
    #         from_="+1234567890",  # Your Twilio number
    #         to="+91XXXXXXXXXX",   # Your phone number
    #     )
    #     print(message.sid)

    # Option 2: Email (Gmail SMTP)
    my_email = "yonohacks18.com"
    password = "your_app_password"

    with smtplib.SMTP("smtp.gmail.com", 587) as connection:
        connection.starttls()
        connection.login(my_email, password)
        for article in formatted_articles:
            connection.sendmail(
                from_addr=my_email,
                to_addrs="receiver@gmail.com",
                msg=f"Subject:Stock Alert {STOCK_NAME}\n\n{article}".encode("utf-8")
            )