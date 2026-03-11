"""
3D Solar System Visualization — A Beginner ParaView/VTK Project
================================================================
This script uses VTK (the engine behind ParaView) to render an animated
3D solar system with interactive camera controls.

Controls:
  Left-click + drag  → Rotate the view
  Scroll wheel       → Zoom in / out
  Middle-click + drag → Pan
  Press 'q'          → Quit
"""

import math
import vtk


# ---------------------------------------------------------------------------
# Configuration – planet data
# ---------------------------------------------------------------------------

class Planet:
    """Holds the visual and orbital parameters for a single planet."""

    def __init__(self, name, radius, orbit_radius, speed, color):
        self.name = name
        self.radius = radius            # sphere size
        self.orbit_radius = orbit_radius  # distance from the Sun
        self.speed = speed              # angular speed (radians per tick)
        self.color = color              # (r, g, b) each 0-1
        self.angle = 0.0                # current angle on orbit
        self.actor = None               # filled in later


PLANETS = [
    Planet("Mercury", 0.3,  3.0, 0.04,  (0.7, 0.7, 0.7)),
    Planet("Venus",   0.5,  5.0, 0.03,  (0.9, 0.7, 0.3)),
    Planet("Earth",   0.55, 7.5, 0.02,  (0.2, 0.5, 0.9)),
    Planet("Mars",    0.4, 10.0, 0.015, (0.9, 0.3, 0.2)),
]

SUN_RADIUS = 1.5
SUN_COLOR = (1.0, 0.85, 0.1)       # warm yellow
BG_COLOR_TOP = (0.0, 0.0, 0.08)    # dark-blue gradient top
BG_COLOR_BOT = (0.0, 0.0, 0.02)    # near-black gradient bottom


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------

def make_sphere_actor(radius, color, position=(0, 0, 0), opacity=1.0):
    """Create a VTK actor for a smooth sphere."""
    source = vtk.vtkSphereSource()
    source.SetRadius(radius)
    source.SetThetaResolution(48)
    source.SetPhiResolution(48)
    source.SetCenter(*position)

    mapper = vtk.vtkPolyDataMapper()
    mapper.SetInputConnection(source.GetOutputPort())

    actor = vtk.vtkActor()
    actor.SetMapper(mapper)
    actor.GetProperty().SetColor(*color)
    actor.GetProperty().SetOpacity(opacity)
    actor.GetProperty().SetInterpolationToPhong()
    return actor


def make_orbit_ring(orbit_radius, color=(0.25, 0.25, 0.35), num_points=200):
    """Create a thin circle representing a planet's orbit path."""
    points = vtk.vtkPoints()
    lines = vtk.vtkCellArray()
    line = vtk.vtkPolyLine()
    line.GetPointIds().SetNumberOfIds(num_points + 1)

    for i in range(num_points + 1):
        angle = 2.0 * math.pi * i / num_points
        x = orbit_radius * math.cos(angle)
        y = orbit_radius * math.sin(angle)
        points.InsertNextPoint(x, y, 0)
        line.GetPointIds().SetId(i, i)

    lines.InsertNextCell(line)

    poly_data = vtk.vtkPolyData()
    poly_data.SetPoints(points)
    poly_data.SetLines(lines)

    mapper = vtk.vtkPolyDataMapper()
    mapper.SetInputData(poly_data)

    actor = vtk.vtkActor()
    actor.SetMapper(mapper)
    actor.GetProperty().SetColor(*color)
    actor.GetProperty().SetLineWidth(1.5)
    actor.GetProperty().SetOpacity(0.5)
    return actor


def make_title_text(text, renderer):
    """Add a title overlay in the top-left corner."""
    text_actor = vtk.vtkTextActor()
    text_actor.SetInput(text)
    text_actor.GetTextProperty().SetFontSize(22)
    text_actor.GetTextProperty().SetColor(0.85, 0.85, 0.9)
    text_actor.GetTextProperty().SetFontFamilyToCourier()
    text_actor.GetTextProperty().BoldOn()
    text_actor.GetPositionCoordinate().SetCoordinateSystemToNormalizedViewport()
    text_actor.SetPosition(0.02, 0.93)
    renderer.AddActor2D(text_actor)
    return text_actor


def make_info_text(renderer):
    """Add a controls help overlay in the bottom-left corner."""
    text_actor = vtk.vtkTextActor()
    text_actor.SetInput(
        "Controls:  Left-drag = Rotate  |  Scroll = Zoom  |  "
        "Middle-drag = Pan  |  'q' = Quit"
    )
    text_actor.GetTextProperty().SetFontSize(14)
    text_actor.GetTextProperty().SetColor(0.55, 0.55, 0.65)
    text_actor.GetTextProperty().SetFontFamilyToCourier()
    text_actor.GetPositionCoordinate().SetCoordinateSystemToNormalizedViewport()
    text_actor.SetPosition(0.02, 0.02)
    renderer.AddActor2D(text_actor)
    return text_actor


def add_stars(renderer, n_stars=300):
    """Sprinkle small white dots in the background to look like stars."""
    import random
    random.seed(42)
    points = vtk.vtkPoints()
    for _ in range(n_stars):
        x = random.uniform(-50, 50)
        y = random.uniform(-50, 50)
        z = random.uniform(-50, 50)
        points.InsertNextPoint(x, y, z)

    poly_data = vtk.vtkPolyData()
    poly_data.SetPoints(points)

    # Create vertices so the points are visible
    verts = vtk.vtkCellArray()
    for i in range(n_stars):
        verts.InsertNextCell(1)
        verts.InsertCellPoint(i)
    poly_data.SetVerts(verts)

    mapper = vtk.vtkPolyDataMapper()
    mapper.SetInputData(poly_data)

    actor = vtk.vtkActor()
    actor.SetMapper(mapper)
    actor.GetProperty().SetColor(1.0, 1.0, 1.0)
    actor.GetProperty().SetPointSize(2.0)
    actor.GetProperty().SetOpacity(0.65)
    renderer.AddActor(actor)


# ---------------------------------------------------------------------------
# Animation callback
# ---------------------------------------------------------------------------

class AnimationCallback:
    """Called on every timer tick to update planet positions."""

    def __init__(self, planets, render_window):
        self.planets = planets
        self.render_window = render_window

    def __call__(self, caller, event):
        for planet in self.planets:
            planet.angle += planet.speed
            x = planet.orbit_radius * math.cos(planet.angle)
            y = planet.orbit_radius * math.sin(planet.angle)
            planet.actor.SetPosition(x, y, 0)
        self.render_window.Render()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    # --- Renderer ---
    renderer = vtk.vtkRenderer()
    renderer.GradientBackgroundOn()
    renderer.SetBackground(*BG_COLOR_BOT)
    renderer.SetBackground2(*BG_COLOR_TOP)

    # --- Render window ---
    render_window = vtk.vtkRenderWindow()
    render_window.SetSize(1200, 800)
    render_window.SetWindowName("Solar System — VTK / ParaView Beginner Project")
    render_window.AddRenderer(renderer)

    # --- Interactor ---
    interactor = vtk.vtkRenderWindowInteractor()
    interactor.SetRenderWindow(render_window)
    style = vtk.vtkInteractorStyleTrackballCamera()
    interactor.SetInteractorStyle(style)

    # --- Build the scene ---
    # Sun (emissive-looking)
    sun_actor = make_sphere_actor(SUN_RADIUS, SUN_COLOR)
    sun_actor.GetProperty().SetAmbient(1.0)
    sun_actor.GetProperty().SetDiffuse(0.0)
    renderer.AddActor(sun_actor)

    # Sun glow (slightly larger, translucent)
    glow = make_sphere_actor(SUN_RADIUS * 1.3, (1.0, 0.9, 0.3), opacity=0.15)
    glow.GetProperty().SetAmbient(1.0)
    glow.GetProperty().SetDiffuse(0.0)
    renderer.AddActor(glow)

    # Planets + orbit rings
    for planet in PLANETS:
        # Orbit ring
        ring = make_orbit_ring(planet.orbit_radius)
        renderer.AddActor(ring)

        # Planet sphere
        x = planet.orbit_radius * math.cos(planet.angle)
        y = planet.orbit_radius * math.sin(planet.angle)
        actor = make_sphere_actor(planet.radius, planet.color, position=(x, y, 0))
        actor.GetProperty().SetAmbient(0.3)
        actor.GetProperty().SetDiffuse(0.8)
        actor.GetProperty().SetSpecular(0.4)
        planet.actor = actor
        renderer.AddActor(actor)

    # Stars
    add_stars(renderer)

    # Lighting
    light = vtk.vtkLight()
    light.SetPosition(0, 0, 0)
    light.SetFocalPoint(5, 5, 0)
    light.SetColor(1.0, 0.95, 0.8)
    light.SetIntensity(1.2)
    renderer.AddLight(light)

    # Text overlays
    make_title_text("Solar System — VTK Beginner Project", renderer)
    make_info_text(renderer)

    # Camera
    camera = renderer.GetActiveCamera()
    camera.SetPosition(0, -20, 18)
    camera.SetFocalPoint(0, 0, 0)
    camera.SetViewUp(0, 0, 1)
    renderer.ResetCameraClippingRange()

    # --- Animation timer ---
    callback = AnimationCallback(PLANETS, render_window)
    interactor.AddObserver("TimerEvent", callback)
    interactor.CreateRepeatingTimer(30)  # ~33 fps

    # --- Go! ---
    print("🌍  Solar System Visualization is running!")
    print("    Left-drag = Rotate | Scroll = Zoom | Middle-drag = Pan | 'q' = Quit")
    render_window.Render()
    interactor.Start()


if __name__ == "__main__":
    main()
