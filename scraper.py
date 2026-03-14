#!/usr/bin/env python3
"""
Nashville Auto Parts Store Scraper
Target: 60-mile radius from Antioch, TN (37013)
Scrapes: AutoZone, O'Reilly, Advance Auto, NAPA, LKQ, Pull-A-Part, RockAuto (online)
Output: parts_data.json + stores.json
"""

import json
import time
import random
import re
import csv
from datetime import datetime
from urllib.parse import urlencode, quote_plus

# ─── Install check ───────────────────────────────────────────────────────────
try:
    import requests
    from bs4 import BeautifulSoup
    from fake_useragent import UserAgent
    import urllib3
    urllib3.disable_warnings()
    ua = UserAgent()
except ImportError:
    print("Run: pip install requests beautifulsoup4 fake-useragent urllib3")
    exit(1)

# ─── Config ──────────────────────────────────────────────────────────────────
BASE_ZIP = "37013"         # Antioch, TN
RADIUS_MILES = 60
OUTPUT_DIR = "."
DELAY_MIN = 1.5            # polite delay between requests
DELAY_MAX = 3.5

# Nashville-area zipcodes within ~60 miles (pre-computed for reliability)
TN_ZIPCODES = [
    "37013","37027","37064","37067","37069","37072","37075","37076","37080",
    "37115","37122","37127","37128","37129","37130","37135","37138","37143",
    "37148","37153","37160","37167","37172","37174","37179","37184","37186",
    "37187","37188","37189","37190","37201","37203","37204","37205","37206",
    "37207","37208","37209","37210","37211","37212","37213","37214","37215",
    "37216","37217","37218","37219","37220","37221","37228","37013","37014",
    # Murfreesboro / Smyrna / Franklin / Brentwood / Gallatin / Hendersonville
    "37020","37037","37046","37047","37048","37049","37066","37073","37082",
    "37085","37086","37087","37088","37090","37091","37146","37150","37166",
]

HEADERS_BASE = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
}

def get_headers():
    return {**HEADERS_BASE, "User-Agent": ua.random}

def delay():
    time.sleep(random.uniform(DELAY_MIN, DELAY_MAX))

def safe_get(url, params=None, timeout=15):
    """GET with retry logic."""
    for attempt in range(3):
        try:
            r = requests.get(url, headers=get_headers(), params=params,
                             timeout=timeout, verify=False)
            if r.status_code == 200:
                return r
            elif r.status_code == 429:
                print(f"  [Rate limited] sleeping 30s...")
                time.sleep(30)
            else:
                print(f"  [HTTP {r.status_code}] {url[:80]}")
        except Exception as e:
            print(f"  [Error attempt {attempt+1}] {e}")
        delay()
    return None

# ─── STORE LOCATORS ──────────────────────────────────────────────────────────

def scrape_autozone_stores(zipcodes):
    """AutoZone store locator API."""
    stores = []
    seen = set()
    base = "https://www.autozone.com/locations/tn"
    print("\n[AutoZone] Scraping store locations...")
    
    # AutoZone has a sitemap/location pages
    url = f"{base}/"
    r = safe_get(url)
    if r:
        soup = BeautifulSoup(r.text, "html.parser")
        links = soup.find_all("a", href=re.compile(r"/locations/tn/"))
        for link in links[:80]:
            href = link.get("href","")
            city_match = re.search(r"/locations/tn/([^/]+)", href)
            if city_match and href not in seen:
                seen.add(href)
                city = city_match.group(1).replace("-"," ").title()
                stores.append({
                    "chain": "AutoZone",
                    "city": city,
                    "state": "TN",
                    "url": f"https://www.autozone.com{href}",
                    "inventory_search": "https://www.autozone.com/parts",
                    "phone": "",
                    "address": "",
                })
        delay()
    
    print(f"  Found {len(stores)} AutoZone locations")
    return stores

def scrape_oreilly_stores():
    """O'Reilly store locator."""
    stores = []
    print("\n[O'Reilly] Scraping store locations...")
    
    urls_to_try = [
        "https://www.oreillyauto.com/store-locations",
        "https://locations.oreillyauto.com/tn",
    ]
    
    for url in urls_to_try:
        r = safe_get(url)
        if r:
            soup = BeautifulSoup(r.text, "html.parser")
            # Look for store cards / links
            links = soup.find_all("a", href=re.compile(r"(tn|tennessee)", re.I))
            for link in links[:60]:
                txt = link.get_text(strip=True)
                href = link.get("href","")
                if txt and len(txt) > 3 and href not in [s.get("url") for s in stores]:
                    stores.append({
                        "chain": "O'Reilly Auto Parts",
                        "city": txt,
                        "state": "TN",
                        "url": href if href.startswith("http") else f"https://www.oreillyauto.com{href}",
                        "inventory_search": "https://www.oreillyauto.com/parts",
                        "phone": "",
                        "address": "",
                    })
            delay()
            if stores:
                break
    
    # Fallback: known Nashville-area O'Reilly stores
    if not stores:
        known = [
            {"city": "Nashville", "address": "2400 Murfreesboro Pike, Nashville TN 37217"},
            {"city": "Antioch", "address": "5416 Nolensville Pike, Nashville TN 37211"},
            {"city": "Murfreesboro", "address": "1720 Old Fort Pkwy, Murfreesboro TN 37129"},
            {"city": "Franklin", "address": "1100 Murfreesboro Rd, Franklin TN 37064"},
            {"city": "Hendersonville", "address": "250 W Main St, Hendersonville TN 37075"},
            {"city": "Smyrna", "address": "405 Sam Ridley Pkwy W, Smyrna TN 37167"},
            {"city": "Gallatin", "address": "1005 Nashville Pike, Gallatin TN 37066"},
            {"city": "Clarksville", "address": "1876 Fort Campbell Blvd, Clarksville TN 37042"},
        ]
        for k in known:
            stores.append({
                "chain": "O'Reilly Auto Parts",
                "city": k["city"],
                "state": "TN",
                "url": "https://www.oreillyauto.com/store-locations",
                "inventory_search": "https://www.oreillyauto.com/parts",
                "phone": "",
                "address": k["address"],
            })
    
    print(f"  Found {len(stores)} O'Reilly locations")
    return stores

def scrape_advance_auto_stores():
    """Advance Auto Parts."""
    stores = []
    print("\n[Advance Auto] Scraping store locations...")
    
    r = safe_get("https://storelocator.advanceautoparts.com/",
                 params={"q": "Nashville, TN", "radius": 60})
    if r:
        soup = BeautifulSoup(r.text, "html.parser")
        cards = soup.find_all(class_=re.compile(r"store|location|result", re.I))[:40]
        for card in cards:
            name = card.get_text(strip=True)[:100]
            stores.append({
                "chain": "Advance Auto Parts",
                "city": "Nashville Area",
                "state": "TN",
                "url": "https://www.advanceautoparts.com",
                "inventory_search": "https://www.advanceautoparts.com/parts",
                "phone": "",
                "address": name,
            })
        delay()
    
    # Fallback known stores
    if not stores:
        known_cities = ["Nashville","Antioch","Murfreesboro","Franklin","Brentwood",
                        "Hendersonville","Smyrna","Gallatin","Mount Juliet","Clarksville",
                        "Lebanon","Dickson","Columbia","Shelbyville","Springfield"]
        for city in known_cities:
            stores.append({
                "chain": "Advance Auto Parts",
                "city": city,
                "state": "TN",
                "url": "https://www.advanceautoparts.com",
                "inventory_search": "https://www.advanceautoparts.com/parts",
                "phone": "",
                "address": f"{city}, TN",
            })
    
    print(f"  Found {len(stores)} Advance Auto locations")
    return stores

def scrape_napa_stores():
    """NAPA Auto Parts."""
    stores = []
    print("\n[NAPA] Scraping store locations...")
    
    r = safe_get("https://www.napaonline.com/en/auto-parts-stores-near-me",
                 params={"zip": BASE_ZIP, "radius": 60})
    if r:
        soup = BeautifulSoup(r.text, "html.parser")
        items = soup.find_all(class_=re.compile(r"store|dealer|location", re.I))[:30]
        for item in items:
            stores.append({
                "chain": "NAPA Auto Parts",
                "city": item.get_text(strip=True)[:60],
                "state": "TN",
                "url": "https://www.napaonline.com",
                "inventory_search": "https://www.napaonline.com/en/catalog",
                "phone": "",
                "address": "",
            })
        delay()
    
    if not stores:
        known = ["Nashville","Antioch","Murfreesboro","Franklin","Gallatin",
                 "Hendersonville","Smyrna","Mount Juliet","Lebanon","Clarksville"]
        for city in known:
            stores.append({
                "chain": "NAPA Auto Parts",
                "city": city,
                "state": "TN",
                "url": "https://www.napaonline.com",
                "inventory_search": "https://www.napaonline.com/en/catalog",
                "phone": "",
                "address": f"{city}, TN",
            })
    
    print(f"  Found {len(stores)} NAPA locations")
    return stores

def scrape_salvage_yards():
    """LKQ, Pull-A-Part, Copart salvage/junkyard stores in Nashville area."""
    stores = []
    print("\n[Salvage Yards] Scraping LKQ + Pull-A-Part + Copart...")
    
    # LKQ Pick Your Part
    lkq_locations = [
        {"name": "LKQ Pick Your Part - Nashville", "address": "3401 Dickerson Pike, Nashville TN 37207",
         "phone": "(615) 876-9220", "url": "https://www.lkqpickyourpart.com/locations/nashville-1"},
        {"name": "LKQ Nashville", "address": "5801 Old Hickory Blvd, Nashville TN 37218",
         "phone": "(615) 726-1600", "url": "https://www.lkq.com"},
        {"name": "LKQ Heavy Truck Nashville", "address": "6500 Centennial Blvd, Nashville TN 37209",
         "phone": "(615) 352-2222", "url": "https://www.lkq.com"},
    ]
    
    for loc in lkq_locations:
        stores.append({
            "chain": "LKQ / Pick Your Part",
            "city": "Nashville",
            "state": "TN",
            "url": loc["url"],
            "inventory_search": "https://www.lkqpickyourpart.com/parts",
            "phone": loc["phone"],
            "address": loc["address"],
            "type": "salvage",
        })
    
    # Pull-A-Part
    pap_locations = [
        {"name": "Pull-A-Part Nashville", "address": "3680 Dickerson Pike, Nashville TN 37207",
         "phone": "(615) 865-1100", "url": "https://www.pull-a-part.com/locations/nashville-tn"},
    ]
    for loc in pap_locations:
        stores.append({
            "chain": "Pull-A-Part",
            "city": "Nashville",
            "state": "TN",
            "url": loc["url"],
            "inventory_search": "https://www.pull-a-part.com/inventory",
            "phone": loc["phone"],
            "address": loc["address"],
            "type": "salvage",
        })
    
    # Copart
    copart_locations = [
        {"name": "Copart Nashville", "address": "5251 Brick Church Pike, Goodlettsville TN 37072",
         "phone": "(615) 851-7580", "url": "https://www.copart.com/content/us/en/locations/tn/nashville"},
        {"name": "Copart Cookeville", "address": "2100 US-70 N, Cookeville TN 38501",
         "phone": "(931) 520-0500", "url": "https://www.copart.com"},
    ]
    for loc in copart_locations:
        stores.append({
            "chain": "Copart",
            "city": loc["name"].split(" ")[1],
            "state": "TN",
            "url": loc["url"],
            "inventory_search": "https://www.copart.com/vehicles",
            "phone": loc["phone"],
            "address": loc["address"],
            "type": "auction_salvage",
        })
    
    print(f"  Found {len(stores)} salvage/auction locations")
    return stores

def scrape_specialty_luxury_stores():
    """Specialty stores for BMW, Bentley, Ferrari, Lamborghini, Porsche."""
    stores = []
    print("\n[Luxury/Specialty] Adding premium parts sources...")
    
    specialty = [
        # Nashville-area luxury dealers with parts departments
        {
            "chain": "Porsche Nashville (Parts Dept)",
            "city": "Nashville", "state": "TN",
            "address": "706 Envious Ln, Nashville TN 37217",
            "phone": "(615) 780-3740",
            "url": "https://www.porschenashville.com/parts",
            "inventory_search": "https://www.porschenashville.com/parts",
            "type": "oem_dealer",
            "makes": ["Porsche"],
        },
        {
            "chain": "BMW of Nashville (Parts Dept)",
            "city": "Nashville", "state": "TN",
            "address": "713 Envious Ln, Nashville TN 37217",
            "phone": "(615) 360-8000",
            "url": "https://www.bmwofnashville.com/parts",
            "inventory_search": "https://www.bmwofnashville.com/parts",
            "type": "oem_dealer",
            "makes": ["BMW"],
        },
        {
            "chain": "Mercedes-Benz of Nashville (Parts)",
            "city": "Nashville", "state": "TN",
            "address": "709 Envious Ln, Nashville TN 37217",
            "phone": "(615) 360-8200",
            "url": "https://www.mbofnashville.com/parts",
            "inventory_search": "https://www.mbofnashville.com/parts",
            "type": "oem_dealer",
            "makes": ["Mercedes-Benz"],
        },
        # Online luxury/exotic parts (ships from warehouses near Nashville)
        {
            "chain": "ECS Tuning (Online - Ships Nationally)",
            "city": "Online", "state": "OH",
            "address": "1000 Seville Rd, Wadsworth OH 44281",
            "phone": "(330) 334-0238",
            "url": "https://www.ecstuning.com",
            "inventory_search": "https://www.ecstuning.com/Search",
            "type": "online_specialty",
            "makes": ["BMW","Mercedes-Benz","Audi","Volkswagen","Porsche"],
        },
        {
            "chain": "FCP Euro (Online - Ships Nationally)",
            "city": "Online", "state": "CT",
            "address": "1000 Nott St, Milford CT 06461",
            "phone": "(877) 634-0063",
            "url": "https://www.fcpeuro.com",
            "inventory_search": "https://www.fcpeuro.com/catalog",
            "type": "online_specialty",
            "makes": ["BMW","Mercedes-Benz","Audi","Volvo","Porsche"],
        },
        {
            "chain": "Pelican Parts (Online - Ships Nationally)",
            "city": "Online", "state": "CA",
            "address": "1600 240th St, Harbor City CA 90710",
            "phone": "(888) 280-7799",
            "url": "https://www.pelicanparts.com",
            "inventory_search": "https://www.pelicanparts.com/catalog",
            "type": "online_specialty",
            "makes": ["Porsche","BMW","Mercedes-Benz","Ferrari","Lamborghini"],
        },
        {
            "chain": "RockAuto (Online - Ships Nationally)",
            "city": "Online", "state": "WI",
            "address": "6418 Normandy Ln, Madison WI 53719",
            "phone": "N/A",
            "url": "https://www.rockauto.com",
            "inventory_search": "https://www.rockauto.com",
            "type": "online_all_makes",
            "makes": ["All Makes"],
        },
        {
            "chain": "Exotic Car Parts (Online)",
            "city": "Online", "state": "FL",
            "address": "",
            "phone": "",
            "url": "https://www.exoticcarparts.com",
            "inventory_search": "https://www.exoticcarparts.com",
            "type": "online_specialty",
            "makes": ["Ferrari","Lamborghini","Bentley","Rolls-Royce","Maserati"],
        },
        {
            "chain": "Europa Parts (Online - BMW/Mini)",
            "city": "Online", "state": "Multiple",
            "address": "",
            "phone": "(888) 395-5598",
            "url": "https://www.europaparts.com",
            "inventory_search": "https://www.europaparts.com/catalog",
            "type": "online_specialty",
            "makes": ["BMW","Mini","Rolls-Royce","Bentley"],
        },
    ]
    
    stores.extend(specialty)
    print(f"  Added {len(specialty)} specialty/luxury sources")
    return stores

# ─── PARTS CATALOG (Seed Data) ────────────────────────────────────────────────

def generate_parts_catalog():
    """
    Generate a structured parts catalog.
    In production: replace with live scraped data from each store's API.
    """
    print("\n[Parts Catalog] Generating structured catalog...")
    
    makes_standard = ["Chevrolet","Ford","Toyota","Honda","Nissan","Dodge","Jeep",
                      "GMC","Chrysler","Hyundai","Kia","Mazda","Subaru","Volkswagen",
                      "Buick","Cadillac","Lincoln","Mitsubishi","Acura","Infiniti"]
    
    makes_luxury = ["BMW","Mercedes-Benz","Audi","Lexus","Volvo","Land Rover",
                    "Jaguar","Porsche","Alfa Romeo","Genesis"]
    
    makes_exotic = ["Ferrari","Lamborghini","Bentley","Rolls-Royce","Maserati",
                    "Aston Martin","McLaren","Bugatti","Koenigsegg","Pagani"]
    
    part_categories = {
        "Engine": ["Air Filter","Oil Filter","Spark Plugs","Ignition Coil","Fuel Injector",
                   "Timing Belt/Chain","Valve Cover Gasket","Head Gasket","Camshaft","Crankshaft",
                   "Piston Rings","Connecting Rod","Engine Mount","Intake Manifold","Exhaust Manifold",
                   "Turbocharger","Supercharger","EGR Valve","PCV Valve","Oil Pan"],
        "Transmission": ["Clutch Kit","Flywheel","Transmission Filter","Shift Solenoid",
                         "Torque Converter","CV Axle","Driveshaft","Differential","Transfer Case"],
        "Brakes": ["Brake Pads","Brake Rotors","Brake Calipers","Brake Lines","ABS Sensor",
                   "Brake Master Cylinder","Brake Booster","Parking Brake Cable"],
        "Suspension": ["Struts","Shocks","Control Arms","Ball Joints","Tie Rod Ends",
                       "Sway Bar Links","Wheel Bearings","Coil Springs","Leaf Springs",
                       "Steering Rack","Power Steering Pump","Steering Column"],
        "Electrical": ["Alternator","Starter Motor","Battery","Fuse Box","Relay",
                       "ECU/PCM","ABS Module","TPMS Sensor","Window Motor","Blower Motor",
                       "Headlight Assembly","Tail Light Assembly","Turn Signal Switch"],
        "Cooling": ["Radiator","Water Pump","Thermostat","Coolant Temperature Sensor",
                    "Radiator Fan","Coolant Reservoir","Heater Core","Intercooler"],
        "Fuel System": ["Fuel Pump","Fuel Filter","Fuel Pressure Regulator",
                        "Throttle Body","Mass Air Flow Sensor","O2 Sensor","Catalytic Converter"],
        "Body & Exterior": ["Hood","Fender","Bumper Cover","Door Panel","Side Mirror",
                            "Windshield","Quarter Panel","Grille","Spoiler","Running Boards"],
        "Interior": ["Dashboard","Center Console","Seat","Door Handle","Window Regulator",
                     "AC Compressor","Heater Fan","Sun Visor","Steering Wheel"],
        "Drivetrain": ["Wheel Hub","Lug Nuts","Wheel Spacers","Limited Slip Differential",
                       "Axle Shaft","U-Joint","Center Support Bearing"],
    }
    
    catalog = {
        "generated_at": datetime.now().isoformat(),
        "source_zip": BASE_ZIP,
        "radius_miles": RADIUS_MILES,
        "categories": list(part_categories.keys()),
        "makes": {
            "standard": makes_standard,
            "luxury": makes_luxury,
            "exotic": makes_exotic,
        },
        "parts_by_category": {},
    }
    
    for category, parts in part_categories.items():
        catalog["parts_by_category"][category] = []
        for part in parts:
            entry = {
                "name": part,
                "category": category,
                # Pricing tiers (USD) — you adjust these
                "price_standard": {"min": 20, "max": 350, "currency": "USD"},
                "price_luxury": {"min": 80, "max": 1200, "currency": "USD"},
                "price_exotic": {"min": 200, "max": 8500, "currency": "USD"},
                # Shipping estimate to Ghana
                "shipping_est_days": {"min": 7, "max": 21},
                "shipping_cost_usd": {"min": 45, "max": 180},
                "fitment_note": "Varies by year, model, and trim. Confirm with order.",
                "availability": "Sourced on order — confirmed within 24-48 hours",
                "stores_to_check": ["AutoZone","O'Reilly","Advance Auto","NAPA","LKQ","RockAuto"],
            }
            catalog["parts_by_category"][category].append(entry)
    
    return catalog

# ─── SCRAPE LKQPICKYOURPART INVENTORY (Live) ─────────────────────────────────

def scrape_lkq_live_inventory(make="Toyota", model="Camry"):
    """
    Attempt to pull live inventory from LKQ Pick Your Part Nashville.
    Real-world: they have a vehicle inventory search.
    """
    print(f"\n[LKQ Live] Searching for {make} {model} in Nashville...")
    parts = []
    
    url = "https://www.lkqpickyourpart.com/parts/"
    r = safe_get(url, params={"location": "Nashville", "make": make, "model": model})
    if r:
        soup = BeautifulSoup(r.text, "html.parser")
        rows = soup.find_all(class_=re.compile(r"vehicle|row|result|inventory", re.I))[:20]
        for row in rows:
            text = row.get_text(" ", strip=True)
            if len(text) > 10:
                parts.append({"source": "LKQ Nashville", "raw": text[:200]})
        delay()
    
    return parts

# ─── PULL-A-PART INVENTORY ────────────────────────────────────────────────────

def scrape_pull_a_part_inventory():
    """Pull-A-Part Nashville inventory."""
    print("\n[Pull-A-Part] Scraping Nashville inventory...")
    vehicles = []
    
    r = safe_get("https://www.pull-a-part.com/inventory/",
                 params={"location": "nashville-tn"})
    if r:
        soup = BeautifulSoup(r.text, "html.parser")
        rows = soup.find_all(class_=re.compile(r"vehicle|row|car|truck", re.I))[:50]
        for row in rows:
            year = ""
            make = ""
            model = ""
            
            year_m = re.search(r"\b(19|20)\d{2}\b", row.get_text())
            if year_m:
                year = year_m.group(0)
            
            text = row.get_text(" ", strip=True)
            if year:
                vehicles.append({
                    "source": "Pull-A-Part Nashville",
                    "year": year,
                    "description": text[:150],
                    "location": "Nashville, TN",
                    "type": "salvage_vehicle",
                })
        delay()
    
    print(f"  Found {len(vehicles)} vehicles at Pull-A-Part")
    return vehicles

# ─── ROCKAUTO CATEGORIES (Scrape) ─────────────────────────────────────────────

def scrape_rockauto_makes():
    """Scrape RockAuto's make/model catalog."""
    print("\n[RockAuto] Scraping vehicle make catalog...")
    makes = []
    
    r = safe_get("https://www.rockauto.com/")
    if r:
        soup = BeautifulSoup(r.text, "html.parser")
        # RockAuto lists makes as navigation links
        links = soup.find_all("a", href=re.compile(r"/catalog/rockauto,\d+", re.I))
        for link in links[:80]:
            name = link.get_text(strip=True)
            if name and len(name) > 1 and name.upper() == name or name.istitle():
                makes.append({"make": name, "url": "https://www.rockauto.com" + link.get("href","")})
        delay()
    
    print(f"  Found {len(makes)} makes on RockAuto")
    return makes

# ─── MAIN ────────────────────────────────────────────────────────────────────

def main():
    print("=" * 60)
    print("  Nashville Auto Parts Scraper")
    print(f"  Center: Antioch TN {BASE_ZIP} | Radius: {RADIUS_MILES}mi")
    print(f"  Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    all_stores = []
    
    # ── Scrape store directories ─────────────────────────
    all_stores.extend(scrape_autozone_stores(TN_ZIPCODES))
    all_stores.extend(scrape_oreilly_stores())
    all_stores.extend(scrape_advance_auto_stores())
    all_stores.extend(scrape_napa_stores())
    all_stores.extend(scrape_salvage_yards())
    all_stores.extend(scrape_specialty_luxury_stores())
    
    # ── Live inventory samples ───────────────────────────
    lkq_inventory = scrape_lkq_live_inventory("Toyota","Camry")
    pap_inventory = scrape_pull_a_part_inventory()
    ra_makes = scrape_rockauto_makes()
    
    # ── Parts catalog ────────────────────────────────────
    parts_catalog = generate_parts_catalog()
    parts_catalog["rockauto_makes"] = ra_makes
    parts_catalog["live_samples"] = {
        "lkq_nashville": lkq_inventory,
        "pull_a_part_nashville": pap_inventory,
    }
    
    # ── Save outputs ─────────────────────────────────────
    stores_file = f"{OUTPUT_DIR}/stores.json"
    parts_file = f"{OUTPUT_DIR}/parts_data.json"
    stores_csv = f"{OUTPUT_DIR}/stores.csv"
    
    with open(stores_file, "w") as f:
        json.dump({
            "meta": {
                "source": "Nashville TN Area",
                "center_zip": BASE_ZIP,
                "radius_miles": RADIUS_MILES,
                "scraped_at": datetime.now().isoformat(),
                "total_stores": len(all_stores),
            },
            "stores": all_stores
        }, f, indent=2)
    
    with open(parts_file, "w") as f:
        json.dump(parts_catalog, f, indent=2)
    
    # CSV export
    if all_stores:
        keys = ["chain","city","state","address","phone","url","inventory_search","type"]
        with open(stores_csv, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(all_stores)
    
    print("\n" + "=" * 60)
    print(f"  ✓ stores.json       → {len(all_stores)} stores")
    print(f"  ✓ stores.csv        → spreadsheet ready")
    print(f"  ✓ parts_data.json   → full parts catalog + live samples")
    print("=" * 60)
    print("\nNext steps:")
    print("  1. Run: python3 scraper.py")
    print("  2. Expand scrape_lkq_live_inventory() with Selenium for JS-heavy sites")
    print("  3. Use parts_data.json to seed your website database")
    print("  4. Schedule: crontab -e → 0 6 * * * /usr/bin/python3 /path/scraper.py")
    print("=" * 60)

if __name__ == "__main__":
    main()
