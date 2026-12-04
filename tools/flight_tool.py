import os
import re
import certifi
import airportsdata
import pycountry
import requests
from dotenv import load_dotenv

load_dotenv()

os.environ["SSL_CERT_FILE"] = certifi.where()
os.environ["REQUESTS_CA_BUNDLE"] = certifi.where()

API_KEY = os.getenv("AVIATIONSTACK_API_KEY")
DEFAULT_ORIGIN_IATA = os.getenv("DEFAULT_ORIGIN_DATA","VGA")

BASE_URL = "https://api.aviationstack.com/v1/flights"

AIRPORTS = airportsdata.load("IATA")

COUNTRY_ALIASES = {
    "usa": "US",
    "u.s.a": "US",
    "u.s.": "US",
    "america": "US",
    "united states": "US",
    "uk": "GB",
    "u.k.": "GB",
    "britain": "GB",
    "england": "GB",
    "uae": "AE",
    "dubai": "AE",
    "south korea": "KR",
    "korea": "KR",
    "russia": "RU",
    "vietnam": "VN",
    "bangladesh": "BD",
    "india": "IN",
    "japan": "JP",
    "china": "CN",

    # Additional United States & UK variations
    "united states of america": "US",
    "us": "US",
    "great britain": "GB",
    "scotland": "GB",
    "wales": "GB",
    "northern ireland": "GB",
    "united kingdom": "GB",

    # Europe
    "holland": "NL",
    "netherlands": "NL",
    "the netherlands": "NL",
    "deutschland": "DE",
    "germany": "DE",
    "france": "FR",
    "italia": "IT",
    "italy": "IT",
    "espana": "ES",
    "spain": "ES",
    "czechia": "CZ",
    "czech republic": "CZ",
    "greece": "GR",
    "hellas": "GR",
    "switzerland": "CH",
    "swiss": "CH",
    "ireland": "IE",
    "republic of ireland": "IE",
    "vatican": "VA",
    "vatican city": "VA",
    "holy see": "VA",
    "bosnia": "BA",
    "bosnia and herzegovina": "BA",
    "macedonia": "MK",
    "north macedonia": "MK",
    "moldova": "MD",
    "russian federation": "RU",

    # Asia & Middle East
    "prc": "CN",
    "peoples republic of china": "CN",
    "mainland china": "CN",
    "taiwan": "TW",
    "roc": "TW",
    "republic of china": "TW",
    "chinese taipei": "TW",
    "hong kong": "HK",
    "hk": "HK",
    "macau": "MO",
    "macao": "MO",
    "bharat": "IN",
    "hindustan": "IN",
    "republic of korea": "KR",
    "rok": "KR",
    "north korea": "KP",
    "dprk": "KP",
    "viet nam": "VN",
    "burma": "MM",
    "myanmar": "MM",
    "siam": "TH",
    "thailand": "TH",
    "ceylon": "LK",
    "sri lanka": "LK",
    "persia": "IR",
    "iran": "IR",
    "islamic republic of iran": "IR",
    "united arab emirates": "AE",
    "abu dhabi": "AE",
    "ksa": "SA",
    "saudi": "SA",
    "saudi arabia": "SA",
    "turkey": "TR",
    "turkiye": "TR",
    "türkiye": "TR",
    "syria": "SY",
    "syrian arab republic": "SY",
    "palestine": "PS",
    "state of palestine": "PS",
    "laos": "LA",
    "lao": "LA",
    "brunei": "BN",
    "brunei darussalam": "BN",
    "east timor": "TL",
    "timor-leste": "TL",
    "philippines": "PH",
    "the philippines": "PH",

    # Americas
    "canada": "CA",
    "mexico": "MX",
    "brasil": "BR",
    "brazil": "BR",
    "argentina": "AR",
    "bolivia": "BO",
    "venezuela": "VE",
    "trinidad": "TT",
    "tobago": "TT",
    "trinidad and tobago": "TT",
    "antigua": "AG",
    "antigua and barbuda": "AG",
    "saint kitts": "KN",
    "st kitts": "KN",
    "st. kitts": "KN",
    "saint lucia": "LC",
    "st lucia": "LC",
    "st. lucia": "LC",
    "saint vincent": "VC",
    "st vincent": "VC",
    "st. vincent": "VC",

    # Africa
    "south africa": "ZA",
    "rsa": "ZA",
    "ivory coast": "CI",
    "cote d'ivoire": "CI",
    "côte d'ivoire": "CI",
    "drc": "CD",
    "dr congo": "CD",
    "democratic republic of the congo": "CD",
    "congo-kinshasa": "CD",
    "republic of the congo": "CG",
    "congo": "CG",
    "congo-brazzaville": "CG",
    "cape verde": "CV",
    "cabo verde": "CV",
    "swaziland": "SZ",
    "eswatini": "SZ",
    "tanzania": "TZ",
    "united republic of tanzania": "TZ",
    "gambia": "GM",
    "the gambia": "GM",
    "car": "CF",
    "central african republic": "CF",

    # Oceania
    "australia": "AU",
    "oz": "AU",
    "aussie": "AU",
    "new zealand": "NZ",
    "nz": "NZ",
    "aotearoa": "NZ",
    "papua new guinea": "PG",
    "png": "PG",
    "micronesia": "FM",
    "federated states of micronesia": "FM",
}

# Preferred main airport for country-level search
COUNTRY_MAIN_AIRPORT = {
    "BD": "DAC",  # Dhaka, Bangladesh
    "IN": "DEL",  # New Delhi, India
    "JP": "NRT",  # Tokyo Narita, Japan
    "US": "JFK",  # New York JFK, United States
    "GB": "LHR",  # London Heathrow, United Kingdom
    "AE": "DXB",  # Dubai, United Arab Emirates
    "SG": "SIN",  # Singapore Changi, Singapore
    "MY": "KUL",  # Kuala Lumpur, Malaysia
    "TH": "BKK",  # Bangkok Suvarnabhumi, Thailand
    "ID": "CGK",  # Jakarta, Indonesia
    "CN": "PEK",  # Beijing Capital, China
    "KR": "ICN",  # Seoul Incheon, South Korea

    # Rest of Asia & Middle East
    "AF": "KBL",  # Kabul, Afghanistan
    "AM": "EVN",  # Yerevan, Armenia
    "AZ": "GYD",  # Baku, Azerbaijan
    "BH": "BAH",  # Manama, Bahrain
    "BN": "BWN",  # Bandar Seri Begawan, Brunei
    "BT": "PBH",  # Paro, Bhutan
    "GE": "TBS",  # Tbilisi, Georgia
    "HK": "HKG",  # Hong Kong
    "IL": "TLV",  # Tel Aviv, Israel
    "IQ": "BGW",  # Baghdad, Iraq
    "IR": "IKA",  # Tehran, Iran
    "JO": "AMM",  # Amman, Jordan
    "KG": "FRU",  # Bishkek, Kyrgyzstan
    "KH": "PNH",  # Phnom Penh, Cambodia
    "KP": "FNJ",  # Pyongyang, North Korea
    "KW": "KWI",  # Kuwait City, Kuwait
    "KZ": "ALA",  # Almaty, Kazakhstan
    "LA": "VTE",  # Vientiane, Laos
    "LB": "BEY",  # Beirut, Lebanon
    "LK": "CMB",  # Colombo, Sri Lanka
    "MM": "RGN",  # Yangon, Myanmar
    "MN": "UBN",  # Ulaanbaatar, Mongolia
    "MO": "MFM",  # Macau
    "MV": "MLE",  # Malé, Maldives
    "NP": "KTM",  # Kathmandu, Nepal
    "OM": "MCT",  # Muscat, Oman
    "PH": "MNL",  # Manila, Philippines
    "PK": "ISB",  # Islamabad, Pakistan
    "QA": "DOH",  # Doha, Qatar
    "SA": "RUH",  # Riyadh, Saudi Arabia
    "SY": "DAM",  # Damascus, Syria
    "TJ": "DYU",  # Dushanbe, Tajikistan
    "TL": "DIL",  # Dili, Timor-Leste
    "TM": "ASB",  # Ashgabat, Turkmenistan
    "TR": "IST",  # Istanbul, Turkey
    "TW": "TPE",  # Taipei Taoyuan, Taiwan
    "UZ": "TAS",  # Tashkent, Uzbekistan
    "VN": "SGN",  # Ho Chi Minh City, Vietnam
    "YE": "SAH",  # Sana'a, Yemen

    # Europe
    "AL": "TIA",  # Tirana, Albania
    "AT": "VIE",  # Vienna, Austria
    "BA": "SJJ",  # Sarajevo, Bosnia and Herzegovina
    "BE": "BRU",  # Brussels, Belgium
    "BG": "SOF",  # Sofia, Bulgaria
    "BY": "MSQ",  # Minsk, Belarus
    "CH": "ZRH",  # Zurich, Switzerland
    "CY": "LCA",  # Larnaca, Cyprus
    "CZ": "PRG",  # Prague, Czechia
    "DE": "FRA",  # Frankfurt, Germany
    "DK": "CPH",  # Copenhagen, Denmark
    "EE": "TLL",  # Tallinn, Estonia
    "ES": "MAD",  # Madrid, Spain
    "FI": "HEL",  # Helsinki, Finland
    "FR": "CDG",  # Paris Charles de Gaulle, France
    "GR": "ATH",  # Athens, Greece
    "HR": "ZAG",  # Zagreb, Croatia
    "HU": "BUD",  # Budapest, Hungary
    "IE": "DUB",  # Dublin, Ireland
    "IS": "KEF",  # Reykjavik Keflavik, Iceland
    "IT": "FCO",  # Rome Fiumicino, Italy
    "LT": "VNO",  # Vilnius, Lithuania
    "LU": "LUX",  # Luxembourg City, Luxembourg
    "LV": "RIX",  # Riga, Latvia
    "MD": "RMO",  # Chișinău, Moldova
    "ME": "TGD",  # Podgorica, Montenegro
    "MK": "SKP",  # Skopje, North Macedonia
    "MT": "MLA",  # Luqa, Malta
    "NL": "AMS",  # Amsterdam Schiphol, Netherlands
    "NO": "OSL",  # Oslo, Norway
    "PL": "WAW",  # Warsaw, Poland
    "PT": "LIS",  # Lisbon, Portugal
    "RO": "OTP",  # Bucharest, Romania
    "RS": "BEG",  # Belgrade, Serbia
    "RU": "SVO",  # Moscow Sheremetyevo, Russia
    "SE": "ARN",  # Stockholm Arlanda, Sweden
    "SI": "LJU",  # Ljubljana, Slovenia
    "SK": "BTS",  # Bratislava, Slovakia
    "UA": "KBP",  # Kyiv Boryspil, Ukraine

    # North & Central America & Caribbean
    "AG": "ANU",  # St. John's, Antigua and Barbuda
    "AW": "AUA",  # Oranjestad, Aruba
    "BB": "BGI",  # Bridgetown, Barbados
    "BM": "BDA",  # Hamilton, Bermuda
    "BS": "NAS",  # Nassau, Bahamas
    "BZ": "BZE",  # Belize City, Belize
    "CA": "YYZ",  # Toronto Pearson, Canada
    "CR": "SJO",  # San José, Costa Rica
    "CU": "HAV",  # Havana, Cuba
    "CW": "CUR",  # Willemstad, Curaçao
    "DM": "DOM",  # Marigot, Dominica
    "DO": "PUJ",  # Punta Cana, Dominican Republic
    "GD": "GND",  # St. George's, Grenada
    "GT": "GUA",  # Guatemala City, Guatemala
    "HN": "XPL",  # Comayagua/Tegucigalpa, Honduras
    "HT": "PAP",  # Port-au-Prince, Haiti
    "JM": "MBJ",  # Montego Bay, Jamaica
    "KN": "SKB",  # Basseterre, Saint Kitts and Nevis
    "KY": "GCM",  # George Town, Cayman Islands
    "LC": "UVF",  # Vieux Fort, Saint Lucia
    "MX": "MEX",  # Mexico City, Mexico
    "NI": "MGA",  # Managua, Nicaragua
    "PA": "PTY",  # Panama City, Panama
    "PR": "SJU",  # San Juan, Puerto Rico
    "SV": "SAL",  # San Salvador, El Salvador
    "SX": "SXM",  # Philipsburg, Sint Maarten
    "TC": "PLS",  # Providenciales, Turks and Caicos
    "TT": "POS",  # Port of Spain, Trinidad and Tobago
    "VC": "SVD",  # Kingstown, Saint Vincent and the Grenadines
    "VI": "STT",  # St. Thomas, US Virgin Islands

    # South America
    "AR": "EZE",  # Buenos Aires Ezeiza, Argentina
    "BO": "VVI",  # Santa Cruz Viru Viru, Bolivia
    "BR": "GRU",  # São Paulo Guarulhos, Brazil
    "CL": "SCL",  # Santiago, Chile
    "CO": "BOG",  # Bogotá, Colombia
    "EC": "UIO",  # Quito, Ecuador
    "GY": "GEO",  # Georgetown, Guyana
    "PE": "LIM",  # Lima, Peru
    "PY": "ASU",  # Asunción, Paraguay
    "SR": "PBM",  # Paramaribo, Suriname
    "UY": "MVD",  # Montevideo, Uruguay
    "VE": "CCS",  # Caracas, Venezuela

    # Africa
    "AO": "LAD",  # Luanda, Angola
    "BF": "OUA",  # Ouagadougou, Burkina Faso
    "BI": "BJM",  # Bujumbura, Burundi
    "BJ": "COO",  # Cotonou, Benin
    "BW": "GBE",  # Gaborone, Botswana
    "CD": "FIH",  # Kinshasa, DR Congo
    "CF": "BGF",  # Bangui, Central African Republic
    "CG": "BZV",  # Brazzaville, Republic of the Congo
    "CI": "ABJ",  # Abidjan, Côte d'Ivoire
    "CM": "DLA",  # Douala, Cameroon
    "CV": "RAI",  # Praia, Cabo Verde
    "DJ": "JIB",  # Djibouti City, Djibouti
    "DZ": "ALG",  # Algiers, Algeria
    "EG": "CAI",  # Cairo, Egypt
    "ER": "ASM",  # Asmara, Eritrea
    "ET": "ADD",  # Addis Ababa, Ethiopia
    "GA": "LBV",  # Libreville, Gabon
    "GH": "ACC",  # Accra, Ghana
    "GM": "BJL",  # Banjul, The Gambia
    "GN": "CKY",  # Conakry, Guinea
    "GQ": "SSG",  # Malabo, Equatorial Guinea
    "GW": "OXB",  # Bissau, Guinea-Bissau
    "KE": "NBO",  # Nairobi, Kenya
    "KM": "HAH",  # Moroni, Comoros
    "LR": "ROB",  # Monrovia, Liberia
    "LS": "MSU",  # Maseru, Lesotho
    "LY": "TIP",  # Tripoli, Libya
    "MA": "CMN",  # Casablanca, Morocco
    "MG": "TNR",  # Antananarivo, Madagascar
    "ML": "BKO",  # Bamako, Mali
    "MR": "NKC",  # Nouakchott, Mauritania
    "MU": "MRU",  # Port Louis, Mauritius
    "MW": "LLW",  # Lilongwe, Malawi
    "MZ": "MPM",  # Maputo, Mozambique
    "NA": "WDH",  # Windhoek, Namibia
    "NE": "NIM",  # Niamey, Niger
    "NG": "LOS",  # Lagos, Nigeria
    "RW": "KGL",  # Kigali, Rwanda
    "SC": "SEZ",  # Mahé, Seychelles
    "SD": "KRT",  # Khartoum, Sudan
    "SL": "FNA",  # Freetown, Sierra Leone
    "SN": "DSS",  # Dakar, Senegal
    "SO": "MGQ",  # Mogadishu, Somalia
    "SS": "JUB",  # Juba, South Sudan
    "ST": "TMS",  # São Tomé, São Tomé and Príncipe
    "SZ": "SHO",  # Manzini, Eswatini
    "TD": "NDJ",  # N'Djamena, Chad
    "TG": "LFW",  # Lomé, Togo
    "TN": "TUN",  # Tunis, Tunisia
    "TZ": "DAR",  # Dar es Salaam, Tanzania
    "UG": "EBB",  # Entebbe, Uganda
    "ZA": "JNB",  # Johannesburg, South Africa
    "ZM": "LUN",  # Lusaka, Zambia
    "ZW": "HRE",  # Harare, Zimbabwe

    # Oceania
    "AS": "PPG",  # Pago Pago, American Samoa
    "AU": "SYD",  # Sydney, Australia
    "CK": "RAR",  # Rarotonga, Cook Islands
    "FJ": "NAN",  # Nadi, Fiji
    "FM": "PNI",  # Pohnpei, Micronesia
    "GU": "GUM",  # Hagåtña, Guam
    "KI": "TRW",  # Tarawa, Kiribati
    "MH": "MAJ",  # Majuro, Marshall Islands
    "MP": "SPN",  # Saipan, Northern Mariana Islands
    "NC": "NOU",  # Nouméa, New Caledonia
    "NR": "INU",  # Yaren, Nauru
    "NZ": "AKL",  # Auckland, New Zealand
    "PF": "PPT",  # Papeete, French Polynesia
    "PG": "POM",  # Port Moresby, Papua New Guinea
    "PW": "ROR",  # Koror, Palau
    "SB": "HIR",  # Honiara, Solomon Islands
    "TO": "TBU",  # Nukuʻalofa, Tonga
    "TV": "FUN",  # Funafuti, Tuvalu
    "VU": "VLI",  # Port Vila, Vanuatu
    "WS": "APW",  # Apia, Samoa
}

CITY_MAIN_AIRPORT = {
    "dhaka": "DAC",
    "delhi": "DEL",
    "new delhi": "DEL",
    "mumbai": "BOM",
    "kolkata": "CCU",
    "chennai": "MAA",
    "bangalore": "BLR",
    "bengaluru": "BLR",
    "tokyo": "NRT",
    "osaka": "KIX",

    # Bangladesh (Major Domestic & International)
    "chittagong": "CGP",
    "chattogram": "CGP",
    "sylhet": "ZYL",
    "cox's bazar": "CXB",
    "coxs bazar": "CXB",
    "jessore": "JSR",
    "jashore": "JSR",
    "rajshahi": "RJH",
    "saidpur": "SPD",
    "barisal": "BZL",
    "barishal": "BZL",

    # India (Major Hubs & Aliases)
    "bombay": "BOM",
    "calcutta": "CCU",
    "madras": "MAA",
    "hyderabad": "HYD",
    "ahmedabad": "AMD",
    "pune": "PNQ",
    "kochi": "COK",
    "cochin": "COK",
    "goa": "GOI",
    "mopa": "GOX",
    "jaipur": "JAI",
    "lucknow": "LKO",
    "thiruvananthapuram": "TRV",
    "trivandrum": "TRV",
    "kozhikode": "CCJ",
    "calicut": "CCJ",
    "guwahati": "GAU",
    "bhubaneswar": "BBI",
    "chandigarh": "IXC",
    "amritsar": "ATQ",
    "varanasi": "VNS",
    "patna": "PAT",
    "indore": "IDR",
    "coimbatore": "CJB",
    "nagpur": "NAG",
    "visakhapatnam": "VTZ",
    "vizag": "VTZ",
    "vijayawada": "VGA",
    "srinagar": "SXR",

    # Rest of South Asia
    "kathmandu": "KTM",
    "pokhara": "PKR",
    "colombo": "CMB",
    "male": "MLE",
    "malé": "MLE",
    "islamabad": "ISB",
    "karachi": "KHI",
    "lahore": "LHE",
    "paro": "PBH",
    "thimphu": "PBH",
    "kabul": "KBL",

    # East & Southeast Asia
    "kyoto": "KIX",
    "nagoya": "NGO",
    "fukuoka": "FUK",
    "sapporo": "CTS",
    "seoul": "ICN",
    "busan": "PUS",
    "beijing": "PEK",
    "peking": "PEK",
    "shanghai": "PVG",
    "guangzhou": "CAN",
    "canton": "CAN",
    "shenzhen": "SZX",
    "chengdu": "TFU",
    "hong kong": "HKG",
    "macau": "MFM",
    "macao": "MFM",
    "taipei": "TPE",
    "singapore": "SIN",
    "kuala lumpur": "KUL",
    "penang": "PEN",
    "bangkok": "BKK",
    "phuket": "HKT",
    "chiang mai": "CNX",
    "jakarta": "CGK",
    "bali": "DPS",
    "denpasar": "DPS",
    "manila": "MNL",
    "cebu": "CEB",
    "ho chi minh": "SGN",
    "ho chi minh city": "SGN",
    "saigon": "SGN",
    "hanoi": "HAN",
    "da nang": "DAD",
    "phnom penh": "PNH",
    "siem reap": "SAI",
    "yangon": "RGN",
    "rangoon": "RGN",
    "vientiane": "VTE",

    # Middle East
    "dubai": "DXB",
    "abu dhabi": "AUH",
    "sharjah": "SHJ",
    "doha": "DOH",
    "riyadh": "RUH",
    "jeddah": "JED",
    "dammam": "DMM",
    "medina": "MED",
    "madinah": "MED",
    "muscat": "MCT",
    "kuwait": "KWI",
    "kuwait city": "KWI",
    "bahrain": "BAH",
    "manama": "BAH",
    "amman": "AMM",
    "beirut": "BEY",
    "tehran": "IKA",
    "baghdad": "BGW",
    "tel aviv": "TLV",
    "jerusalem": "TLV",
    "istanbul": "IST",
    "ankara": "ESB",

    # Europe
    "london": "LHR",
    "manchester": "MAN",
    "birmingham": "BHX",
    "edinburgh": "EDI",
    "glasgow": "GLA",
    "dublin": "DUB",
    "paris": "CDG",
    "nice": "NCE",
    "lyon": "LYS",
    "frankfurt": "FRA",
    "munich": "MUC",
    "berlin": "BER",
    "hamburg": "HAM",
    "dusseldorf": "DUS",
    "amsterdam": "AMS",
    "brussels": "BRU",
    "zurich": "ZRH",
    "geneva": "GVA",
    "vienna": "VIE",
    "madrid": "MAD",
    "barcelona": "BCN",
    "lisbon": "LIS",
    "porto": "OPO",
    "rome": "FCO",
    "milan": "MXP",
    "venice": "VCE",
    "athens": "ATH",
    "prague": "PRG",
    "warsaw": "WAW",
    "budapest": "BUD",
    "bucharest": "OTP",
    "copenhagen": "CPH",
    "stockholm": "ARN",
    "oslo": "OSL",
    "helsinki": "HEL",
    "reykjavik": "KEF",
    "moscow": "SVO",
    "st petersburg": "LED",
    "saint petersburg": "LED",
    "kyiv": "KBP",
    "kiev": "KBP",

    # North America
    "new york": "JFK",
    "nyc": "JFK",
    "los angeles": "LAX",
    "la": "LAX",
    "chicago": "ORD",
    "san francisco": "SFO",
    "sf": "SFO",
    "miami": "MIA",
    "dallas": "DFW",
    "houston": "IAH",
    "atlanta": "ATL",
    "washington": "IAD",
    "washington dc": "IAD",
    "boston": "BOS",
    "seattle": "SEA",
    "las vegas": "LAS",
    "orlando": "MCO",
    "denver": "DEN",
    "phoenix": "PHX",
    "detroit": "DTW",
    "minneapolis": "MSP",
    "philadelphia": "PHL",
    "charlotte": "CLT",
    "honolulu": "HNL",
    "toronto": "YYZ",
    "vancouver": "YVR",
    "montreal": "YUL",
    "calgary": "YYC",
    "ottawa": "YOW",
    "mexico city": "MEX",
    "cancun": "CUN",
    "guadalajara": "GDL",

    # South America
    "sao paulo": "GRU",
    "são paulo": "GRU",
    "rio de janeiro": "GIG",
    "rio": "GIG",
    "buenos aires": "EZE",
    "santiago": "SCL",
    "bogota": "BOG",
    "bogotá": "BOG",
    "lima": "LIM",
    "quito": "UIO",
    "caracas": "CCS",
    "montevideo": "MVD",

    # Africa
    "cairo": "CAI",
    "alexandria": "HBE",
    "johannesburg": "JNB",
    "cape town": "CPT",
    "nairobi": "NBO",
    "addis ababa": "ADD",
    "casablanca": "CMN",
    "marrakech": "RAK",
    "lagos": "LOS",
    "abuja": "ABV",
    "accra": "ACC",
    "algiers": "ALG",
    "tunis": "TUN",
    "dar es salaam": "DAR",
    "kigali": "KGL",
    "mauritius": "MRU",

    # Oceania
    "sydney": "SYD",
    "melbourne": "MEL",
    "brisbane": "BNE",
    "perth": "PER",
    "adelaide": "ADL",
    "auckland": "AKL",
    "wellington": "WLG",
    "christchurch": "CHC",
    "queenstown": "ZQN",
    "nadi": "NAN",
    "fiji": "NAN",
}

def clean_text(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    stop_words = [
        "flight", "flights", "ticket", "tickets", "trip", "travel",
        "plan", "complete", "days", "day", "including", "hotel",
        "hotels", "sightseeing", "under", "budget", "info", "information"
    ]
    words = [w for w in text.split() if w not in stop_words]
    return " ".join(words).strip()

def country_name_to_code(text: str):
    text = clean_text(text)

    if text in COUNTRY_ALIASES:
        return COUNTRY_ALIASES[text]

    try:
        country = pycountry.countries.lookup(text)
        return country.alpha_2
    except LookupError:
        pass

    # Detect country name inside longer text
    for country in pycountry.countries:
        country_name = country.name.lower()
        if country_name in text:
            return country.alpha_2

    for alias, code in COUNTRY_ALIASES.items():
        if alias in text:
            return code

    return None

def airport_country_matches(airport: dict, country_code: str) -> bool:
    airport_country = str(airport.get("country", "")).upper().strip()

    if airport_country == country_code:
        return True

    try:
        country = pycountry.countries.get(alpha_2=country_code)
        if country and airport_country.lower() == country.name.lower():
            return True
    except Exception:
        pass

    return False

def get_best_airport_for_country(country_code: str):
    preferred = COUNTRY_MAIN_AIRPORT.get(country_code)

    if preferred and preferred in AIRPORTS:
        return preferred

    candidates = []

    for iata, airport in AIRPORTS.items():
        if not iata:
            continue

        if airport_country_matches(airport, country_code):
            name = str(airport.get("name", "")).lower()
            city = str(airport.get("city", "")).lower()

            score = 0
            if "international" in name:
                score += 50
            if "intl" in name:
                score += 40
            if "capital" in name:
                score += 20
            if city:
                score += 5

            candidates.append((score, iata))

    if not candidates:
        return None

    candidates.sort(reverse=True)
    return candidates[0][1]

def resolve_location_to_iata(location: str):
    """
    Converts country/city/airport/IATA into IATA code.

    Examples:
    Bangladesh -> DAC
    Japan -> NRT
    Dhaka -> DAC
    Tokyo -> NRT
    DAC -> DAC
    """

    if not location:
        return None

    raw_location = location.strip()

    # Direct IATA code
    if re.fullmatch(r"[A-Za-z]{3}", raw_location):
        code = raw_location.upper()
        if code in AIRPORTS:
            return code

    location_clean = clean_text(raw_location)

    if not location_clean:
        return None

    # City preferred airport
    if location_clean in CITY_MAIN_AIRPORT:
        return CITY_MAIN_AIRPORT[location_clean]

    # Country preferred airport
    country_code = country_name_to_code(location_clean)
    if country_code:
        airport = get_best_airport_for_country(country_code)
        if airport:
            return airport

    # Exact city match from airport database
    city_matches = []

    for iata, airport in AIRPORTS.items():
        city = str(airport.get("city", "")).lower().strip()
        name = str(airport.get("name", "")).lower().strip()

        score = 0

        if city == location_clean:
            score += 100
        elif location_clean in city:
            score += 70

        if location_clean in name:
            score += 50

        if "international" in name:
            score += 10

        if score > 0:
            city_matches.append((score, iata))

    if city_matches:
        city_matches.sort(reverse=True)
        return city_matches[0][1]

    return None




def find_location_mentions(query: str):
    """
    Finds country or city names inside a natural language query.
    """

    q = query.lower()
    mentions = []

    # Country aliases
    for alias in COUNTRY_ALIASES:
        if re.search(rf"\b{re.escape(alias)}\b", q):
            mentions.append(alias)

    # Country names from pycountry
    for country in pycountry.countries:
        name = country.name.lower()
        if len(name) >= 4 and re.search(rf"\b{re.escape(name)}\b", q):
            mentions.append(name)

    # City names from our preferred city map
    for city in CITY_MAIN_AIRPORT:
        if re.search(rf"\b{re.escape(city)}\b", q):
            mentions.append(city)

    # Remove duplicate while keeping order
    unique_mentions = []
    for item in mentions:
        if item not in unique_mentions:
            unique_mentions.append(item)

    return unique_mentions


def parse_route(query: str):
    """
    Returns:
    dep_iata, arr_iata

    Can return:
    None, None  -> global live flights
    DAC, NRT    -> filtered route
    DAC, None   -> all flights from DAC
    None, NRT   -> all flights to NRT
    """

    q = query.strip()
    q_lower = q.lower()

    # Global / all-country query
    global_keywords = [
        "all country",
        "all countries",
        "global flight",
        "global flights",
        "all flight",
        "all flights",
        "worldwide flight",
        "worldwide flights",
    ]

    if any(keyword in q_lower for keyword in global_keywords):
        return None, None

    # Direct IATA code route: DAC to NRT
    codes = re.findall(r"\b[A-Z]{3}\b", q)

    if len(codes) >= 2:
        dep = codes[0].upper()
        arr = codes[1].upper()
        return dep, arr

    # Pattern: from X to Y
    match = re.search(
        r"\bfrom\s+(.+?)\s+\bto\s+(.+?)(?:\s+(?:on|for|under|including|with|in|at)\b|[.!?]|$)",
        q_lower,
    )

    if match:
        origin_text = match.group(1)
        dest_text = match.group(2)

        dep_iata = resolve_location_to_iata(origin_text)
        arr_iata = resolve_location_to_iata(dest_text)

        return dep_iata, arr_iata

    # Pattern: to Y from X
    match = re.search(
        r"\bto\s+(.+?)\s+\bfrom\s+(.+?)(?:\s+(?:on|for|under|including|with|in|at)\b|[.!?]|$)",
        q_lower,
    )

    if match:
        dest_text = match.group(1)
        origin_text = match.group(2)

        dep_iata = resolve_location_to_iata(origin_text)
        arr_iata = resolve_location_to_iata(dest_text)

        return dep_iata, arr_iata

    # Pattern: flights from X
    match = re.search(r"\bfrom\s+(.+?)(?:[.!?]|$)", q_lower)

    if match:
        origin_text = match.group(1)
        dep_iata = resolve_location_to_iata(origin_text)
        return dep_iata, None

    # Pattern: flights to X
    match = re.search(r"\bto\s+(.+?)(?:[.!?]|$)", q_lower)

    if match:
        dest_text = match.group(1)
        arr_iata = resolve_location_to_iata(dest_text)
        return None, arr_iata

    # Fallback: find country/city mentions
    mentions = find_location_mentions(q)

    if len(mentions) >= 2:
        dep_iata = resolve_location_to_iata(mentions[0])
        arr_iata = resolve_location_to_iata(mentions[1])
        return dep_iata, arr_iata

    if len(mentions) == 1:
        arr_iata = resolve_location_to_iata(mentions[0])
        return DEFAULT_ORIGIN_IATA, arr_iata

    return None, None


def format_flight(flight: dict):
    airline = flight.get("airline", {}).get("name") or "Unknown airline"
    flight_number = flight.get("flight", {}).get("iata") or "Unknown flight number"
    status = flight.get("flight_status") or "Unknown"

    dep = flight.get("departure", {}) or {}
    arr = flight.get("arrival", {}) or {}

    dep_airport = dep.get("airport") or "Unknown departure airport"
    dep_iata = dep.get("iata") or "Unknown"
    dep_terminal = dep.get("terminal") or "N/A"
    dep_gate = dep.get("gate") or "N/A"
    dep_scheduled = dep.get("scheduled") or "Unknown"
    dep_delay = dep.get("delay")
    dep_delay_text = f"{dep_delay} minutes" if dep_delay is not None else "N/A"

    arr_airport = arr.get("airport") or "Unknown arrival airport"
    arr_iata = arr.get("iata") or "Unknown"
    arr_terminal = arr.get("terminal") or "N/A"
    arr_gate = arr.get("gate") or "N/A"
    arr_scheduled = arr.get("scheduled") or "Unknown"
    arr_delay = arr.get("delay")
    arr_delay_text = f"{arr_delay} minutes" if arr_delay is not None else "N/A"

    return f"""
Airline: {airline}
Flight: {flight_number}
Status: {status}

Departure:
- Airport: {dep_airport}
- IATA: {dep_iata}
- Terminal: {dep_terminal}
- Gate: {dep_gate}
- Scheduled: {dep_scheduled}
- Delay: {dep_delay_text}

Arrival:
- Airport: {arr_airport}
- IATA: {arr_iata}
- Terminal: {arr_terminal}
- Gate: {arr_gate}
- Scheduled: {arr_scheduled}
- Delay: {arr_delay_text}
""".strip()


def search_flights(query: str, limit: int = 10):
    if not API_KEY:
        return (
            "Flight API error: AVIATIONSTACK_API_KEY is missing.\n"
            "Please add this in your .env file:\n"
            "AVIATIONSTACK_API_KEY=your_api_key_here"
        )

    dep_iata, arr_iata = parse_route(query)

    params = {
        "access_key": API_KEY,
        "limit": min(limit, 100),
    }

    if dep_iata:
        params["dep_iata"] = dep_iata

    if arr_iata:
        params["arr_iata"] = arr_iata

    try:
        response = requests.get(BASE_URL, params=params, timeout=30)
        data = response.json()
    except requests.exceptions.RequestException as e:
        return f"Flight API request failed: {e}"
    except ValueError:
        return "Flight API returned invalid JSON."

    if "error" in data:
        error = data["error"]
        return (
            "Flight API error:\n"
            f"Code: {error.get('code', 'Unknown')}\n"
            f"Message: {error.get('message', 'Unknown error')}"
        )

    flight_data = data.get("data", [])

    if not flight_data:
        route_text = ""

        if dep_iata and arr_iata:
            route_text = f" for route {dep_iata} to {arr_iata}"
        elif dep_iata:
            route_text = f" from {dep_iata}"
        elif arr_iata:
            route_text = f" to {arr_iata}"

        return (
            f"No live flight data found{route_text}.\n\n"
            "Note: AviationStack provides live/status flight data, not ticket prices. "
            "For actual fare prices, use a flight-pricing API such as Amadeus."
        )

    route_info = "Global live flights"

    if dep_iata and arr_iata:
        route_info = f"Live flights from {dep_iata} to {arr_iata}"
    elif dep_iata:
        route_info = f"Live flights from {dep_iata}"
    elif arr_iata:
        route_info = f"Live flights to {arr_iata}"

    formatted_flights = [format_flight(flight) for flight in flight_data[:limit]]

    return f"{route_info}\n\n" + "\n\n---\n\n".join(formatted_flights)


if __name__ == "__main__":
    print(search_flights("Plan a 7 days Japan trip from India"))
    print("\n" + "=" * 80 + "\n")
    print(search_flights("all country flight info"))            