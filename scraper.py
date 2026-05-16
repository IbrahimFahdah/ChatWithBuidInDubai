import requests
from bs4 import BeautifulSoup
import json
import time

API_BASE = "https://api.buildindubai.gov.ae"
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
    'Accept': 'application/json',
    'Referer': 'https://buildindubai.gov.ae/',
    'Origin': 'https://buildindubai.gov.ae',
}

def get_service_list():
    try:
        r = requests.get(f"{API_BASE}/Home/Services", headers=HEADERS, timeout=15)
        r.raise_for_status()
        data = r.json()
        services = data.get('services', data) if isinstance(data, dict) else data
        print(f"Found {len(services)} services.")
        return services
    except Exception as e:
        print(f"Error fetching service list: {e}")
        return []

def strip_html(html_text):
    if not html_text:
        return ""
    return BeautifulSoup(html_text, 'html.parser').get_text(separator='\n', strip=True)

def get_service_details(service_id):
    try:
        r = requests.get(f"{API_BASE}/Home/ServiceDetails?Id={service_id}", headers=HEADERS, timeout=15)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        print(f"  Failed to fetch details for id={service_id}: {e}")
        return None

def main():
    services = get_service_list()
    if not services:
        print("No services found. Exiting.")
        return

    all_data = []
    for idx, svc in enumerate(services, 1):
        svc_id = svc.get('id')
        title = svc.get('titleEn', f"Service_{svc_id}")
        print(f"[{idx}/{len(services)}] {title} (id={svc_id})")

        details = get_service_details(svc_id)
        if not details:
            details = svc

        record = {
            "id": svc_id,
            "titleEn": details.get('titleEn', ''),
            "titleAr": details.get('titleAr', ''),
            "descriptionEn": details.get('descriptionEn', ''),
            "descriptionAr": details.get('descriptionAr', ''),
            "category": details.get('category', svc.get('category', {})),
            "serviceModule": details.get('serviceModuleEn', ''),
            "serviceType": details.get('serviceTypeEn', ''),
            "sla": details.get('slaEn', ''),
            "termsEn": details.get('termsEn', ''),
            "termsAr": details.get('termsAr', ''),
            "proceduresEn": strip_html(details.get('proceduresEn', '')),
            "proceduresAr": strip_html(details.get('proceduresAr', '')),
            "applyUrl": details.get('applyUrl') or details.get('newRequestURL') or details.get('baseUrl') or '',
            "profileTypes": details.get('profileTypes', svc.get('profileTypes', [])),
            "raw": details,
        }
        all_data.append(record)
        time.sleep(0.5)

    output_file = "buildindubai_services_data.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_data, f, ensure_ascii=False, indent=2)

    print(f"\nDone. {len(all_data)} services saved to {output_file}")

if __name__ == "__main__":
    main()
