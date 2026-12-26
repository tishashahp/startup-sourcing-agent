"""The filter. It keeps deep tech and leaves out consumer and other sectors. Every company it leaves out is saved with the reason."""
import re
SECTORS = [  # the first match wins, so a robot that uses AI counts as robotics
 ("Quantum", r"quantum|qubit"),
 ("Chips", r"semiconduct|\b(?:micro)?chips?\b|chipset|vlsi|risc-?v|\bsocs?\b|gallium nitride|photonic (?:chip|integrated|circuit)|integrated circuit|microelectronic|\bCMOS\b|electronic design automation"),
 ("Space, aviation and defence", r"space ?tech|space ?craft|space (?:&|and) aero|satellite|rocket|launch vehicle|orbital|aerospace|aeronaut|propulsion|avionic|defen[cs]e|military|geospatial|aerostat|gas turbine|jet engine|\bevtol\b|air mobility|aircraft"),
 ("Robotics and drones", r"robot|\brovers?\b|drone|unmanned|\buavs?\b|humanoid|autonomous (?:vehicle|system|machine|navigation|mobile)"),
 ("Cyber security", r"cyber|encrypt|cryptograph|malware|network security|security solutions"),
 ("New materials", r"advanced material|nano ?(?:tech|material|fib|particle|scien)|graphene|carbon (?:fib|nanotube)|ceramic|3-?d[ -]print|additive manufactur|metamaterial|superconduct|materials (?:science|&|and)|composites?\b"),
 ("Batteries and energy hardware", r"batter(?:y|ies)|green hydrogen|\bhydrogen|fuel cell|electroly[sz]er|perovskite|solar cell|supercapacitor|energy storage|electric (?:motor|powertrain)|motor control|power electronics"),
 ("Sensors and hardware", r"\bsensors?\b|sensing|photonic|\blasers?\b|lidar|\bradars?\b|\b[56]g\b|wireless|embedded|\biot\b|internet of things|edge comput|millimet(?:er|re)|technology hardware|\bhardware\b|telecom"),
 ("AI", r"\bA\.?I\b|artificial intelligence|machine learning|\bML\b|deep learning|computer vision|\bLLMs?\b|language model|speech recognition|digital twin|neural network"),
]
CONSUMER = (r"consumer|\bfoods?\b|beverage|snack|bakery|fashion|apparel|clothing|garment|jewel|beauty|cosmetic|skin ?care|hair ?care|salon|wedding|"
  r"travel|tourism|hotel|restaurant|grocer|e-?commerce|marketplace|\bd2c\b|shopping|retail|\bgaming\b|\bgames?\b|\btoys?\b|\bpets\b|gifting|"
  r"home appliance|kitchen|\bsports?\b|sportstech|cricket|fitness|\bgyms?\b|dating|entertainment|influencer|\bmusic\b|sanitary|menstru|handicraft|"
  r"home automation|social network|content creator|\bkids\b|children")
OTHER = [("health and biology", r"(?<!structural )(?<!aircraft )(?<!machine )(?<!battery )(?<!asset )(?<!equipment )health|\bmedic|medtech|hospital|patient|surg|clinic|diagnos|therap|pharma|\bdrugs?\b|vaccin|cancer|dental|bio ?tech|biolog|life ?science|wellness|genom|disease"),
 ("farming", r"agri|farm|crop|soil|dairy|aquacultur|livestock|cattle|fertili[sz]"),
 ("education", r"\bed-?tech|education|\bschools?\b|for students|learning platform|tutor|skilling|e-?learning|classroom|exam prep"),
 ("finance", r"fin ?tech|lending|\bloans?\b|insur|banking|payments?\b|invoice|wealth|\btraders?\b|stock market|income tax|\bgst\b|\btax(?:es|ation)?\b"),
 ("hiring and HR", r"hr ?tech|recruit|hiring|human resource|payroll|interview"),
 ("property and construction", r"real estate|construction|interior design|proptech"),
 ("water and waste", r"waste|water ?tech|water purif|sanitation|recycl"),
 ("media and marketing", r"advertis|marketing|media &|media and|\bfilm"),
 ("services", r"consultanc|staffing|event management|logistics & supply|\blegal|law firm|attorney|immigration")]
BROAD = {"AI", "Sensors and hardware"}
STAYS_OUT = {"health and biology", "education"}       # a farm drone is still a drone, but health and education stay out
find = lambda text: next((n for n, p in SECTORS if re.search(p, text, re.I)), None)
other = lambda text: next((n for n, p in OTHER if re.search(p, text, re.I)), None)
def check(label="", text="", trusted=False):
    """label is the sector the source gives, text is what the company does. Returns (sector, why it was left out)."""
    label, text = label or "", text or ""; start = text[:140]; text = text[:220]      # what a company does comes first, buzzwords come later
    if re.search(CONSUMER, label, re.I) or re.search(CONSUMER, start, re.I): return None, "consumer"
    by_label, by_text = find(label), find(text)
    if by_label and by_label not in BROAD: return by_label, ""
    out = (None if by_label else other(label)) or other(start)
    if out and by_text and by_text not in BROAD and out not in STAYS_OUT: return by_text, ""
    if out: return None, out
    if by_text and (not by_label or by_text not in BROAD): return by_text, ""
    if by_label or by_text: return by_label or by_text, ""
    return ("Other deep tech", "") if trusted else (None, "no deep tech words found")
