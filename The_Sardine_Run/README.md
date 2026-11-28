# The Sardine Run · IE488

A two-dimensional Boids simulation of sardine schooling with an optional predatory seabird.

## Run locally

1. Open this project folder in VS Code.
2. Run `python -m pip install -r requirements.txt`.
3. Run `python live.py` for the interactive desktop window.
4. Open `The_Sardine_Run_Analysis.ipynb`, select the same Python environment and run all cells. The saved outputs can also be read on GitHub.

The live window lets you change the three rule weights, perception radius and population. Changing the population creates a new school. Reset restores seed 41 with the current settings. Coral-coloured fish have a neighbour inside their safety radius. Turn on **Predator bird** to show the seabird and its detection circle. Toggle the bird off to watch the school recover. The bird follows a fixed repeating diagonal path and does not capture fish.

The notebook includes the six required experiments plus a separate matched comparison with a bird disturbance. `OPENBLAS_NUM_THREADS=1 python boids.py` generates the required experiment datasets in `results/`. `python figures.py` regenerates their standalone figures. The notebook generates missing data automatically and exports analysis plots to `results/`.

## Parameters

| Parameter | Baseline |
|---|---:|
| N | 50 |
| Perception radius R | 22 |
| Safety radius Rs | 3 |
| Separation weight | 32 |
| Alignment weight | 1.5 |
| Cohesion weight | 9 |
| Periodic square side | 100 |
| Time step | 0.1 |
| Initial speed | 8 |
| Speed cap | 12 |
| Acceleration cap | 25 |
| Simulation | 500 samples, t = 0 to 49.9 |
| Tail averaging window | t = 37.5 to 49.9 |
| Seeds | 41–50 |
| Optional bird radius | 15 |
| Optional bird acceleration weight | 55 before total acceleration cap |
| Bird velocity | (18, 6.3) distance units/time unit |
| Notebook bird exposure | t = 15 through 25, upper bound excluded |

The project uses the Boids concept of Craig Reynolds (1987), NumPy and Matplotlib. 
