# Midpoint Subdivision Line Clipping Visualizer

A Python-based interactive visualization of the **Midpoint Subdivision
Line Clipping Algorithm** used in Computer Graphics.

The program lets you enter a rectangular clipping window and a line
segment, then observe how the algorithm repeatedly divides the line into
smaller segments using midpoints. It displays the process step by step
and animates rejected segments as they fall away.

## Features

-   Accepts custom clipping-window coordinates (`xmin`, `ymin`, `xmax`,
    `ymax`).
-   Accepts custom line endpoints (`P1` and `P2`).
-   Displays the clipping window and original line using Matplotlib.
-   Calculates and displays each midpoint and its coordinates.
-   Calculates 4-bit region codes using the **TBRL** convention:
    -   Top = `1000`
    -   Bottom = `0100`
    -   Right = `0010`
    -   Left = `0001`
-   Applies trivial accept and reject tests using the endpoint region
    codes.
-   Subdivides undecided line segments into two halves.
-   Processes one half first and saves the other half for later
    processing.
-   Animates rejected segments falling away from the clipping window.
-   Displays the final clipped line, subdivision count, and
    rejected-piece count.

## Requirements

### Python

-   **Python 3.11 or newer** is recommended.
-   Python must be available from your terminal.
-   `pip` is used to install the required third-party library.

Check your Python and pip versions:

``` bash
python --version
python -m pip --version
```

On Windows, if `python` is not recognized, try:

``` powershell
py --version
```

### Python libraries

The program uses one third-party library:

  -----------------------------------------------------------------------
  Library                             Purpose
  ----------------------------------- -----------------------------------
  `matplotlib`                        Draws the clipping window, line
                                      segments, midpoint markers, and
                                      animations

  -----------------------------------------------------------------------

The following modules are part of Python's standard library, so they do
**not** need to be installed separately:

-   `math` --- midpoint-related distance calculations and animation
    calculations.
-   `threading` --- keeps the Matplotlib window responsive while waiting
    for Enter.

## Installation

### 1. Clone this repository

``` bash
git clone <YOUR-GITHUB-REPOSITORY-URL>
```

Move into the project folder:

``` bash
cd <REPOSITORY-FOLDER>
```

Replace the placeholders with your actual GitHub repository URL and
folder name.

### 2. Create a virtual environment (recommended)

**Windows PowerShell:**

``` powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, you can run the program without
activating the environment by using:

``` powershell
.\.venv\Scripts\python.exe -m pip install matplotlib
```

**Windows Command Prompt:**

``` cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

**macOS / Linux:**

``` bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install the required library

``` bash
python -m pip install --upgrade pip
python -m pip install matplotlib
```

Alternatively, if the repository includes `requirements.txt`, install
dependencies with:

``` bash
python -m pip install -r requirements.txt
```

## Run the program

Run the Python file from the project directory:

``` bash
python midpoint_subdivision.py
```

If your Python file has a different name, replace
`midpoint_subdivision.py` with its actual filename.

On Windows, you can also use:

``` powershell
py midpoint_subdivision.py
```

A Matplotlib window will open after you enter the clipping-window and
line coordinates in the terminal.

## How to use

1.  Run the program.
2.  Enter the clipping-window boundaries:
    -   `xmin`: left edge
    -   `ymin`: bottom edge
    -   `xmax`: right edge
    -   `ymax`: top edge
3.  Enter the two endpoints of the line:
    -   `x1`, `y1`: first endpoint
    -   `x2`, `y2`: second endpoint
4.  The clipping window and original line are displayed.
5.  Press **Enter** in the terminal to begin the algorithm.
6.  Continue pressing **Enter** to advance through the steps.
7.  Observe the region codes, midpoint calculations, subdivisions,
    accepted pieces, and rejected-piece animations.
8.  When processing is complete, check the final result in the terminal
    and the plot.
9.  Press **Enter** once more to close the plot.

**Important:** Keep the terminal and Matplotlib plot window open while
the program is running. Enter is pressed in the terminal, not in the
plot window.

## How the algorithm works

For each segment, the program calculates the region code of both
endpoints.

-   **Trivial accept:** If both endpoint region codes are `0000`, the
    segment is inside the clipping window and is accepted.

-   **Trivial reject:** If the bitwise AND of the endpoint region codes
    is non-zero, both endpoints are outside on at least one common side,
    so the segment is rejected.

-   **Subdivision:** Otherwise, the segment is undecided. The program
    calculates its midpoint:

    \[ x_m = `\frac{x_1+x_2}{2}`{=tex}, `\qquad`{=tex} y_m =
    `\frac{y_1+y_2}{2}`{=tex} \]

    It then divides the segment into two halves and processes them.

The program uses a tolerance to stop subdivision when a segment becomes
sufficiently short. The current tolerance is set to `1.0` coordinate
unit in the source code. Because the method is based on repeated
subdivision and a tolerance, the final clipped endpoints are approximate
rather than mathematically exact.

## Project structure

A simple repository structure can be:

``` text
midpoint-subdivision-line-clipping/
│
├── midpoint_subdivision.py
├── requirements.txt
├── README.md
└── .gitignore
```

Use your actual Python filename if it differs from
`midpoint_subdivision.py`.

## Troubleshooting

### `ModuleNotFoundError: No module named 'matplotlib'`

Install Matplotlib in the same Python environment used to run the
program:

``` bash
python -m pip install matplotlib
```

### `python` is not recognized

On Windows, try:

``` powershell
py --version
py -m pip install matplotlib
py midpoint_subdivision.py
```

If neither command works, install Python and ensure it is added to PATH.

### The Matplotlib window does not appear or does not update

-   Run the program in a desktop environment that supports graphical
    windows.
-   Do not close the Matplotlib window while the algorithm is running.
-   Keep the terminal open and press Enter there to advance each step.
-   If using an IDE, make sure its Matplotlib backend supports
    interactive windows.

## Notes

-   The clipping window must have `xmin < xmax` and `ymin < ymax`.
-   The two line endpoints must be different.
-   The subdivision tolerance is currently configured in the source code
    as `TOLERANCE = 1.0`.
-   The final result is approximate and depends on the selected
    tolerance.

## License

Add a license to this repository if you intend to make the project
available for reuse. Until a license is added, do not assume that others
have permission to reuse the code.
