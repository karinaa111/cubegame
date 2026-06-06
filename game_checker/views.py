from django.shortcuts import render


# ── Puzzle limits ────────────────────────────────────────────────
LIMITS = {'red': 12, 'green': 13, 'blue': 14}


# ── Core parsing ─────────────────────────────────────────────────

def parse_games(puzzle_input: str) -> list[dict]:
    """
    Parse raw puzzle input into a list of game dicts.
    Each game: {'id': int, 'rounds': [{'red': int, 'green': int, 'blue': int}]}
    """
    games = []
    for line in puzzle_input.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        game_part, rounds_part = line.split(':', 1)
        game_id = int(game_part.strip().split()[-1])
        rounds = []
        for subset in rounds_part.split(';'):
            cubes = {'red': 0, 'green': 0, 'blue': 0}
            for item in subset.split(','):
                item = item.strip()
                if not item:
                    continue
                count, color = item.split()
                cubes[color] = int(count)
            rounds.append(cubes)
        games.append({'id': game_id, 'rounds': rounds})
    return games


# ── Task 1 ───────────────────────────────────────────────────────

def is_game_possible(game: dict, limits: dict = LIMITS) -> bool:
    """Return True if no round exceeds the given limits."""
    return all(
        cubes[color] <= limits[color]
        for round_cubes in game['rounds']
        for color in ('red', 'green', 'blue')
        for cubes in [round_cubes]
    )


def sum_possible_game_ids(games: list[dict], limits: dict = LIMITS) -> int:
    """Sum IDs of all games that are possible with the given limits."""
    return sum(g['id'] for g in games if is_game_possible(g, limits))


# ── Task 2 ───────────────────────────────────────────────────────

def minimum_cubes(game: dict) -> dict:
    """Return the minimum cubes needed for each colour to make the game possible."""
    min_r = max(r['red']   for r in game['rounds'])
    min_g = max(r['green'] for r in game['rounds'])
    min_b = max(r['blue']  for r in game['rounds'])
    return {'red': min_r, 'green': min_g, 'blue': min_b}


def game_power(game: dict) -> int:
    """Power = product of minimum red × green × blue."""
    mins = minimum_cubes(game)
    return mins['red'] * mins['green'] * mins['blue']


def sum_of_powers(games: list[dict]) -> int:
    """Sum the power of every game."""
    return sum(game_power(g) for g in games)


# ── Default example input ─────────────────────────────────────────

DEFAULT_INPUT = """\
Game 1: 3 blue, 4 red; 1 red, 2 green, 6 blue; 2 green
Game 2: 1 blue, 2 green; 3 green, 4 blue, 1 red; 1 green, 1 blue
Game 3: 8 green, 6 blue, 20 red; 5 blue, 4 red, 13 green; 5 green, 1 red
Game 4: 1 green, 3 red, 6 blue; 3 green, 6 red; 3 green, 15 blue, 14 red
Game 5: 6 red, 1 blue, 3 green; 2 blue, 1 red, 2 green
"""


# ── View ─────────────────────────────────────────────────────────

def index(request):
    context = {
        'puzzle_input': DEFAULT_INPUT,
        'limits': LIMITS,
    }

    if request.method == 'POST':
        raw = request.POST.get('puzzle_input', '').strip()
        context['puzzle_input'] = raw

        try:
            games = parse_games(raw)

            # Task 1
            possible_games = [g for g in games if is_game_possible(g, LIMITS)]
            impossible_games = [g for g in games if not is_game_possible(g, LIMITS)]
            task1_answer = sum_possible_game_ids(games, LIMITS)

            # Task 2
            game_details = []
            for g in games:
                mins = minimum_cubes(g)
                power = game_power(g)
                game_details.append({
                    'id': g['id'],
                    'possible': is_game_possible(g, LIMITS),
                    'min_red': mins['red'],
                    'min_green': mins['green'],
                    'min_blue': mins['blue'],
                    'power': power,
                })
            task2_answer = sum_of_powers(games)

            context.update({
                'games': game_details,
                'possible_ids': [g['id'] for g in possible_games],
                'impossible_ids': [g['id'] for g in impossible_games],
                'task1_answer': task1_answer,
                'task2_answer': task2_answer,
            })

        except Exception as e:
            context['error'] = f'Parsing error: {e}'

    return render(request, 'game_checker/index.html', context)
