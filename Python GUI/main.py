"""
Main GUI application for document classification using PyQt6.
"""
import sys
import os
import logging
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QTabWidget, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QListWidget, QListWidgetItem, QTextEdit, QLabel, QFileDialog,
    QMessageBox, QFrame, QStackedWidget
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon, QPixmap, QFont, QColor, QPainter

from src.config_manager import ConfigManager
from src.azure_client import AzureClient
from src.file_manager import FileManager
from src.app_style import AppStyle

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class HeaderWidget(QWidget):
    """Custom header widget with scalable background image."""
    
    def __init__(self, background_image_path: str):
        """Initialize the header widget."""
        super().__init__()
        self.background_pixmap = None
        if os.path.exists(background_image_path):
            self.background_pixmap = QPixmap(background_image_path)
        self.scaled_background = None
    
    def paintEvent(self, event):
        """Paint the background image scaled to fit the widget."""
        if self.background_pixmap and not self.background_pixmap.isNull():
            # Scale the background to match the widget size
            self.scaled_background = self.background_pixmap.scaled(
                self.size(),
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation
            )
            
            # Paint the scaled background
            painter = QPainter(self)
            painter.drawPixmap(0, 0, self.scaled_background)
            painter.end()
        
        # Call the parent paintEvent
        super().paintEvent(event)


class DocumentClassifierWidget(QWidget):
    """Widget for document classification."""
    
    def __init__(self, env_name: str, env_key: str, azure_client=None, config_manager=None):
        """Initialize the document classifier widget."""
        super().__init__()
        self.env_name = env_name
        self.env_key = env_key
        self.azure_client = azure_client
        self.file_manager = FileManager()
        self.config_manager = config_manager
        self.selected_files = []
        self.supported_formats = config_manager.get_app_config("supported_formats") if config_manager else [".pdf"]
        
        self.init_ui()
    
    def init_ui(self):
        """Initialize the user interface."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)
        
        # Title
        title = QLabel(f"{self.env_name} - Document Classifier")
        title.setFont(AppStyle.FONT_SUBTITLE)
        title.setStyleSheet(AppStyle.SUBTITLE_LABEL)
        layout.addWidget(title)
        
        # File list label
        file_label = QLabel("Select documents to classify:")
        file_label.setFont(AppStyle.FONT_LABEL)
        file_label.setStyleSheet(AppStyle.REGULAR_LABEL)
        layout.addWidget(file_label)
        
        # File list
        self.file_list = QListWidget()
        self.file_list.setSelectionMode(QListWidget.SelectionMode.MultiSelection)
        self.file_list.setStyleSheet(AppStyle.FILE_LIST)
        self.file_list.setFont(AppStyle.FONT_SMALL)
        self.file_list.setMinimumHeight(200)
        layout.addWidget(self.file_list)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(8)
        
        browse_btn = QPushButton("📁 Browse Files")
        browse_btn.setFont(AppStyle.FONT_BUTTON)
        browse_btn.setStyleSheet(AppStyle.PRIMARY_BUTTON)
        browse_btn.clicked.connect(self.browse_files)
        button_layout.addWidget(browse_btn)
        
        classify_btn = QPushButton("🔍 Classify Selected")
        classify_btn.setFont(AppStyle.FONT_BUTTON)
        classify_btn.setStyleSheet(AppStyle.PRIMARY_BUTTON)
        classify_btn.clicked.connect(self.classify_documents)
        button_layout.addWidget(classify_btn)
        
        clear_btn = QPushButton("🗑️ Clear List")
        clear_btn.setFont(AppStyle.FONT_BUTTON)
        clear_btn.setStyleSheet(AppStyle.SECONDARY_BUTTON)
        clear_btn.clicked.connect(self.clear_files)
        button_layout.addWidget(clear_btn)
        
        layout.addLayout(button_layout)
        
        # Status
        self.status = QLabel("")
        self.status.setFont(AppStyle.FONT_SMALL)
        self.status.setStyleSheet(AppStyle.STATUS_LABEL)
        layout.addWidget(self.status)
        
        # Output label
        output_label = QLabel("Output:")
        output_label.setFont(AppStyle.FONT_LABEL)
        output_label.setStyleSheet(AppStyle.REGULAR_LABEL)
        layout.addWidget(output_label)
        
        # Output
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setStyleSheet(AppStyle.OUTPUT_TEXT)
        self.output.setFont(QFont("Courier New", 9))
        self.output.setMinimumHeight(150)
        layout.addWidget(self.output)
        
        layout.addStretch()
    
    def browse_files(self):
        """Open file browser to select documents."""
        folder = QFileDialog.getExistingDirectory(self, "Select a folder containing documents")
        if not folder:
            return
        
        files = self.file_manager.get_supported_files(folder, self.supported_formats)
        
        if not files:
            QMessageBox.warning(self, "No Files Found", 
                              f"No supported files found in {folder}\n\nSupported formats: {', '.join(self.supported_formats)}")
            return
        
        self.selected_files = files
        self.file_list.clear()
        for f in files:
            item = QListWidgetItem(os.path.basename(f))
            self.file_list.addItem(item)
        
        self.status.setText(f"✓ Loaded {len(files)} file(s)")
        self.append_output(f"✓ Loaded {len(files)} file(s) from {folder}\n")
    
    def classify_documents(self):
        """Classify selected documents."""
        if not self.azure_client:
            QMessageBox.warning(self, "Not Configured", 
                              f"Azure backend not configured for {self.env_name}\n\n"
                              "Please update config/config.yaml with your Azure Function credentials.")
            return
        
        selected_indices = [i.row() for i in self.file_list.selectedIndexes()]
        
        if not selected_indices:
            QMessageBox.warning(self, "No Selection", "Please select at least one file to classify")
            return
        
        self.output.clear()
        self.append_output(f"🚀 Starting classification for {self.env_name}...\n")
        self.append_output("-" * 60 + "\n")
        
        for idx in selected_indices:
            if idx < len(self.selected_files):
                file_path = self.selected_files[idx]
                filename = os.path.basename(file_path)
                
                self.append_output(f"\n📄 Processing: {filename}\n")
                QApplication.processEvents()
                
                success, classification, error = self.azure_client.classify_document(file_path)
                
                if success:
                    self.append_output(f"✓ Classification: {classification}\n")
                    
                    # Rename the file
                    new_path = self.file_manager.rename_file(file_path, classification)
                    if new_path:
                        self.append_output(f"✓ File renamed: {os.path.basename(new_path)}\n")
                    else:
                        self.append_output(f"✗ Failed to rename file\n")
                else:
                    self.append_output(f"✗ Error: {error}\n")
        
        self.append_output("\n" + "-" * 60)
        self.append_output("\n✓ Classification complete!")
        self.status.setText("✓ Classification complete")
    
    def clear_files(self):
        """Clear the file list."""
        self.file_list.clear()
        self.selected_files = []
        self.output.clear()
        self.status.setText("")
    
    def append_output(self, text: str):
        """Append text to the output area."""
        self.output.append(text)


class EmptyWidget(QWidget):
    """Empty widget for future functionality."""
    
    def __init__(self, app_name: str):
        """Initialize empty widget."""
        super().__init__()
        self.init_ui(app_name)
    
    def init_ui(self, app_name: str):
        """Initialize the user interface."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        title = QLabel(app_name)
        title.setFont(AppStyle.FONT_SUBTITLE)
        title.setStyleSheet(AppStyle.SUBTITLE_LABEL)
        layout.addWidget(title)
        
        message = QLabel("Coming soon...")
        message.setFont(AppStyle.FONT_LABEL)
        message.setStyleSheet(AppStyle.EMPTY_MESSAGE)
        message.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(message)
        
        layout.addStretch()


class EnvironmentTabWidget(QWidget):
    """Tab widget with sidebar for selecting applications."""
    
    def __init__(self, env_name: str, env_key: str, apps_config: dict, config_manager=None, clients=None):
        """
        Initialize the environment tab widget.
        
        Args:
            env_name: Display name of the environment
            env_key: Configuration key
            apps_config: Dictionary of app_key: app_name
            config_manager: ConfigManager instance
            clients: Dictionary of clients
        """
        super().__init__()
        self.env_name = env_name
        self.env_key = env_key
        self.apps_config = apps_config
        self.config_manager = config_manager
        self.clients = clients or {}
        
        self.init_ui()
    
    def init_ui(self):
        """Initialize the user interface."""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Set white background for entire widget
        self.setStyleSheet("QWidget { background-color: white; }")
        
        # Sidebar
        sidebar = QFrame()
        sidebar.setStyleSheet(AppStyle.SIDEBAR)
        sidebar.setMaximumWidth(200)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)
        
        # Sidebar title
        sidebar_title = QLabel("Applications")
        sidebar_title.setFont(QFont(AppStyle.FONT_FAMILY, 10, QFont.Weight.Bold))
        sidebar_title.setStyleSheet(f"color: {AppStyle.PRIMARY_BLUE}; padding: 12px 16px;")
        sidebar_layout.addWidget(sidebar_title)
        
        # App buttons
        self.app_buttons = {}
        
        # Create stacked widget first
        self.stacked_widget = QStackedWidget()
        self.stacked_widget.setStyleSheet("QWidget { background-color: white; }")
        
        for app_key, app_name in self.apps_config.items():
            btn = QPushButton(app_name)
            btn.setFont(AppStyle.FONT_SIDEBAR_ITEM)
            btn.setStyleSheet(AppStyle.SIDEBAR_BUTTON)
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, key=app_key: self.show_app(key))
            sidebar_layout.addWidget(btn)
            self.app_buttons[app_key] = btn
            
            # Create appropriate widget
            if app_key == "document_classifier":
                widget = DocumentClassifierWidget(
                    self.env_name, 
                    self.env_key,
                    azure_client=self.clients.get(self.env_key),
                    config_manager=self.config_manager
                )
            else:
                widget = EmptyWidget(app_name)
            
            self.stacked_widget.addWidget(widget)
        
        sidebar_layout.addStretch()
        layout.addWidget(sidebar)
        
        # Content area
        content_widget = QWidget()
        content_widget.setStyleSheet("QWidget { background-color: white; }")
        layout.addWidget(content_widget, 1)
        
        # Add stacked widget to content area
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.addWidget(self.stacked_widget)
        
        # Show first app by default
        if self.app_buttons:
            first_key = list(self.app_buttons.keys())[0]
            self.app_buttons[first_key].setChecked(True)
            self.show_app(first_key)
    
    def show_app(self, app_key: str):
        """Show the selected application."""
        index = list(self.app_buttons.keys()).index(app_key)
        self.stacked_widget.setCurrentIndex(index)
        
        # Uncheck other buttons
        for key, btn in self.app_buttons.items():
            btn.setChecked(key == app_key)


class InternalAIHub(QMainWindow):
    """Main GUI application for Internal AI Hub."""
    
    def __init__(self):
        """Initialize the application."""
        super().__init__()
        self.config_manager = ConfigManager()
        self.clients = {}
        
        # Initialize Azure clients
        self._init_clients()
        
        self.init_ui()
        self.setWindowTitle("Internal AI Hub - Bryder")
        self.setGeometry(100, 100, 1400, 900)
        
        # Set window icon if it exists
        logo_path = self._get_resource_path("images/Bryder-logo-wit.svg")
        if os.path.exists(logo_path):
            self.setWindowIcon(QIcon(logo_path))
    
    def _get_resource_path(self, relative_path: str) -> str:
        """Get the absolute path to a resource."""
        return os.path.join(os.path.dirname(__file__), relative_path)
    
    def _init_clients(self):
        """Initialize Azure clients for each environment."""
        for env in ["productie", "hr"]:
            config = self.config_manager.get_azure_config(env)
            if config and config.get("function_url") and config.get("api_key"):
                self.clients[env] = AzureClient(
                    function_url=config["function_url"],
                    api_key=config["api_key"]
                )
                logger.info(f"Initialized Azure client for {env}")
            else:
                logger.warning(f"Incomplete Azure configuration for {env}")
                self.clients[env] = None
    
    def init_ui(self):
        """Initialize the user interface."""
        # Create central widget
        central_widget = QWidget()
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Set white background on central widget
        central_widget.setStyleSheet("QWidget { background-color: white; }")
        
        # Create header with gradient background
        background_path = self._get_resource_path("images/background-gradient.png")
        header_widget = HeaderWidget(background_path)
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(20, 20, 20, 20)
        header_layout.setSpacing(15)
        
        # Add white logo with transparent background
        logo_path = self._get_resource_path("images/Bryder-logo-wit.svg")
        if os.path.exists(logo_path):
            logo_label = QLabel()
            logo_label.setStyleSheet("background-color: transparent;")
            pixmap = QPixmap(logo_path).scaledToHeight(60, Qt.TransformationMode.SmoothTransformation)
            logo_label.setPixmap(pixmap)
            header_layout.addWidget(logo_label)
        
        # Add title with transparent background
        title = QLabel("Internal AI Hub")
        title.setFont(AppStyle.FONT_TITLE)
        title.setStyleSheet("color: white; font-family: Barlow; font-size: 20px; font-weight: bold; background-color: transparent;")
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        main_layout.addWidget(header_widget)
        
        # Tab widget
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget { background-color: white; }
            QTabBar { background-color: white; }
            QTabBar::tab {
                background-color: #F3F4F6;
                color: #1E3A8A;
                border: none;
                border-bottom: 2px solid #E5E7EB;
                padding: 12px 0px;
                margin-right: 0px;
                font-family: Barlow;
                font-size: 12px;
                font-weight: 500;
                width: 140px;
                text-align: center;
            }
            QTabBar::tab:selected {
                background-color: white;
                color: #3B82F6;
                border-bottom: 3px solid #3B82F6;
            }
            QTabBar::tab:hover {
                background-color: #FFFFFF;
            }
        """)
        
        # Tab configuration
        tabs_config = [
            ("Productie", "productie", {"document_classifier": "Document Classifier", "typeren": "Typeren"}),
            ("HR", "hr", {"quiz": "Quiz", "reminders": "Reminders"}),
            ("Sales", "sales", {}),
            ("Marketing", "marketing", {}),
            ("Customer Success", "cs", {}),
            ("Development", "development", {}),
            ("ICT", "ict", {}),
        ]
        
        for tab_name, tab_key, apps in tabs_config:
            if apps:
                # Create tab with sidebar
                tab = EnvironmentTabWidget(
                    tab_name, 
                    tab_key, 
                    apps,
                    config_manager=self.config_manager,
                    clients=self.clients
                )
            else:
                # Empty tab
                tab = EmptyWidget(tab_name)
            
            self.tabs.addTab(tab, tab_name)
        
        main_layout.addWidget(self.tabs, 1)
        
        # Footer with exit button
        footer_widget = QWidget()
        footer_widget.setStyleSheet("background-color: white;")
        footer_layout = QHBoxLayout(footer_widget)
        footer_layout.setContentsMargins(20, 10, 20, 10)
        footer_layout.addStretch()
        
        exit_btn = QPushButton("Exit")
        exit_btn.setFont(AppStyle.FONT_BUTTON)
        exit_btn.setStyleSheet(AppStyle.SECONDARY_BUTTON)
        exit_btn.setMaximumWidth(100)
        exit_btn.clicked.connect(self.close)
        footer_layout.addWidget(exit_btn)
        
        main_layout.addWidget(footer_widget)
        
        self.setCentralWidget(central_widget)


def main():
    """Entry point for the application."""
    app = QApplication(sys.argv)
    window = InternalAIHub()
    window.show()
    logger.info("Application started")
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
