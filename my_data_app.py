import re
import sqlite3
import numpy as np
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns
from requests import get
from bs4 import BeautifulSoup as bs


# ------------------------------------------------------------------
# DESIGN : page settings and AIMS Senegal colors
# ------------------------------------------------------------------
AIMS_RED = '#8A1E04'
AIMS_DARK = '#231F20'

st.set_page_config(page_title='AIMS Cars Data App', page_icon=':material/directions_car:', layout='wide')

# style of the buttons and of the title (same idea as in DC 8, with the AIMS colors)
st.markdown(f'''<style>
.stButton>button, .stDownloadButton>button, .stLinkButton>a {{
    font-size: 14px;
    height: 3em;
    width: 100%;
    border-radius: 8px;
}}
.stButton>button, .stDownloadButton>button {{
    background-color: {AIMS_RED};
    color: white;
    border: none;
}}
.stButton>button:hover, .stDownloadButton>button:hover {{
    background-color: {AIMS_DARK};
    color: white;
}}
h1, h2, h3 {{ color: {AIMS_RED}; }}
</style>''', unsafe_allow_html=True)


# icons from Iconify (Material Symbols set, in the AIMS red)
def icon(name, size=32):
    return f'<img src="https://api.iconify.design/material-symbols/{name}.svg?color=%238a1e04" width="{size}" style="vertical-align: middle;">'


def header(name, text):
    st.markdown(f'<h2>{icon(name)} {text}</h2>', unsafe_allow_html=True)


# ------------------------------------------------------------------
# COURSE : scraping functions with BeautifulSoup (DC 3 / DC 4)
# ------------------------------------------------------------------
def scrape_dakar_auto(start_page, end_page):
    df = pd.DataFrame()
    for index_page in range(start_page, end_page + 1):
        url = f'https://dakar-auto.com/senegal/voitures-4?&page={index_page}'
        # get the html code of the page
        content_page = get(url)
        # store the html code in a beautifulsoup object
        soup_content = bs(content_page.content, 'html.parser')
        # get the containers
        containers = soup_content.find_all('div', 'listings-cards__list-item mb-md-3 mb-3')
        data = []
        for container in containers:
            try:
                # brand, model, year
                title = container.find('h2', 'listing-card__header__title mb-md-2 mb-0').text.split()
                brand = title[0]
                model = " ".join(title[1:-1])
                year = title[-1]
                # condition and category
                condition = container.find('small', 'badge').text.strip()
                category = container.find('h4', 'listing-card__header__category').text.replace(condition, '').strip()
                # price
                price = re.sub(r"\D", "", container.find('h3', 'listing-card__header__price font-weight-bold text-uppercase mb-0').text)
                # attributes : Ref. / mileage / transmission / fuel
                attributes = [attribute.text.strip() for attribute in container.find_all('li', 'listing-card__attribute list-inline-item')]
                fuel = attributes[-1]
                transmission = attributes[-2]
                if len(attributes) == 4:
                    mileage = re.sub(r"\D", "", attributes[1])
                else:
                    mileage = np.nan
                # owner
                owner = container.find('p', 'time-author').text.replace('Par ', '').strip()
                # image url
                img_link = 'https://dakar-auto.com' + container.find('img', 'img-fluid')['src']
                dic = {'brand': brand, 'model': model, 'year': year, 'condition': condition,
                       'price': price, 'mileage': mileage, 'transmission': transmission,
                       'fuel': fuel, 'owner': owner, 'img_link': img_link, 'category': category}
                data.append(dic)
            except:
                pass
        DF = pd.DataFrame(data)
        df = pd.concat([df, DF], axis=0).reset_index(drop=True)
    return df


def scrape_gaaraas(start_page, end_page):
    df = pd.DataFrame()
    for index_page in range(start_page, end_page + 1):
        url = f'https://www.gaaraas.com/fr/users/dakar-auto?page={index_page}'
        content_page = get(url)
        soup_content = bs(content_page.content, 'html.parser')
        containers = soup_content.find_all('a', 'common-ad-card')
        data = []
        for container in containers:
            try:
                # year, brand, model
                title = container.find('h4').text.split()
                year = title[0]
                brand = title[1]
                model = " ".join(title[2:])
                # price (some ads have no price)
                try:
                    price = re.sub(r"\D", "", container.find('span', 'price').text)
                except:
                    price = np.nan
                # mileage (some ads have no mileage)
                try:
                    mileage = re.sub(r"\D", "", container.find('div', 'ad-vehicle-mileage').find('div', 'value').text)
                except:
                    mileage = np.nan
                # gearbox type
                gearbox = container.find('div', 'transmission').text.strip()
                # region of sale
                region = container.find('div', 'location').text.strip()
                dic = {'brand': brand, 'model': model, 'year': year, 'price': price,
                       'mileage': mileage, 'gearbox': gearbox, 'region': region}
                data.append(dic)
            except:
                pass
        DF = pd.DataFrame(data)
        df = pd.concat([df, DF], axis=0).reset_index(drop=True)
    return df


# COURSE : display the data (DC 8) + DESIGN : pagination + download button
def load_(dataframe, title):
    st.subheader('Display data dimension')
    st.write('Data dimension: ' + str(dataframe.shape[0]) + ' rows and ' + str(dataframe.shape[1]) + ' columns.')
    # pagination : show the table page by page
    col1, col2 = st.columns([1, 5])
    rows = col1.selectbox('Rows per page', [10, 25, 50, 100], key=title + '_rows')
    nb_pages = max(1, int(np.ceil(dataframe.shape[0] / rows)))
    # current page, kept in memory (the key changes with the rows per page, so the page goes back to 1)
    key = title + '_page_' + str(rows)
    if key not in st.session_state:
        st.session_state[key] = 1
    page = min(st.session_state[key], nb_pages)
    st.dataframe(dataframe.iloc[(page - 1) * rows: page * rows])

    # arrows under the table to go to the previous / next page
    def previous_page():
        st.session_state[key] = page - 1

    def next_page():
        st.session_state[key] = page + 1

    # everything together at the bottom right : [<-] Page x of n [->]
    space, col1, col2, col3 = st.columns([10, 1, 2, 1], vertical_alignment='center')
    col1.button(':material/arrow_back:', key=title + '_previous', on_click=previous_page, disabled=(page == 1))
    col2.markdown("<p style='text-align: center; margin: 0;'>Page " + str(page) + ' of ' + str(nb_pages) + '</p>', unsafe_allow_html=True)
    col3.button(':material/arrow_forward:', key=title + '_next', on_click=next_page, disabled=(page == nb_pages))
    st.download_button('Download data as CSV', dataframe.to_csv(index=False), file_name=title + '.csv', mime='text/csv')


# ------------------------------------------------------------------
# DESIGN : sidebar (logo + menu)
# ------------------------------------------------------------------
st.sidebar.image('assets/aims_senegal_logo.png')
st.sidebar.markdown('### Menu')
Choices = st.sidebar.radio('What do you want to do?',
                           [':material/travel_explore: Scrape data',
                            ':material/download: Download raw data',
                            ':material/monitoring: Dashboard',
                            ':material/rate_review: Evaluate the app'])
st.sidebar.markdown('---')
st.sidebar.markdown('**Data sources**  \n[Dakar-Auto](https://dakar-auto.com/senegal/voitures-4)  \n[Gaaraas](https://www.gaaraas.com/fr/users/dakar-auto)')

# title
st.markdown(f'<h1>{icon("directions-car", 48)} Cars Data App</h1>', unsafe_allow_html=True)
st.markdown('Scrape, download and explore cars for sale in Senegal (**Dakar-Auto** and **Gaaraas**).')


# ------------------------------------------------------------------
# 1. Scrape data (BeautifulSoup) and store it in the database
# ------------------------------------------------------------------
if Choices == ':material/travel_explore: Scrape data':
    header('travel-explore', 'Scrape data using BeautifulSoup')
    source = st.radio('Choose the website', ['Dakar-Auto', 'Gaaraas'], horizontal=True)
    # last page of each website
    if source == 'Dakar-Auto':
        last_page = 2780
    else:
        last_page = 13
        st.caption('Gaaraas has ads only on pages 1 to 13.')
    # choose the first and the last page to scrape (move the two points)
    start_page, end_page = st.slider('Pages to scrape (from - to)', 1, last_page, (1, 1), key=source + '_pages')
    st.write('You will scrape **' + str(end_page - start_page + 1) + ' page(s)**: from page ' + str(start_page) + ' to page ' + str(end_page) + '.')
    if end_page - start_page + 1 > 100:
        st.warning('Many pages: this can take a long time (about 1 second per page).')

    if st.button('Start scraping'):
        with st.spinner('Scraping in progress, please wait...'):
            if source == 'Dakar-Auto':
                df = scrape_dakar_auto(start_page, end_page)
                table = 'app_dakar_auto'
            else:
                df = scrape_gaaraas(start_page, end_page)
                table = 'app_gaaraas'
            # store the scraped data in the database (DC 5)
            conn = sqlite3.connect('data/cars.db')
            df.to_sql(table, conn, index=False, if_exists='append')
            conn.close()
        # keep the scraped data in memory, so the table stays when we change the page
        st.session_state['scraped'] = (df, table)

    if 'scraped' in st.session_state:
        df, table = st.session_state['scraped']
        st.success(str(df.shape[0]) + ' cars scraped and saved in the database.')
        load_(df, table)


# ------------------------------------------------------------------
# 2. Download the raw data (Web Scraper)
# ------------------------------------------------------------------
elif Choices == ':material/download: Download raw data':
    header('download', 'Raw data scraped with Web Scraper (not cleaned)')
    tab1, tab2 = st.tabs(['Dakar-Auto', 'Gaaraas'])
    with tab1:
        load_(pd.read_csv('data/dakar_auto_webscraper_raw.csv'), 'dakar_auto_webscraper_raw')
    with tab2:
        load_(pd.read_csv('data/gaaraas_webscraper_raw.csv'), 'gaaraas_webscraper_raw')


# ------------------------------------------------------------------
# 3. Dashboard of the cleaned data (Selenium) from the SQL database
# ------------------------------------------------------------------
elif Choices == ':material/monitoring: Dashboard':
    header('monitoring', 'Dashboard of the cleaned data (Selenium)')
    conn = sqlite3.connect('data/cars.db')
    df1 = pd.read_sql_query('''SELECT * FROM dakar_auto''', conn)
    df2 = pd.read_sql_query('''SELECT * FROM gaaraas''', conn)
    conn.close()

    tab1, tab2 = st.tabs(['Dakar-Auto', 'Gaaraas'])
    for tab, df, hue in [(tab1, df1, 'condition'), (tab2, df2, 'gearbox')]:
        with tab:
            # key figures
            col1, col2, col3 = st.columns(3)
            col1.metric('Number of cars', df.shape[0])
            col2.metric('Median price (FCFA)', f"{int(df['price'].median()):,}".replace(',', ' '))
            col3.metric('Median mileage (km)', f"{int(df['mileage'].median()):,}".replace(',', ' '))

            col4, col5 = st.columns(2)
            with col4:
                # five most sold brands
                plot1 = plt.figure(figsize=(8, 5))
                sns.barplot(x=df['brand'].value_counts()[:5].index, y=df['brand'].value_counts()[:5].values, color=AIMS_RED)
                plt.title('Five most sold car brands')
                plt.xlabel('brand')
                plt.ylabel('number of cars')
                st.pyplot(plot1)
            with col5:
                # mean price per year
                mean_price = df.groupby(['year', hue])['price'].mean().reset_index()
                plot2 = plt.figure(figsize=(8, 5))
                sns.lineplot(data=mean_price, x='year', y='price', hue=hue, palette=[AIMS_RED, AIMS_DARK])
                plt.title('Mean price according to the year and the ' + hue)
                st.pyplot(plot2)


# ------------------------------------------------------------------
# 4. Evaluation forms
# ------------------------------------------------------------------
elif Choices == ':material/rate_review: Evaluate the app':
    header('rate-review', 'Give your feedback')
    st.write('Thank you for using the app! Please choose one of the two forms.')
    col1, col2 = st.columns(2)
    with col1:
        st.subheader('Kobo')
        st.link_button('Open the Kobo form', 'https://ee.kobotoolbox.org/x/4bIJ6alU')
    with col2:
        st.subheader('Google Forms')
        st.link_button('Open the Google form', 'https://docs.google.com/forms/d/e/1FAIpQLSetcPhyeemWIDR1U0mCGPmhjvUmyZAuWkHteMZKY_az5cBYNg/viewform')
