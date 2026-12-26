# The cars that stop at Union Sq: length with the gap to the next car, half the width, where the doors are, and how many to a train.
CARS = {'r160': (18.75, 1.50, (2.30, 6.90, 11.50, 16.10), 8), 'r68': (22.95, 1.50, (2.85, 8.48, 14.12, 19.75), 6), 'r142': (15.60, 1.33, (2.55, 7.625, 12.70), 10)}
BETWEEN, GAP = .35, .13      # from car to car, and from the platform edge to the side of a car
'''Every train has its own row on the sheet of signs, 1024 by 640.  These are the pieces of a row.'''
SIGN_W, SIGN_H = 1024, 640
SIGNS = {'side': (0, 0, 640, 150), 'num': (650, 0, 370, 140), 'hold': (0, 160, 320, 48), 'lean': (330, 160, 320, 48), 'flag': (660, 150, 180, 114), 'ring': (850, 150, 160, 160), 'disc': (0, 220, 200, 200), 'map': (210, 220, 440, 272),
         'rules': (660, 320, 360, 172), 'strip': (0, 500, 1024, 76), 'hang': (0, 582, 512, 54), 'stripe': (520, 582, 500, 54), 'call': (660, 270, 90, 46)}
