from typing import Union
import uvicorn as uv
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi import FastAPI, Request
from pydantic import BaseModel
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright


class Item(BaseModel):
    name: str
    price: float
    is_offer: Union[bool, None] = None


templates = Jinja2Templates(directory="templates")

app = FastAPI()


@app.get("/")
def read_root():
    return templates.TemplateResponse('home.html')

def scrape_isee_hair():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto("https://www.iseehair.com/isee-highlight-brown-kinky-curly-half-wig-drawstring-flip-over-wig.html")
        page_content = page.content()

        soup = BeautifulSoup(page_content, "html.parser")

        product_name = soup.title.string
        image_url = page.query_selector_all("img.bigimg") #collects all img with this class
        page.wait_for_selector("img.bigimg") #waits for content to load fully
        image = None
        for i, img in enumerate(image_url): #loops through index need and images with bigimg
            if i == 12: #checks if it's found the image i want
                image = img.get_attribute('src') #gets index 12 src and assigns to image var
                break
        link = page.url
        email = soup.find('a', text="Kate@iseehair.com")['href']

        browser.close()


        return {
            'product_name': product_name,
            'image': image,
            'link': link,
            'email': email
        }



def get_ashine():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto('https://ashinehair.com/collections/human-hair-bundles/products/ashine-burmese-curly-virgin-human-hair-bundles-curly-hair-extension-12a?variant=47274387046632')
        page_content = page.content()

        soup = BeautifulSoup(page_content, 'html.parser')

        product_name = soup.find('h1', class_='h2 product-single__title').get_text(strip=True)
        image_url = page.query_selector_all("img.photoswipe__image.image-element")  # collects all img with this class
        page.wait_for_selector("img.photoswipe__image.image-element")  # waits for content to load fully
        image = None
        for i, img in enumerate(image_url):  # loops through index need and images with class
            if i == 7:  # checks if it's found the image i want
                image = img.get_attribute('src')  # gets index 8 src and assigns to image var
                break
        link = page.url
        email_tag = page.query_selector('a.mobile-nav__link.mobile-nav__link--top-level >> text=CONTACT US')
        email = None
        if email_tag:
            target_url = email_tag.get_attribute('href')
            if target_url:
                email = f'https://ashinehair.com{target_url}'
                print(email)

        browser.close()

        return {
            'product_name': product_name,
            'image': image,
            'link': link,
            'email': email
        }


def get_vshow():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto('https://vshowhair.com/products/kinky-straight-half-wigs-250227')
        page_content = page.content()
        soup = BeautifulSoup(page_content, 'html.parser')

        product_name = soup.find("title").text
        link = page.url
        # image_url = page.query_selector_all("img.product-featured-image-36324056498395t")  # collects all img with this class
        # page.wait_for_selector("img.product-featured-image-36324056498395t")  # waits for content to load fully
        # image = None
        # for i, img in enumerate(image_url):  # loops through index need and images with class
        #     if i == 3:  # checks if it's found the image i want
        #         image = img.get_attribute('src')  # gets index 8 src and assigns to image var
        #         break



        browser.close()

        return {
            'product_name': product_name,
            # 'image': image,
            'link': link
            # 'email': email
            }


@app.get("/wigs", response_class=HTMLResponse)
def get_all_wigs(request: Request):
    wigs_data = [scrape_isee_hair(),
                 get_ashine(),
                 get_vshow()]

    return templates.TemplateResponse('wigs.html', {
        "request": request,
        "wigs": wigs_data
    })


#
# @app.get("/items/{item_id}")
# def read_item(item_id: int, q: Union[str, None] = None):
#     p = products.get(item_id)
#     if p is None:
#         return {'error': 'not found', 'item_id': item_id}
#     return {f'you searched for item': item_id,
#             'result': p}



# @app.get("/items/{item_id}")
# def update_item(item_id: int):
#     products = {
#         1: Item(name='half wig', price=20.00, is_offer=True),
#         2: Item(name='hd lace', price=30.00),
#         3: Item(name='headband wig', price=50.000)
#     }
#     return "hi"



if __name__ == "__main__":
    uv.run(app, host="0.0.0.0", port=8000)