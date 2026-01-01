from bs4 import BeautifulSoup
import requests
from dotenv import load_dotenv
import os
from typing import Dict
import random as rd
import time

load_dotenv()
url = os.getenv("WIKIPEDIA_URL", "https://en.wikipedia.org/wiki/Category:Beaches_of_New_South_Wales")
email = os.getenv("EMAIL")

print(f"Using URL: {url}")
print(f"Using Email: {email}")

def get_wikipedia_page(url: str, email: str) -> BeautifulSoup:
    """
    Fetches a Wikipedia page and returns a parsed BeautifulSoup object.

    Args:
        url (str): Full URL of the Wikipedia page to fetch.
        email (str): Contact email used in the User-Agent header
                     (required by Wikimedia scraping policy).

    Returns:
        BeautifulSoup: Parsed HTML of the requested Wikipedia page.

    Raises:
        requests.HTTPError: If the request fails or returns a non-200 status.
        requests.RequestException: For network-related errors.
    """
    headers = {
        "User-Agent": f"MyScraper/1.0 (contact: {email})"
    }

    response = requests.get(url, headers=headers, timeout=15)
    response.raise_for_status()

    return BeautifulSoup(response.text, "html.parser")

soup = get_wikipedia_page(url, email)


def get_beach_urls(soup: BeautifulSoup) -> Dict[str, str]:
    """
    Extracts beach names and their Wikipedia URLs from a category page.

    Args:
        soup (BeautifulSoup): Parsed Wikipedia category page HTML.

    Returns:
        Dict[str, str]: Mapping of beach name → full Wikipedia URL.
    """
    my_dict = {}
    for s in soup.select("div.mw-category a[href^='/wiki/']")[1:]:
        beach = s.get_text(strip=True)
        url = f"https://en.wikipedia.org/{s['href']}"
        my_dict[beach]= url
    return my_dict

beaches = get_beach_urls(soup)

def batch_beach_coordinates(beaches: Dict[str, str], email: str, waiting_time: float=1) -> Dict[str, Dict[str, str]]:
    """
    Fetches coordinates for multiple beaches from their Wikipedia pages.

    Args:
        beaches (Dict[str, str]): Mapping of beach name → Wikipedia URL.
        email (str): Contact email used in the User-Agent header.

    Returns:
        Dict[str, Dict[str, str]]: Mapping of beach name → {'long': longitude, 'lat': latitude}.
    """
    results = {}
    for beach_name, beach_url in beaches.items():
        beach_soup = get_wikipedia_page(beach_url, email)
        coord = beach_soup.find("span", class_="geo-dec")
        if coord:
            long, lat = coord.get_text(strip=True).split(" ")
            results[beach_name] = {'long': long, 'lat': lat}
        else:
            results[beach_name] = {'long': None, 'lat': None}
        sleep_time = rd.uniform(0, waiting_time)
        time.sleep(sleep_time)
        print(f"Processed {beach_name} with coordinates {long}, {lat}, sleeping for {sleep_time:.2f} seconds.")
    return results

beach_coordinates = batch_beach_coordinates(beaches, email, waiting_time=2)

valid_beaches = {k: v for k, v in beach_coordinates.items() if v['long'] is not None and v['lat'] is not None}
print(f"Valid beaches with coordinates: {len(valid_beaches)}")

csv_filename = "batch_coordinates.csv"

with open(csv_filename, "w") as f:
    f.write("Beach,URL,Longitude,Latitude\n")
    for beach_name, coords in valid_beaches.items():
        f.write(f"{beach_name},{beaches[beach_name]},{coords['long']},{coords['lat']}\n")

print(f"Saved beach coordinates to {csv_filename}")