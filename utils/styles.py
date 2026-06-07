# Стили интерфейса — пастельная палитра (лаванда, нежная роза, мята)
APP_STYLES = {
    "main_window": """
        QMainWindow {
            background-color: #f5f0f8;
            font-family: 'Segoe UI', Arial, sans-serif;
        }
    """,
    "navigation": """
        QWidget#nav_widget {
            background-color: #e4d9ef;
        }
        QPushButton#nav_button {
            background-color: transparent;
            color: #4a3f59;
            border: none;
            padding: 12px 24px;
            font-size: 14px;
            font-weight: bold;
            border-radius: 8px;
        }
        QPushButton#nav_button:hover {
            background-color: #efe6f7;
        }
        QPushButton#nav_button:pressed {
            background-color: #e0d4f0;
        }
        QPushButton#nav_button.active {
            background-color: #f5dce8;
            border-bottom: 3px solid #e8b8c8;
        }
    """,
    "table": """
        QTableWidget {
            background-color: #fefcff;
            alternate-background-color: #f8f4fc;
            gridline-color: #e8dff2;
            font-size: 11pt;
            color: #5c5670;
        }
        QHeaderView::section {
            background-color: #ddd0ef;
            color: #453a55;
            padding: 8px;
            border: 1px solid #d0c4e4;
            font-weight: bold;
        }
        QTableWidget::item {
            padding: 6px;
        }
        QTableWidget::item:selected {
            background-color: #e4d4ef;
            color: #3a3148;
        }
    """,
    "button": """
        QPushButton {
            background-color: #cbb9e0;
            color: #3d3550;
            border: none;
            padding: 10px 20px;
            border-radius: 8px;
            font-weight: bold;
            font-size: 12pt;
            min-height: 40px;
        }
        QPushButton:hover {
            background-color: #bfb0d4;
        }
        QPushButton:pressed {
            background-color: #b3a3c8;
        }
        QPushButton:disabled {
            background-color: #e8e2f0;
            color: #9a92a8;
        }
    """,
    "group_box": """
        QGroupBox {
            font-weight: bold;
            border: 1px solid #e0d4ea;
            border-radius: 10px;
            margin-top: 12px;
            padding-top: 12px;
            font-size: 12pt;
            color: #5c5670;
            background-color: #fefcff;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 12px;
            padding: 0 6px 0 6px;
            color: #6b6080;
        }
    """,
    "spin_box": """
        QSpinBox, QDoubleSpinBox {
            padding: 6px;
            border: 1px solid #dcd0ea;
            border-radius: 6px;
            background-color: #fefcff;
            selection-background-color: #d4c4e8;
            selection-color: #3a3148;
            color: #5c5670;
        }
        QSpinBox:hover, QDoubleSpinBox:hover {
            border: 1px solid #cbb9e0;
        }
        QSpinBox:focus, QDoubleSpinBox:focus {
            border: 2px solid #c9b8e0;
        }
    """,
    "label": """
        QLabel {
            color: #5c5670;
            font-size: 11pt;
        }
        QLabel.title {
            font-size: 16pt;
            font-weight: bold;
            color: #4a3f59;
            padding: 10px;
        }
        QLabel.success {
            color: #4a6b55;
            font-weight: bold;
        }
        QLabel.warning {
            color: #8b7355;
            font-weight: bold;
        }
        QLabel.error {
            color: #9b6b6b;
            font-weight: bold;
        }
    """,
}
