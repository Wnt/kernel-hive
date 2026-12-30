"""Sizes of the 15-inch colour monitor that the closed set, the opened set and the leads share. Millimetres; origin on the unit's lid under
the middle of the foot, front -Y, the head level (the photo has it tilted back by 14 degrees).

Outer box 397 x 397 x 450: MEASURED by the maker (table 11-2). Front, bezel, picture, marks and foot: SCALED from the DN3000 photo with
its camera solved on the system unit. Profile of the body: SCALED from figure 11-1. Rear panel: ESTIMATE after figure 10-6."""

W, H, D = 397.0, 397.0, 450.0
FRONT, REAR = -196.0, 254.0
Z0 = 69.0  # lower edge of the front
MIDZ = Z0 + 164.0  # middle of the picture tube
BEZEL = (330.0, 250.0)  # blue-grey frame, outer
MOUTH = (314.0, 234.0)  # opening at the front of its slope
INNER = (309.0, 229.0)  # and where it meets the glass
APEX, RADIUS = FRONT + 9.0, 600.0  # middle of the glass, radius of its face
RASTER = (267.0, 200.0)  # table 11-2: active picture
FRAME = 62.0  # depth of the front frame, up to the seam
TOP_FLAT, TOP_LOW = FRONT + 247.0, FRONT + 300.0  # the top is level up to here, then falls to the lower rear part
REAR_W, REAR_Z = 347.0, (Z0 + 36.0, 397.0 - 56.0)
FOOT = (264.0, 262.0, 20.0)
PANEL = (0.0, 246.0, 153.0, 250.0, 46.0)  # x, y of its face, z of its middle, width, height
BNC = {"R": 96.0, "G": 70.0, "B": 44.0}  # seen from behind: R, G, B from left to right
BNC_Z = 153.0
INLET = (-88.0, 153.0)
SELECTOR = (-30.0, 153.0)
MARKS_Z = Z0 + 9.0
SUN, CONTRAST, OFF, ON, LAMP = 36.0, 73.0, 117.0, 132.0, (126.0, Z0 + 15.7)
LABEL = (-158.0, Z0 + 20.5, 39.0, 12.0)  # middle x, z, width, height
