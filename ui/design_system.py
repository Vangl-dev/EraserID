from PySide6.QtGui import QFont, QColor

# --- Spacing & Sizing ---
MARGIN_L = 24
MARGIN_XL = 32

SPACING_M = 8
SPACING_L = 12
SPACING_XL = 24

CARD_RADIUS = 16
CARD_PADDING = 20

BUTTON_HEIGHT = 40
BUTTON_RADIUS = 8

# --- Typography ---
FONT_FAMILY = "Segoe UI, Cantarell, Ubuntu, sans-serif"

def get_font(size=10, bold=False, weight=None):
    font = QFont()
    font.setFamily(FONT_FAMILY)
    font.setPointSize(size)
    font.setBold(bold)
    if weight:
        font.setWeight(weight)
    return font

# --- Colors (Base/Dark Theme) ---
class Colors:
    Background = QColor(30, 30, 30)
    Surface = QColor(42, 42, 42)
    SurfaceHover = QColor(50, 50, 50)
    SurfaceBorder = QColor(55, 55, 55)
    
    Primary = QColor(59, 130, 246) # Blue
    PrimaryHover = QColor(37, 99, 235)
    PrimaryBorder = QColor(47, 109, 225)
    
    TextPrimary = QColor(255, 255, 255)
    TextSecondary = QColor(160, 160, 160)
    TextMuted = QColor(120, 120, 120)
    
    Success = QColor(34, 197, 94)
    Error = QColor(239, 68, 68)
