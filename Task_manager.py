# Nama  : Lutfi Alfarizi
# NIM   : F1D02310121
# Kelas : C

import sys, json, os
from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *

FILE_NAME = "tasks.json"

class TaskDialog(QDialog):
    def __init__(self, parent=None, data=None):
        super().__init__(parent)
        self.setWindowTitle("Task Form")

        self.init_ui()
        self.load_data(data)

    def init_ui(self):
        layout = QFormLayout()

        self.title = QLineEdit()

        self.priority = QComboBox()
        self.priority.addItems(["High", "Medium", "Low"])

        self.status = QComboBox()
        self.status.addItems(["Todo", "In Progress", "Done"])

        self.date = QDateEdit()
        self.date.setCalendarPopup(True)
        self.date.setDate(QDate.currentDate())

        layout.addRow("Judul:", self.title)
        layout.addRow("Prioritas:", self.priority)
        layout.addRow("Status:", self.status)
        layout.addRow("Due Date:", self.date)

        btn = QPushButton("Save")
        btn.clicked.connect(self.accept)
        layout.addWidget(btn)

        self.setLayout(layout)

    def load_data(self, data):
        if not data:
            return

        self.title.setText(data.get("title", ""))
        self.priority.setCurrentText(data.get("priority", "Medium"))
        self.status.setCurrentText(data.get("status", "Todo"))

        date = QDate.fromString(data.get("date", ""), "yyyy-MM-dd")
        if date.isValid():
            self.date.setDate(date)

    def get_data(self):
        return {
            "title": self.title.text(),
            "priority": self.priority.currentText(),
            "status": self.status.currentText(),
            "date": self.date.date().toString("yyyy-MM-dd")
        }

class TaskManager(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Task Manager")
        self.resize(800, 500)

        self.tasks = []
        self.loadData()

        self.init_ui()
        self.load_table()

    def init_ui(self):
        main = QWidget()
        layout = QVBoxLayout()

        layout.addLayout(self.create_toolbar())
        layout.addWidget(self.create_table())

        main.setLayout(layout)
        self.setCentralWidget(main)

        self.status = QStatusBar()
        self.setStatusBar(self.status)

        self.theme()

    def create_toolbar(self):
        top = QHBoxLayout()

        self.add_btn = QPushButton("+ Add")
        self.add_btn.setObjectName("addBtn")
        self.edit_btn = QPushButton("✎ Edit")
        self.edit_btn.setObjectName("editBtn")
        self.del_btn = QPushButton("🗑 Delete")
        self.del_btn.setObjectName("delBtn")

        self.filter = QComboBox()
        self.filter.addItems(["Semua", "High", "Medium", "Low", "Todo", "In Progress", "Done"])

        self.search = QLineEdit()
        self.search.setPlaceholderText("🔍 Cari task...")

        self.add_btn.clicked.connect(self.add_task)
        self.edit_btn.clicked.connect(self.edit_task)
        self.del_btn.clicked.connect(self.delete_task)
        self.filter.currentTextChanged.connect(self.apply_filter)
        self.search.textChanged.connect(self.apply_filter)

        top.addWidget(self.add_btn)
        top.addWidget(self.edit_btn)
        top.addWidget(self.del_btn)
        top.addSpacing(20)
        top.addWidget(self.filter)
        top.addWidget(self.search)

        return top

    def create_table(self):
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["No", "Judul", "Prioritas", "Status", "Due Date"])

        self.table.horizontalHeader().setDefaultAlignment(Qt.AlignVCenter | Qt.AlignLeft)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionMode(QAbstractItemView.NoSelection)
        self.table.setFocusPolicy(Qt.NoFocus)

        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(False)

        return self.table

    def theme(self):
        self.setStyleSheet("""
        QMainWindow {
            background-color: #25233d;
            color: black;
        }
        QPushButton#addBtn {
            background-color: #4CAF50;
            border-radius: 8px;
            padding: 6px;
        }
        QPushButton#addBtn:hover {
            background-color: #81C784;
        }
        QPushButton#editBtn {
            background-color: #2196F3;
            border-radius: 8px;
            padding: 6px;
        }
        QPushButton#editBtn:hover {
            background-color: #64B5F6;
        }
        QPushButton#delBtn {
            background-color: #F44336;
            border-radius: 8px;
            padding: 6px;
        }
        QPushButton#delBtn:hover {
            background-color: #E57373;
        }
        QTableWidget {
            background-color: #171717;
            border: none;
        }
        QHeaderView::section {
            background-color: #1e1c31;
            padding: 5px;
            border: none;
        }
        QLineEdit, QComboBox, QDateEdit {
            background-color: #171717;
            border: 1px solid #444;
            border-radius: 6px;
            padding: 4px;
            color: white;
        }
        QStatusBar {
            background-color: #2a2a40;
        }
        """)

    def loadData(self):
        if os.path.exists(FILE_NAME):
            with open(FILE_NAME, "r") as f:
                self.tasks = json.load(f)

    def saveData(self):
        with open(FILE_NAME, "w") as f:
            json.dump(self.tasks, f, indent=4)

    def load_table(self, data=None):
        data = data if data is not None else self.tasks

        self.table.setRowCount(len(data))
        self.table.setShowGrid(False)

        for row, task in enumerate(data):
            self.insert_row(row, task)

        self.update_status()

    def insert_row(self, row, task):
        values = [
            str(row + 1),
            task["title"],
            task["priority"],
            task["status"],
            task["date"]
        ]

        color = self.get_priority_color(task["priority"])

        for col, value in enumerate(values):
            item = QTableWidgetItem(value)
            item.setBackground(color)
            item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
            self.table.setItem(row, col, item)

    def get_priority_color(self, priority):
        if priority == "High":
            return QColor(247, 90, 90, 160)
        elif priority == "Medium":
            return QColor(255, 214, 58, 160)
        return QColor(109, 225, 210, 160)

    def update_status(self):
        total = len(self.tasks)
        done = sum(t["status"] == "Done" for t in self.tasks)
        prog = sum(t["status"] == "In Progress" for t in self.tasks)
        todo = sum(t["status"] == "Todo" for t in self.tasks)

        self.status.showMessage(
            f" Total: {total} |  Done: {done} |  Progress: {prog} |  Todo: {todo}"
        )

    def add_task(self):
        dlg = TaskDialog(self)
        if dlg.exec():
            self.tasks.append(dlg.get_data())
            self.refresh()

    def edit_task(self):
        row = self.get_selected_row()
        if row is None:
            return

        dlg = TaskDialog(self, self.tasks[row])
        if dlg.exec():
            self.tasks[row] = dlg.get_data()
            self.refresh()

    def delete_task(self):
        row = self.get_selected_row()
        if row is None:
            return

        confirm = QMessageBox.question(self, "Konfirmasi", "Hapus task ini?")
        if confirm == QMessageBox.Yes:
            self.tasks.pop(row)
            self.refresh()

    def get_selected_row(self):
        row = self.table.currentRow()
        return row if row >= 0 else None

    def refresh(self):
        self.saveData()
        self.load_table()

    def apply_filter(self):
        keyword = self.search.text().lower()
        filt = self.filter.currentText()

        filtered = [
            t for t in self.tasks
            if keyword in t["title"].lower()
            and (filt == "Semua" or filt in t["priority"] or filt in t["status"])
        ]

        self.load_table(filtered)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = TaskManager()
    win.show()
    sys.exit(app.exec())