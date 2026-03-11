# 🌍 3D Solar System Visualization

A beginner-friendly Python project using **VTK** — the visualization engine that powers [ParaView](https://www.paraview.org/) — to render an animated 3D solar system.

![VTK](https://img.shields.io/badge/VTK-9.x-blue) ![Python](https://img.shields.io/badge/Python-3.9+-yellow)

## What It Does

- Renders the **Sun** as a glowing sphere at the center
- Shows **4 planets** (Mercury, Venus, Earth, Mars) with unique colors and sizes
- Draws **orbit rings** showing each planet's trajectory
- **Animates** planets orbiting the Sun at realistic relative speeds
- Sprinkles **background stars** for atmosphere
- Fully **interactive** — rotate, zoom, and pan the 3D scene with your mouse

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the visualization
python solar_system.py
```

## Controls

| Action            | Input               |
|-------------------|----------------------|
| Rotate view       | Left-click + drag    |
| Zoom in/out       | Scroll wheel         |
| Pan view          | Middle-click + drag  |
| Quit              | Press `q`            |

## What You'll Learn

This project introduces core VTK / ParaView concepts:

| Concept               | What It Means                                        |
|------------------------|------------------------------------------------------|
| **Sources**            | Geometry generators (e.g. `vtkSphereSource`)         |
| **Mappers**            | Convert data → graphics primitives                   |
| **Actors**             | Objects placed in the 3D scene                       |
| **Renderer**           | The "canvas" that draws everything                   |
| **RenderWindow**       | OS window that holds the renderer                    |
| **Interactor**         | Captures mouse/keyboard and controls the camera      |
| **Timer callbacks**    | How to animate things over time                      |

## Project Structure

```
paraviewproject/
├── solar_system.py      # Main visualization script
├── requirements.txt     # Python dependencies
└── README.md            # This file
```

## Next Steps

Once you're comfortable, try:
- Adding more planets (Jupiter, Saturn, etc.)
- Adding planet **labels** (use `vtkBillboardTextActor3D`)
- Making orbits **elliptical** instead of circular
- Adding a **moon** orbiting Earth
- Exporting a screenshot with `vtkWindowToImageFilter`
