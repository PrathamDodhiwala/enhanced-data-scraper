# enhanced_scraper.py
import streamlit as st
import requests
from bs4 import BeautifulSoup
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="Enhanced Data Scraper", layout="wide")
st.title("📊 Enhanced Real-World Data Scraper")

# Sidebar options
scrape_option = st.sidebar.selectbox(
    "Select Data to Scrape", ["Job Listings", "Product Demand"]
)


def scrape_jobs(pages=2, location_filter=None):
    base_url = "https://remoteok.com/remote-dev-jobs"
    headers = {"User-Agent": "Mozilla/5.0"}
    data = []

    for page in range(1, pages + 1):
        url = f"{base_url}?page={page}"
        response = requests.get(url, headers=headers)
        soup = BeautifulSoup(response.text, "html.parser")
        jobs = soup.find_all("tr", class_="job")

        for job in jobs:
            title = job.find("h2", itemprop="title")
            company = job.find("h3", itemprop="name")
            location = job.find("div", class_="location")
            tags = [tag.get_text() for tag in job.find_all("div", class_="tag")]
            if title and company:
                loc = location.get_text(strip=True) if location else "Remote"
                if location_filter and location_filter.lower() not in loc.lower():
                    continue
                data.append(
                    {
                        "Job Title": title.get_text(strip=True),
                        "Company": company.get_text(strip=True),
                        "Location": loc,
                        "Tags": ", ".join(tags),
                    }
                )
    return pd.DataFrame(data)


def scrape_products(pages=2, price_filter=None):
    base_url = "http://books.toscrape.com/catalogue/page-{}.html"
    data = []

    for page in range(1, pages + 1):
        url = base_url.format(page)
        response = requests.get(url)
        soup = BeautifulSoup(response.text, "html.parser")
        books = soup.find_all("article", class_="product_pod")

        for book in books:
            name = book.h3.a["title"]
            price_text = book.find("p", class_="price_color").get_text()
            price = float(price_text[1:])  # Remove £ symbol
            availability = book.find("p", class_="instock availability").get_text(
                strip=True
            )

            if price_filter and price > price_filter:
                continue

            data.append(
                {"Product Name": name, "Price": price, "Availability": availability}
            )
    return pd.DataFrame(data)


if scrape_option == "Job Listings":
    location_filter = st.sidebar.text_input("Filter by Location (Optional)")
    pages = st.sidebar.slider("Number of pages to scrape", 1, 5, 2)
else:
    price_filter = st.sidebar.number_input(
        "Max Price (Optional)", min_value=0.0, value=0.0
    )
    pages = st.sidebar.slider("Number of pages to scrape", 1, 5, 2)
    price_filter = price_filter if price_filter > 0 else None


if st.button("Scrape Data"):
    with st.spinner("Scraping data..."):
        if scrape_option == "Job Listings":
            df = scrape_jobs(pages=pages, location_filter=location_filter)
        else:
            df = scrape_products(pages=pages, price_filter=price_filter)

    st.success("Scraping Completed!")
    st.dataframe(df)

    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download CSV", data=csv, file_name="scraped_data.csv", mime="text/csv"
    )

    st.subheader("📈 Summary Visualization")
    if scrape_option == "Job Listings":
        print(df.columns)
        tag_counts = df["Tags"].str.split(", ").explode().value_counts()
        st.bar_chart(tag_counts)
    else:
        availability_counts = df["Availability"].value_counts()
        st.bar_chart(availability_counts)
