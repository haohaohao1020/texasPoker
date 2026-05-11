WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 750
FPS = 60

SMALL_BLIND = 10
BIG_BLIND = 20
INITIAL_CHIPS = 10000
MIN_RAISE = BIG_BLIND

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (30, 120, 80)
DARK_GREEN = (20, 80, 60)
GOLD = (218, 165, 32)
RED = (220, 20, 60)
BLUE = (30, 100, 200)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (60, 60, 60)
TABLE_GREEN = (40, 120, 60)
TABLE_BORDER = (80, 180, 100)

ROYAL_FLUSH = 9
STRAIGHT_FLUSH = 8
FOUR_OF_A_KIND = 7
FULL_HOUSE = 6
FLUSH = 5
STRAIGHT = 4
THREE_OF_A_KIND = 3
TWO_PAIR = 2
ONE_PAIR = 1
HIGH_CARD = 0

HAND_NAMES = {
    9: "皇家同花顺",
    8: "同花顺",
    7: "四条",
    6: "葫芦",
    5: "同花",
    4: "顺子",
    3: "三条",
    2: "两对",
    1: "一对",
    0: "高牌"
}

SUITS = ['黑桃', '红桃', '梅花', '方块']
RANKS = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']

SUIT_SYMBOLS = {'黑桃': 0, '红桃': 1, '梅花': 2, '方块': 3}
RANK_VALUES = {'2': 2, '3': 3, '4': 4, '5': 5, '6': 6, '7': 7, '8': 8, '9': 9, '10': 10, 'J': 11, 'Q': 12, 'K': 13, 'A': 14}

STAGE_PREFLOP = 0
STAGE_FLOP = 1
STAGE_TURN = 2
STAGE_RIVER = 3
STAGE_SHOWDOWN = 4

STAGE_NAMES = {
    0: "翻牌前",
    1: "翻牌圈",
    2: "转牌圈",
    3: "河牌圈",
    4: "摊牌阶段"
}

CARD_WIDTH = 95
CARD_HEIGHT = 135

GAME_STATE_SELECT_PLAYERS = 'select_players'
GAME_STATE_WAITING = 'waiting'
GAME_STATE_PLAYING = 'playing'
GAME_STATE_SHOWDOWN = 'showdown'

AVAILABLE_PLAYER_COUNTS = [4, 6, 8]
HUMAN_PLAYER_INDEX = 0

PLAYER_COLORS = [
    (30, 100, 200),
    (200, 30, 30),
    (30, 150, 30),
    (200, 150, 30),
    (150, 30, 200),
    (30, 180, 180),
    (180, 30, 150),
    (180, 120, 30)
]
