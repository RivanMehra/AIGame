class GameConfig:
    """Game configuration and constants"""

    # Display settings
    SCREEN_WIDTH = 800
    SCREEN_HEIGHT = 600
    FPS = 60
    WINDOW_TITLE = "AI-Powered RPG"

    # Gameplay settings
    DEFAULT_PLAYER_HP = 100
    DEFAULT_PLAYER_ATTACK = 15
    DEFAULT_PLAYER_DEFENSE = 5
    DEFAULT_PLAYER_SP = 30

    # UI settings
    FONT_SIZE_SMALL = 18
    FONT_SIZE_MEDIUM = 24
    FONT_SIZE_LARGE = 36

    # Colors
    COLOR_WHITE = (255, 255, 255)
    COLOR_BLACK = (0, 0, 0)
    COLOR_RED = (255, 0, 0)
    COLOR_GREEN = (0, 255, 0)
    COLOR_BLUE = (0, 0, 255)
    COLOR_YELLOW = (255, 255, 0)
    COLOR_BACKGROUND = (30, 30, 40)

    # Overworld settings
    TILE_SIZE = 32
    MAP_WIDTH = 25  # tiles
    MAP_HEIGHT = 19  # tiles
    PLAYER_SPEED = 200  # pixels per second

    # Combat settings
    COMBAT_LOG_MAX_LINES = 5
    ANIMATION_DURATION = 1.0  # seconds
    DAMAGE_NUMBER_DURATION = 1.5  # seconds

    # Content generation settings (for future AI integration)
    MAX_LEVEL_GENERATION_ATTEMPTS = 3
    CONTENT_CACHE_SIZE = 100