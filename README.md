# Final Exam Project of Data Collection (AIMS Senegal 2026-2027)

Web scraping, data cleaning and deployment of a Streamlit application on two websites of cars for sale in Senegal:
- **Dakar-Auto**: https://dakar-auto.com/senegal/voitures-4 (pages 1 to 2780)
- **Gaaraas**: https://www.gaaraas.com/fr/users/dakar-auto (pages 1 to 100; in reality, only pages 1 to 13 contain ads)

## Screenshots of the app

**Scrape data** (BeautifulSoup, choose the website and the first and last page)

![Scrape data](assets/screenshots/scrape_data.png)

**Download raw data** (Web Scraper, with pagination)

![Download raw data](assets/screenshots/download_raw_data.png)

**Dashboard** (cleaned data from Selenium, read from the SQLite database)

![Dashboard](assets/screenshots/dashboard.png)

## Content

| Folder / file | Task |
|---|---|
| `notebooks/` | 3.1 Scraping and cleaning with Selenium only |
| `data/*_webscraper_raw.csv` | 3.2 Raw scraping (not cleaned) with the Web Scraper Chrome extension |
| `my_data_app.py` | 3.3 Streamlit application: scraping with BeautifulSoup, download of the raw data, dashboard, evaluation forms |
| `data/cars.db` | 3.4 SQLite database: tables `dakar_auto` and `gaaraas` (cleaned data from Selenium), `app_dakar_auto` and `app_gaaraas` (created automatically by the app when a user scrapes data) |

## Links
- Streamlit app: *(to add)*
- 3.5 Kobo evaluation form: https://ee.kobotoolbox.org/x/4bIJ6alU
- 3.5 Google evaluation form: https://docs.google.com/forms/d/e/1FAIpQLSetcPhyeemWIDR1U0mCGPmhjvUmyZAuWkHteMZKY_az5cBYNg/viewform

## Run the app locally
```
pip install -r requirements.txt
streamlit run my_data_app.py
```
