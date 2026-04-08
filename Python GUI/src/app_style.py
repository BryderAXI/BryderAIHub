"""
Styling module for the Document Classifier application.
"""
from PyQt6.QtGui import QFont, QColor


class AppStyle:
    """Application styling constants and utilities."""
    
    # Fonts
    FONT_FAMILY = "Barlow"
    
    FONT_TITLE = QFont(FONT_FAMILY, 20, QFont.Weight.Bold)
    FONT_SUBTITLE = QFont(FONT_FAMILY, 14, QFont.Weight.Bold)
    FONT_LABEL = QFont(FONT_FAMILY, 11)
    FONT_BUTTON = QFont(FONT_FAMILY, 11, QFont.Weight.Medium)
    FONT_SMALL = QFont(FONT_FAMILY, 9)
    FONT_SIDEBAR_ITEM = QFont(FONT_FAMILY, 10, QFont.Weight.Medium)
    
    # Colors
    PRIMARY_BLUE = "#1E3A8A"
    ACCENT_BLUE = "#3B82F6"
    LIGHT_BLUE = "#DBEAFE"
    WHITE = "#FFFFFF"
    DARK_BG = "#0F172A"
    LIGHT_TEXT = "#1F2937"
    MUTED_TEXT = "#6B7280"
    SIDEBAR_BG = "#F3F4F6"
    SIDEBAR_HOVER = "#E5E7EB"
    
    # Style sheets
    MAIN_WINDOW = """
        QMainWindow {
            background-color: transparent;
        }
    """
    
    CENTRAL_WIDGET = """
        QWidget {
            background-color: white;
        }
    """
    
    TITLE_LABEL = f"""
        QLabel {{
            color: {PRIMARY_BLUE};
            font-family: {FONT_FAMILY};
            font-size: 20px;
            font-weight: bold;
        }}
    """
    
    SUBTITLE_LABEL = f"""
        QLabel {{
            color: {PRIMARY_BLUE};
            font-family: {FONT_FAMILY};
            font-size: 14px;
            font-weight: bold;
        }}
    """
    
    REGULAR_LABEL = f"""
        QLabel {{
            color: {LIGHT_TEXT};
            font-family: {FONT_FAMILY};
            font-size: 11px;
        }}
    """
    
    PRIMARY_BUTTON = f"""
        QPushButton {{
            background-color: {ACCENT_BLUE};
            color: white;
            border: none;
            border-radius: 6px;
            padding: 8px 16px;
            font-family: {FONT_FAMILY};
            font-size: 11px;
            font-weight: 500;
        }}
        QPushButton:hover {{
            background-color: #2563EB;
        }}
        QPushButton:pressed {{
            background-color: #1D4ED8;
        }}
    """
    
    SECONDARY_BUTTON = f"""
        QPushButton {{
            background-color: #E5E7EB;
            color: {LIGHT_TEXT};
            border: none;
            border-radius: 6px;
            padding: 8px 16px;
            font-family: {FONT_FAMILY};
            font-size: 11px;
            font-weight: 500;
        }}
        QPushButton:hover {{
            background-color: #D1D5DB;
        }}
        QPushButton:pressed {{
            background-color: #BFDBFE;
        }}
    """
    
    SIDEBAR_BUTTON = f"""
        QPushButton {{
            background-color: transparent;
            color: {LIGHT_TEXT};
            border: none;
            border-left: 4px solid transparent;
            padding: 12px 16px;
            font-family: {FONT_FAMILY};
            font-size: 10px;
            font-weight: 500;
            text-align: left;
        }}
        QPushButton:hover {{
            background-color: {SIDEBAR_HOVER};
        }}
        QPushButton:pressed {{
            background-color: {SIDEBAR_HOVER};
            border-left: 4px solid {ACCENT_BLUE};
        }}
        QPushButton:checked {{
            background-color: {LIGHT_BLUE};
            border-left: 4px solid {ACCENT_BLUE};
            color: {PRIMARY_BLUE};
        }}
    """
    
    SIDEBAR = f"""
        QFrame {{
            background-color: {SIDEBAR_BG};
            border-right: 1px solid #D1D5DB;
        }}
    """
    
    TAB_WIDGET = f"""
        QTabWidget {{
            background-color: white;
        }}
        QTabBar {{
            background-color: white;
        }}
        QTabBar::tab {{
            background-color: #F3F4F6;
            color: {PRIMARY_BLUE};
            border: 1px solid #E5E7EB;
            padding: 8px 20px;
            margin-right: 0px;
            border-bottom: none;
            font-family: {FONT_FAMILY};
            font-size: 11px;
            font-weight: 500;
        }}
        QTabBar::tab:selected {{
            background-color: white;
            color: {ACCENT_BLUE};
            border-bottom: 2px solid {ACCENT_BLUE};
        }}
        QTabBar::tab:hover {{
            background-color: white;
        }}
    """
    
    FILE_LIST = f"""
        QListWidget {{
            background-color: #F9FAFB;
            color: {LIGHT_TEXT};
            border: 1px solid #E5E7EB;
            border-radius: 6px;
            padding: 4px;
            font-family: {FONT_FAMILY};
            font-size: 10px;
        }}
        QListWidget::item:selected {{
            background-color: {LIGHT_BLUE};
            color: {PRIMARY_BLUE};
        }}
        QListWidget::item:hover {{
            background-color: {LIGHT_BLUE};
        }}
    """
    
    OUTPUT_TEXT = f"""
        QTextEdit {{
            background-color: #1F2937;
            color: #10B981;
            border: 1px solid #374151;
            border-radius: 6px;
            padding: 8px;
            font-family: 'Courier New', monospace;
            font-size: 10px;
        }}
    """
    
    STATUS_LABEL = f"""
        QLabel {{
            color: {MUTED_TEXT};
            font-family: {FONT_FAMILY};
            font-size: 10px;
        }}
    """
    
    EMPTY_MESSAGE = f"""
        QLabel {{
            color: {MUTED_TEXT};
            font-family: {FONT_FAMILY};
            font-size: 12px;
        }}
    """
