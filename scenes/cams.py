from kit import camera
SIZE = {"wide": (1920, 1080), "tall": (1000, 1850)}
def setup(which, shape):
    if which == "outside":
        if shape == "wide": return camera((-1.7, -24.0, 2.35), (.1, 0, 2.35), 27, (0, -3, 1.5), 2.0, shift=(0, .050))
        return camera((-.9, -28.0, 2.6), (1.45, 0, 2.6), 41, (0, -3, 1.5), 2.0, shift=(0, .035))
    if shape == "wide": return camera((4.98, -2.2, 1.5), (-5, -2.2, 1.5), 21.45, (0, -2.2, 1.5), 4.0, shift=(.036, -.0675))
    return camera((7.48, -2.3, 1.5), (-5, -2.3, 1.5), 36, (.4, -2.3, 1.5), 4.0, shift=(0, -.05))
