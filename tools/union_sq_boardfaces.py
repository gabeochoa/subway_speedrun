# What a Union Sq sign actually says, read off its own words and bullets.
# station_kit writes one boardface line into the plan for every face it draws, black backs included, while this
# is set as its BOARD_CLAIMS. The sign coverage check in tests/trip_test.cpp reads those lines back and asks
# whether a person on any trip can see a board with their line on it at the start and at every fork.
#
# A claim is a letter and the platform it belongs to, like R:bway_up, or exit:any. The platform matters as
# much as the letter: a Downtown board must not pass for an uptown trip, so Downtown and Uptown in the same
# part of a board (between two | marks) pin the bullets there to that direction. Bullets with no direction
# beside them, the stacked ((L456)) on an Exit board for instance, claim both directions, because both are
# reachable the way the board points. There are two exceptions, and both are boards that say their direction
# once for the whole face: a destination board like "Downtown via Broadway Local | (R) To Bay Ridge" and a
# stair top like "v Downtown & Brooklyn | ((NQRW))". Neither carries an Exit, so a board with one direction
# word and no Exit gives that direction to every bullet on it. Crosswise local and express boards name no
# direction at all, and those claim only the platform they hang over.
#
# What the check cannot tell from this is whether an arrow is honest. That is check_signs, which follows
# every train and Exit arrow promises() below reads off the face.
PLATFORMS = {'bway_down': 'NQRW', 'bway_up': 'NQRW', 'lex_down': '456', 'lex_up': '456'}
DOWN = {'N': 'bway_down', 'Q': 'bway_down', 'R': 'bway_down', 'W': 'bway_down', '4': 'lex_down', '5': 'lex_down', '6': 'lex_down'}
UP = {'N': 'bway_up', 'Q': 'bway_up', 'R': 'bway_up', 'W': 'bway_up', '4': 'lex_up', '5': 'lex_up', '6': 'lex_up'}
ARROWS = {'^', 'v', '<', '>', '<^', '^>', 'v<', 'v>', 'uturn', '@', '#', 'blue', 'red'}

def _direction(text):
    down, up = 'Downtown' in text, 'Uptown' in text
    return 'down' if down and not up else 'up' if up and not down else None

def _claims_for(letters, text, way, zone):
    """One part of a board: its bullets, the words beside them, and the direction that applies, if any."""
    out = set()
    for letter in letters:
        if letter == 'L':
            east = any(w in text for w in ('Canarsie', 'Rockaway', 'Brooklyn'))
            west = '8 Avenue' in text or '8 Av' in text
            # "8 Avenue & Brooklyn" is both ends of the line on one board, and a plain (L) is both too.
            if east and not west: out.add('L:l_east')
            elif west and 'Brooklyn' not in text and not east: out.add('L:l_west')
            else: out |= {'L:l_east', 'L:l_west'}
        elif way == 'down': out.add(f'{letter}:{DOWN[letter]}')
        elif way == 'up': out.add(f'{letter}:{UP[letter]}')
        elif zone in PLATFORMS and letter in PLATFORMS[zone] and 'Exit' not in text and 'Entry' not in text:
            out.add(f'{letter}:{zone}')   # a crosswise or edge board: the two sides of this island, nothing else
        else: out |= {f'{letter}:{DOWN[letter]}', f'{letter}:{UP[letter]}'}
    return out

def claims(b, zone):
    """Every claim one drawn face makes, as a sorted list. A black face, a station name and a POLICE board
    all come back empty, which is the point: the check counts them and they help nobody."""
    if b is None: return []
    if b[0] != 'long':
        letters, words = tuple(b[0]), b[1]
        if len(b) > 5: letters, words = letters + tuple(b[5]), words + ' ' + b[6]   # one arrow at each end
        out = _claims_for(letters, words, _direction(words), zone)
        return sorted(out | ({'exit:any'} if 'Exit' in words else set()))
    items = [t for t in b[2]]
    whole = ' '.join(t for t in items if t not in ARROWS and not t.startswith('('))
    # One direction for the whole face, but only when there's no Exit on it: "Exit ((L456)) | Uptown ((NQRW))"
    # must keep both Lexington directions, and it does, because the 456 part carries its own Exit.
    board_way = _direction(whole) if 'Exit' not in items and 'Exit' not in whole else None
    out, part = set(), [[]]
    for t in items:
        if t == '|': part.append([])
        else: part[-1].append(t)
    for p in part:
        letters = ''.join(t[2:-2] if t.startswith('((') else t[1:-1] for t in p if t.startswith('('))
        text = ' '.join(t for t in p if t not in ARROWS and not t.startswith('('))
        out |= _claims_for(letters, text, _direction(text) or board_way, zone)
    if 'Exit' in items or 'Exit' in whole: out.add('exit:any')
    return sorted(out)

WAYS = {'^': 'up', 'v': 'up', '<': 'left', '>': 'right', '<^': 'up_left', 'v<': 'up_left', '^>': 'up_right', 'v>': 'up_right', 'uturn': 'uturn'}
LOCAL = {'bway_down': ('RW', 'bway_down_local+bway_down_w'), 'bway_up': ('RW', 'bway_up_local+bway_up_w'),
         'lex_down': ('6', 'lex_down_local'), 'lex_up': ('6', 'lex_up_local')}
EXPRESS = {'bway_down': ('NQ', 'bway_down_express'), 'bway_up': ('NQ', 'bway_up_express'),
           'lex_down': ('45', 'lex_down_express'), 'lex_up': ('45', 'lex_up_express')}

def _parts(b, zone):
    items = list(b[2])
    whole = ' '.join(t for t in items if t not in ARROWS and not t.startswith('('))
    board_way = _direction(whole) if 'Exit' not in items and 'Exit' not in whole else None
    split = [[]]
    for t in items:
        if t == '|': split.append([])
        else: split[-1].append(t)
    out = []
    for p in split:
        letters = ''.join(t[2:-2] if t.startswith('((') else t[1:-1] for t in p if t.startswith('('))
        text = ' '.join(t for t in p if t not in ARROWS and not t.startswith('('))
        out.append(dict(items=p, letters=letters, text=text,
                        claims=_claims_for(letters, text, _direction(text) or board_way, zone),
                        way=_direction(text) or board_way))
    return out

def _streets(text):
    """The street goals an Exit part names. A plus means any of that named set, the same
    way a platform name means any train at that platform; bare Exit keeps exit."""
    t = ' '.join(text.replace('\n', ' ').replace('Street', 'St').replace('Avenue', 'Av').split())
    if 'Exit' not in t: return None
    west, east = 'street_16w+street_16+street_pw+street_lw+street_sw', 'street_pk+street_15+street_zk+street_4w+street_4e+street_se+street_see'
    if 'Broadway' in t: return 'street_lw+street_sw'
    if '14 St-15 St' in t: return east
    if '14 St-16 St' in t: return west if 'West' in t else east if 'East' in t else 'exit'
    if '15 St & 16 St' in t or '15 St and 16' in t: return 'street_pw+street_pk+street_16w+street_16+street_15'
    if '16 St' in t: return 'street_16w+street_16'
    if '4 Av' in t: return 'street_4w+street_4e+street_se+street_see' + ('+street_zk' if 'East' in t else '')
    if '15 St' in t and 'East' in t: return 'street_pk'
    if '15 St' in t: return 'street_pw+street_pk+street_15'
    if '14 St' in t: return 'street_lw+street_sw+street_4w+street_4e+street_se+street_see'
    if 'Union Sq West' in t: return west
    if 'Union Sq East' in t: return east
    return 'exit'

def _places(got, text):
    out = set()
    by = {}
    for c in got:
        letter, place = c.split(':')
        by.setdefault(place, set()).add(letter)
    if 'l_east' in by and 'l_west' in by:
        out.add('l'); by.pop('l_east'); by.pop('l_west')
    for place, letters in by.items():
        if place in ('l_east', 'l_west'): out.add(place); continue
        local, express = LOCAL[place], EXPRESS[place]
        if letters <= set(local[0]): out.add(local[1])
        elif letters <= set(express[0]): out.add(express[1])
        else: out.add(place)
    streets = _streets(text)
    if streets: out.add(streets)
    return sorted(out)

def promises(b, zone):
    """Every train or Exit arrow, read from the part of the face it is drawn in.

    A bar separates promises: "v L | Exit 456" does not claim the exit is downstairs.
    Two real layouts put the bullet in the next part, though. A stair top says
    "v Downtown | NQRW", and an L side board says "v< Brooklyn | L | 8 Avenue v>".
    An arrow part with no bullet therefore borrows the nearest bullet part and reads
    it with its own words, which also keeps the L's two ends apart. Police and
    elevator arrows name no trip goal, so they are the only arrows left out.
    """
    if b is None: return ()
    if b[0] != 'long':
        if not b[2]: return ()
        got = set(claims(b, zone)) - {'exit:any'}
        places = _places(got, b[1])
        return (('uturn' if b[2] == 'uturn' else 'up', tuple(places)),) if places else ()
    parts = _parts(b, zone)
    out = []
    for i, part in enumerate(parts):
        arrows = [t for t in part['items'] if t in WAYS]
        if not arrows or 'POLICE' in part['text']: continue
        got, text = set(part['claims']), part['text']
        if not got and 'Exit' not in text:
            if '@' in part['items'] or '#' in part['items']: continue
            near = [j for j, q in enumerate(parts) if j != i and (q['letters'] or 'Exit' in q['text'])]
            if not near: continue
            q = parts[min(near, key=lambda j: (abs(j - i), bool([t for t in parts[j]['items'] if t in WAYS])))]
            got = _claims_for(q['letters'], text or q['text'], part['way'] or q['way'], zone)
            text = text if 'Exit' in text or got else q['text']
            if not got: text = q['text']
        places = _places(got, text)
        for arrow in arrows:
            if places: out.append((WAYS[arrow], tuple(places)))
    return tuple(out)
