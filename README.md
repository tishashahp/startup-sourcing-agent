# Startup sourcing agent

It reads the places where early Indian startups are listed, keeps the deep tech ones, leaves out consumer, and gives me one list. I used it to find a company to pitch.

## What it does
1. **Reads the sources.** IITs, IISc, IIMs, investors, government lists and funding news.
2. **Keeps deep tech.** Chips, quantum, robotics and drones, space, aviation and defence, cyber security, new materials, batteries and energy hardware, sensors and hardware, and AI.
3. **Leaves out the rest.** Consumer, health and biology, farming, education, finance and services. Every company it leaves out is saved with the reason, so I can check the filter.
4. **Removes duplicates.** Relsym on one list is Relsym Solutions on another. It compares names and websites.
5. **Separates early from late.** Listed companies, Series B and later, more than $15 million raised, more than 200 people, or on a list for over eight years.
6. **Remembers.** From the second run it shows what is new.

On 26 December 2026 it read 5,227 listings and about 1,150 early deep tech startups were left. A startup can be on more than one list.

The report is one page I can search and filter by sector and source. It shows what each startup does, the founders where the source names them, the year and where it was found.

## Sources it reads
| Source | What it gives |
|---|---|
| [IIT Bombay, SINE](https://www.sineiitb.org/portfolio/) | Founders, year, sector and description. The most complete campus list |
| [IIT Madras Research Park](https://respark.iitm.ac.in/startup-directory) | Sector and a clear line on what each one does |
| [IIT Kanpur, SIIC](https://siicincubator.com/startups) | A line on what each one does |
| [IIT Delhi, FITT](https://fitt-iitd.in/web/currentstartups) | Current startups |
| [IIT Roorkee, TIDES](https://tides.iitr.ac.in/portfolio) | Sector and description |
| [IIT Hyderabad, iTIC](https://itic.iith.ac.in/startups) | Description |
| [IISc, FSID](https://www.fsid-iisc.in/our-startups/) | Sector and description. Only the first page opens without clicking, so the deep tech names on the later pages were added by hand |
| [IISc, ARTPARK](https://www.artpark.in/portfolio) | Robotics and AI |
| [IIM Ahmedabad, IIMA Ventures](https://iimaventures.com/portfolio/) | Their own deep tech companies |
| [IIM Calcutta Innovation Park](https://www.iimcip.org/our-network/entrepreneur/list) | Sector and description |
| [Y Combinator, India](https://www.ycombinator.com/companies/location/india) | Year, team size and description |
| [Antler, India](https://www.antler.co/portfolio) | Year and description |
| [Startup India Seed Fund portal](https://seedfund.startupindia.gov.in/startup_portfolio) | Startups funded through incubators across the country |
| [Chip design scheme](https://chips-dli.gov.in/DLI/edatoolsSupport) | Companies the government gave chip design tools to |
| [DeepTech India](https://thedeeptech.in/stories) | Funding news |
| [iDEX](https://idex.gov.in) | Startups the defence forces have ordered from. Added by hand, because it is a picture PDF |

## Sources I looked at and left out
The full list is in [SOURCES.md](SOURCES.md).

- **IIM Bangalore and IIM Lucknow.** Mostly consumer, education and services.
- **IIT Kharagpur.** The site was down when I built this. It is next.
- **New company registrations (MCA).** The monthly list is free, but it does not name the founders. Looking them up automatically needs a paid service, so it is built but switched off for now.
- **Share filings (PAS-3).** These can show a round before it is announced, but there is a fee per company.
- **RDI Fund, IndiaAI and IN-SPACe lists.** Short, and mostly companies that are already well known.
- **LinkedIn.** Not scraped. The report has a link to look up a founder yourself.

## Run it
Needs a Mac with Python 3 and Google Chrome. Double click `Start here.command`. It runs once, opens the report and then runs every Monday morning. To run it once without the weekly schedule, use `python3 run.py`. To check it without the internet, use `python3 tests/test_agent.py`.

## Good to know
- The filter works on words, so it will sometimes drop a good one or keep a wrong one. AI is the loosest group, because many companies call themselves AI. `left-out.csv` shows everything it dropped.
- Startups write their own descriptions, so check them before relying on them.
- If a site changes and a source gives far fewer companies than last time, the report says so at the top.
- The company list itself is not in this repository.

Built with Claude.
