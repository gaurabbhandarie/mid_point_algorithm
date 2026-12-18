# Midpoint Subdivision Line Clipping Visualizer

A Python visualization of the **Midpoint Subdivision Line Clipping
Algorithm**. Enter a clipping window and line segment, then step through
midpoint calculations, segment subdivision, and accept/reject decisions
with an interactive Matplotlib animation.

## Features

-   Custom clipping-window and line coordinates
-   Step-by-step midpoint calculations and region-code classification
-   Visualization of accepted and rejected segments
-   Animation of rejected segments
-   Final clipped-line result

## Requirements

-   Python 3.11+
-   Matplotlib

## Installation

Clone the repository and open its directory:

``` bash
git clone <YOUR-REPOSITORY-URL>
cd <REPOSITORY-DIRECTORY>
```

Create and activate a virtual environment (Windows PowerShell):

``` powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

``` bash
python -m pip install -r requirements.txt
```

## Run

``` bash
python midpoint_subdivision.py
```

Enter the clipping-window and line coordinates in the terminal. Press
**Enter** to advance through each algorithm step.

## Dependency

`requirements.txt`:

``` text
matplotlib
```
