# EmberyLine Pack

Collaborative inspection and packing cell at the end of the EmberyLine T-shirt line.
Collaborative Robots, UC3M. Raphael García Zapata, Santiago Vega Jimenez, Ignacio Gonzalez Melendez.

| Folder | What is inside |
|---|---|
| `1_Report` | Technical report (pdf) |
| `2_RobotStudio` | `EmberyLine_Pack_Initial.rspag`, without safety measures, and `EmberyLine_Pack_Final.rspag`, with the safety fields, the fence and the improved line |
| `3_Videos` | `Video_Initial_NoSafety.mp4`, `Video_Final_SSM.mp4`, `Video_Final_EarlyReturn.mp4` (the operator comes back while the robot is carrying a carton) and `StationViewer_Final.glb` |
| `4_Risk_assessment` | Risk tables in Excel, 10 hazards with two iterations |
| `5_RAPID` | RAPID modules and I/O configuration of the final version |

## Running a station

You need RobotStudio 2026 with RobotWare 7.18.1 (OmniCore). The station starts four virtual controllers, so 16 GB of RAM are recommended.

1. Open the `.rspag` file and accept the default options of the Unpack & Work wizard. A short folder such as `C:\RS` avoids problems with long paths.
2. Wait until the four controllers are green. The first time it can take about three minutes.
3. Press Play in the Simulation tab.

If a robot does not react to the station signals, save, close RobotStudio and open the project again. The shirts and cartons disappear when the simulation stops, so it can be started again directly.

## What you will see

The operator inspects three shirts (24 s), walks to the tray, leaves one carton of each size and goes back. The GoFa packs them in the box of their size, four cartons per box. When a box is full the operator changes it.

In the final version the robot slows down to 250 mm/s when the operator is closer than 3.80 m and stops at 2.75 m. The tower light shows green, yellow or red. In the initial version it does not react to the operator at all.

## Things to change

| | Where |
|---|---|
| Speeds, cartons per box, approach height | `CellData.modx` |
| Radius of the fields | Smart Component `SC_SafetySSM`, `ProtectiveField` and `WarningField` |
| Inspection time (with 8 s the operator arrives in the middle of a transfer) | `SC_Operator`, `InspectAndFold`, property `Delay` |
| Shirts per basket, marking speed | `LineData.modx` of each IRB 1300 |
