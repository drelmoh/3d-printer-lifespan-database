# 3D Printer Lifespan Database

How many hours a 3D printer can be expected to print, for 959 printers from 224 companies.

- [Browse by company](COMPANIES.md)
- [printers.csv](printers.csv) opens in Excel or Google Sheets
- [printers.json](printers.json) has every report and source
- [printer-life.json](printer-life.json) is a small version for web pages
- [How the numbers were made](METHOD.md)

## Read this first

Only a few printers have a real number. Most rows are the same general estimate, 7,500 hours, because almost no company says how long its printers last.

| Type | What it means |
|---|---|
| Maker | The company gives a number for the whole printer |
| Owner average | The average from at least two well-used printers |
| Estimate | The average of the general range for consumer printers |
| Unknown | A special machine that the general range does not cover |

A lifespan here is for planning costs. It is not a promise. Nozzles, belts, tubes and fans wear out much sooner and are meant to be replaced.

## Add a report

Open an issue with the printer model, its total print hours, whether it still works, and a link or photo of the hours screen.

To change the data yourself, edit `printers.json` and run `python3 build.py` to rebuild the other files.
