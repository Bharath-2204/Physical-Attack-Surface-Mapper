# Physical Attack Surface Mapper (GeoMapper)

**Physical Attack Surface Mapper** is an automated Python reconnaissance tool designed to map the digital footprint immediately surrounding physical corporate facilities. By correlating geographic coordinates with specialized threat intelligence APIs, it generates an interactive map of external security gaps, highly vulnerable wireless access points, and exposed IoT infrastructure.

This tool is designed to assist Red Teams and physical penetration testers in visualizing the digital broadcast radius of a target facility prior to on-site engagements.

## Core Capabilities

- **📍 Automated Geocoding:** Converts standard physical addresses into precise GPS coordinates and calculates a 500-meter intelligence-gathering bounding box.
- **📡 Wireless Threat Mapping (WiGLE API):** Scans the bounding box for wireless access points, extracting SSIDs, BSSIDs, and encryption types. Automatically color-codes networks by interception risk (e.g., flagging Open and WEP networks as high risk).
- **🔌 Infrastructure Exposure (Shodan API):** Queries the target radius for internet-facing hardware and exposed IoT devices, returning IPs, open ports, and organization data.
- **🗺️ Interactive Visualization:** Compiles all threat data into a localized, interactive HTML map using Folium (CartoDB Voyager tiles), allowing analysts to quickly visualize the physical proximity of digital vulnerabilities.

## Installation & Setup

### 1. Prerequisites
- Python 3.8+
- [WiGLE API Token](https://wigle.net/) (Encoded for use)
- [Shodan API Key](https://developer.shodan.io/) (Requires a Developer API plan for the `geo:` filter)

### 2. Clone and Install Dependencies
```bash
git clone [https://github.com/Bharath-2204/Physical-Attack-Surface-Mapper.git](https://github.com/Bharath-2204/Physical-Attack-Surface-Mapper.git)
cd Physical-Attack-Surface-Mapper
pip install folium requests shodan geopy
```

### 3. Configure API Keys
Open `geomapper.py` in your preferred text editor and replace the placeholder API values with your actual credentials:
```python
WIGLE_API_TOKEN = "YOUR_ENCODED_WIGLE_TOKEN" 
SHODAN_API_KEY = "YOUR_SHODAN_API_KEY"  
```

## Usage Instructions

Run the script via the command line, passing the target physical address as an argument. Enclose the address in quotes.

```bash
python geomapper.py "1600 Amphitheatre Parkway, Mountain View, CA"
```

### Output Interpretation
Upon successful execution, the script will generate a `target_map.html` file in the same directory. Open this file in any web browser to view the interactive threat map.

**Map Legend:**
- 🏴 **Black Flag:** Target physical address.
- 🔴 **Red Circle:** High-Risk Wi-Fi (Open / NONE / OWE).
- 🟠 **Orange Circle:** Medium-Risk Wi-Fi (WEP).
- 🔵 **Blue Circle:** Standard Wi-Fi (WPA2 / WPA3).
- ⚠️ **Dark Red Warning:** Exposed Shodan device / IoT hardware.

## ⚠️ Disclaimer
This tool is designed strictly for authorized threat intelligence gathering, physical penetration testing, and educational purposes. Do not use this tool against facilities or networks you do not have explicit, written permission to assess. The developer is not responsible for misuse or damage caused by this program.
