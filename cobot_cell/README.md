# Collaborative cell

| Folder | |
|---|---|
| `delivery` | What was handed in: report, stations, videos, risk tables and RAPID. It has its own [README](delivery/README.md) with the instructions |
| `report` | LaTeX source of the report |
| `tools` | Python scripts for the calculations and plots, and the logs of the simulations |

To build the report again (matplotlib and a LaTeX distribution with XeLaTeX, or Tectonic):

```
cd cobot_cell/tools
python measure.py                    # logs -> measured.json
python figures.py ../report/fig
python report_parts.py ../report     # risk tables and RAPID listings
cd ../report
tectonic main.tex
```

`python make_zip.py ../delivery ../EmberyLine_Pack_Delivery.zip` prepares the file for the submission.
