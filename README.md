# Startup sourcing agent

It pulls early Indian tech startups from several public lists into one place, scores each one and shows the reason for the score. I used it to find a company to pitch.

This is the first version. The first run gave 955 companies, after filtering for technology sectors.

## How it works
1. **Collect.** It reads the sources below and remembers every company, so the next run shows only what is new.
2. **Filter.** It keeps AI, chips, robotics, defence and space, security, quantum, hardware and enterprise software. The government's Seed Fund portal lists 3,493 startups, and about 760 of them pass.
3. **Match.** The same company is often spelled differently on two lists, so names are cleaned before they are compared.
4. **Score.** Every point comes with a reason, so I can disagree with it.
5. **Sort.** Each company goes into Ready to pitch, Watch early or Probably too late.
6. **Learn.** I can mark a company yes or no and say why. After three choices about a sector or source, the scores start to follow.

If a source breaks or suddenly gives far fewer companies, the report says so at the top.

## How it scores
| Points | For |
|---|---|
| 3 | A core sector, such as chips, robotics, defence and space, security, quantum, AI or enterprise software |
| 1 | Any other deep tech |
| 3 | A government buyer has ordered from it |
| 2 each, up to 4 | Every extra list it appears on |
| 2 | Raised a small round recently |
| 2 | A founder is on the board of another company in here |
| 1 | Product on the market, or field trials done |
| -2 to 2 | My own past choices |

A company that raised more than $15 million, or is at Series B or later, goes to Probably too late.

## Sources it reads now
| Source | What it gives |
|---|---|
| [Startup India Seed Fund portal](https://seedfund.startupindia.gov.in/startup_portfolio) | Startups funded through incubators across the country, including ones at IITs, IIMs and BITS |
| [Chip design scheme](https://chips-dli.gov.in/DLI/edatoolsSupport) | Companies the government gave chip design tools to |
| [ARTPARK at IISc](https://www.artpark.in/portfolio) | Robotics and AI startups |
| [DeepTech India](https://thedeeptech.in/stories) | Funding news |
| [iDEX](https://idex.gov.in) | Startups the defence forces have ordered from. This is a picture PDF, so these were added by hand |

## Sources I tested and why they are not all in
I went through about 35 sources before choosing. The full list is in [SOURCES.md](SOURCES.md).

- **Campus incubators.** IIT Bombay, Madras, Delhi, Kanpur, Kharagpur, Roorkee and Hyderabad, IISc, BITS, and the IIMs at Ahmedabad, Bangalore, Calcutta, Lucknow and Kozhikode. Each site is built differently and most show no dates, so reading them one by one would break often. For now, campus startups come in through the Seed Fund portal and ARTPARK.
- **New company registrations (MCA).** The monthly list is free. November 2026 had 19,698 new companies, but it does not name the directors, and knowing the founders is the useful part. Looking them up automatically needs a paid service. The code is there, but it is switched off for now.
- **Share filings (PAS-3).** These can show a round before it is announced, but the government charges a fee per company. Better used by hand on a final few.
- **Provident fund and GST records.** Both ask for a captcha, and the provident fund rule only applies from 20 employees, which is late for this stage.
- **GitHub.** I looked for new company accounts in Bengaluru. They were mostly agencies and student groups.
- **LinkedIn.** It is not scraped. Each company in the report has a link to look up the founders yourself.

## Run it
Needs a Mac with Python 3 and Google Chrome. Double click `Start here.command`. It runs once, opens the report and then runs every Monday morning.

To run it once without the weekly schedule, use `python3 run.py`.

## Good to know
- Startups fill in their own details on the Seed Fund portal, so check them before relying on them.
- Checking the founders and the business is still a person's job.
- The company list itself is not in this repository.

Built with Claude.
