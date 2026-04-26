import folium
import math
import requests
import shodan
import argparse
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut

class TargetMapper:
    def __init__(self, address):
        self.address = address
        self.lat = None
        self.lon = None
        self.bounding_box = {}
        self.wireless_networks = []
        self.geolocator = Nominatim(user_agent="OSINT_Corporate_Mapper_v2")
        self.iot_devices = []

    def geocode_target(self):
        """Converts the physical address to GPS coordinates."""
        print(f"[*] Locating target: {self.address}...")
        try:
            location = self.geolocator.geocode(self.address)
            if location:
                self.lat = location.latitude
                self.lon = location.longitude
                print(f"[+] Target acquired: {self.lat}, {self.lon}")
                return True
            else:
                print("[-] Address not found.")
                return False
        except GeocoderTimedOut:
            print("[-] Geocoding timed out.")
            return False

    def calculate_bounding_box(self, radius_km=0.5):
        """Calculates the North, South, East, West boundaries."""
        if not self.lat or not self.lon:
            return

        earth_radius = 6371.0
        rad_dist = radius_km / earth_radius

        min_lat = self.lat - math.degrees(rad_dist)
        max_lat = self.lat + math.degrees(rad_dist)

        delta_lon = math.asin(math.sin(rad_dist) / math.cos(math.radians(self.lat)))
        min_lon = self.lon - math.degrees(delta_lon)
        max_lon = self.lon + math.degrees(delta_lon)

        self.bounding_box = {
            "south": min_lat, "north": max_lat,
            "west": min_lon, "east": max_lon
        }
        print(f"[+] Bounding box set for a {radius_km * 1000}m radius.")

    def fetch_wigle_data(self, api_token):
        """Queries the WiGLE API for wireless networks in the bounding box."""
        if not self.bounding_box:
            print("[-] No bounding box. Run calculate_bounding_box() first.")
            return

        print("[*] Interfacing with WiGLE API. This may take a few seconds...")
        url = "https://api.wigle.net/api/v2/network/search"
        headers = {
            "Authorization": f"Basic {api_token}",
            "Accept": "application/json"
        }
        
        # WiGLE uses latrange1 (South), latrange2 (North), longrange1 (West), longrange2 (East)
        params = {
            "latrange1": self.bounding_box["south"],
            "latrange2": self.bounding_box["north"],
            "longrange1": self.bounding_box["west"],
            "longrange2": self.bounding_box["east"],
        }

        try:
            response = requests.get(url, headers=headers, params=params)
            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    self.wireless_networks = data.get("results", [])
                    print(f"[+] Intelligence gathered: {len(self.wireless_networks)} wireless networks detected.")
                else:
                    print(f"[-] WiGLE API Error: {data.get('message')}")
            else:
                print(f"[-] HTTP Error: {response.status_code} - Check your API Token.")
        except Exception as e:
            print(f"[-] Connection failed: {e}")

    def fetch_shodan_data(self, api_key):
        """Queries Shodan for exposed devices within the radius."""
        if not self.lat or not self.lon:
            return

        print("[*] Interfacing with Shodan API. Scanning for exposed devices...")
        try:
            api = shodan.Shodan(api_key)
            # Shodan uses a geo:lat,lon,radius filter. Radius is in kilometers.
            query = f"geo:{self.lat},{self.lon},0.5"
            results = api.search(query)
            
            self.iot_devices = results.get("matches", [])
            print(f"[+] Intelligence gathered: {len(self.iot_devices)} exposed IoT/infrastructure devices detected.")
            
        except shodan.APIError as e:
            print(f"[-] Shodan API Error: {e} (Note: The geo filter requires a Developer API plan)")


    def generate_intelligence_map(self, filename="target_map.html"):
        """Generates the interactive map and plots the data."""
        if not self.lat or not self.lon:
            return

        print("[*] Compiling intelligence map...")
        # Note: Using CartoDB Voyager to avoid local file blocking
        m = folium.Map(location=[self.lat, self.lon], zoom_start=16, control_scale=True, tiles="CartoDB Voyager")
        
        # Target Marker
        folium.Marker(
            [self.lat, self.lon], 
            popup=f"<b>Target:</b> {self.address}",
            icon=folium.Icon(color="black", icon="flag")
        ).add_to(m)

        # 500m Collection Zone
        folium.Circle(
            radius=500,
            location=[self.lat, self.lon],
            color="crimson",
            fill=True,
            fill_opacity=0.05
        ).add_to(m)

        # Plot Wireless Data
        for net in self.wireless_networks:
            lat = net.get("trilat")
            lon = net.get("trilong")
            ssid = net.get("ssid", "Unknown")
            encryption = net.get("encryption", "Unknown").upper()
            
            # Color-code by risk level
            if "NONE" in encryption or "Open" in encryption:
                color = "red"      # High Risk
            elif "WEP" in encryption:
                color = "orange"   # Medium/Legacy Risk
            else:
                color = "blue"     # Standard WPA2/3

            # Create an HTML popup for the marker
            popup_html = f"<b>SSID:</b> {ssid}<br><b>Encryption:</b> {encryption}<br><b>BSSID:</b> {net.get('netid')}"
            
            folium.CircleMarker(
                location=[lat, lon],
                radius=4,
                color=color,
                fill=True,
                fill_color=color,
                fill_opacity=0.7,
                popup=folium.Popup(popup_html, max_width=300)
            ).add_to(m)
	# Plot Shodan IoT Data
        for device in self.iot_devices:
            lat = device.get("location", {}).get("latitude")
            lon = device.get("location", {}).get("longitude")
            ip = device.get("ip_str", "Unknown")
            port = device.get("port", "Unknown")
            org = device.get("org", "Unknown")
            
            # Skip devices missing coordinates
            if not lat or not lon:
                continue
            
            popup_html = f"<b>IP:</b> {ip}<br><b>Port:</b> {port}<br><b>Org:</b> {org}"
            
            folium.Marker(
                location=[lat, lon],
                # Using a dark red warning icon for exposed internet devices
                icon=folium.Icon(color="darkred", icon="warning-sign"),
                popup=folium.Popup(popup_html, max_width=300)
            ).add_to(m)

        m.save(filename)
        print(f"[+] Operation complete. Map saved as {filename}")
	

# --- Execution Block ---
if __name__ == "__main__":
    # 1. Set up the command line arguments
    parser = argparse.ArgumentParser(description="Physical Intelligence Mapper (WiGLE + Shodan)")
    parser.add_argument(
        "address", 
        type=str, 
        help="The physical address or landmark to scan (e.g., '1600 Amphitheatre Parkway, Mountain View, CA')"
    )
    
    args = parser.parse_args()
    
    # 2. Paste your "Encoded for use" WiGLE token here inside the quotes
    WIGLE_API_TOKEN = "TOKEN" 
    SHODAN_API_KEY = "TOKEN"    
    mapper = TargetMapper(args.address)
    
    if mapper.geocode_target():
        mapper.calculate_bounding_box(radius_km=0.5)
        # Fetch the wireless intel
        mapper.fetch_wigle_data(api_token=WIGLE_API_TOKEN)
        mapper.fetch_shodan_data(api_key=SHODAN_API_KEY)
        # Build the map
        mapper.generate_intelligence_map()
