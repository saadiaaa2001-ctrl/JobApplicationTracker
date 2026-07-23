import sys
from PyQt5.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QLineEdit,
    QTextEdit,
    QPushButton,
    QComboBox,
    QDateEdit,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QMessageBox,
    QHeaderView,
    QAbstractItemView,
    QFileDialog
)
from openpyxl import Workbook
from PyQt5.QtCore import QDate
from PyQt5.QtGui import QIcon
from database import (
    create_database,
    add_job,
    get_all_jobs,
    update_job,
    delete_job_db,
    get_dashboard_stats
)

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

class JobApplicationTracker(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Job Application Tracker")
        self.setWindowIcon(QIcon("icon.png"))
        self.resize(900, 600)
        self.selected_job_id = None
        self.create_ui()
        self.load_jobs()
        self.update_dashboard()
        

    def create_ui(self):
        #Dashboard
        self.applications_label = QLabel("Applications : 0")
        self.applied_label = QLabel("Applied : 0")
        self.interviews_label = QLabel("Interviews : 0")
        self.offers_label = QLabel("Offers : 0")
        self.rejected_label = QLabel("Rejected : 0")

        # Labels
        company_label = QLabel("Company")
        position_label = QLabel("Position")
        status_label = QLabel("Status")
        date_label = QLabel("Date")
        notes_label = QLabel("Notes")

        # Inputs
        self.company_input = QLineEdit()
        self.position_input = QLineEdit()

        self.status_input = QComboBox()
        self.status_input.addItems([
            "Applied",
            "Interview",
            "Offer",
            "Rejected"
        ])
        

        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDate(QDate.currentDate())

        self.notes_input = QLineEdit()

        # Button
        self.add_button = QPushButton("Add")
        self.add_button.clicked.connect(self.save_job)

        self.update_button = QPushButton("Update")
        self.update_button.clicked.connect(self.update_job)
        
        self.delete_button = QPushButton("Delete")
        self.delete_button.clicked.connect(self.delete_job)

        self.export_button = QPushButton("Export Excel")
        self.export_button.clicked.connect(self.export_to_excel)
 
        buttons_layout = QHBoxLayout()

        buttons_layout.addWidget(self.add_button)
        buttons_layout.addWidget(self.update_button)
        buttons_layout.addWidget(self.delete_button)
        buttons_layout.addWidget(self.export_button)
        
        # Table
        self.table = QTableWidget()
        self.table.verticalHeader().hide()
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "ID",
            "Company",
            "Position",
            "Status",
            "Date",
            "Notes"
        ])
        self.table.setColumnHidden(0, True)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.cellClicked.connect(self.select_job)
        
        # Pie Chart
        self.figure = Figure(figsize=(5, 3))
        self.canvas = FigureCanvas(self.figure)

      

        # Form Layout
        form_layout = QGridLayout()

        form_layout.addWidget(company_label, 0, 0)
        form_layout.addWidget(self.company_input, 0, 1)

        form_layout.addWidget(position_label, 1, 0)
        form_layout.addWidget(self.position_input, 1, 1)

        form_layout.addWidget(status_label, 2, 0)
        form_layout.addWidget(self.status_input, 2, 1)

        form_layout.addWidget(date_label, 3, 0)
        form_layout.addWidget(self.date_input, 3, 1)

        form_layout.addWidget(notes_label, 4, 0)
        form_layout.addWidget(self.notes_input, 4, 1)

        form_layout.addLayout(buttons_layout, 5, 1)

        dashboard_layout = QHBoxLayout()

        dashboard_layout.addWidget(self.applications_label)
        dashboard_layout.addWidget(self.applied_label)
        dashboard_layout.addWidget(self.interviews_label)
        dashboard_layout.addWidget(self.offers_label)
        dashboard_layout.addWidget(self.rejected_label)
       
        main_layout = QVBoxLayout()
        main_layout.addLayout(dashboard_layout)
        main_layout.addLayout(form_layout)
        main_layout.addWidget(self.table)

        
        chart_title = QLabel("📊 Applications by Status")
        chart_title.setStyleSheet("""
        font-size:16px;
        font-weight:bold;
        color:#224c9a;
        padding:8px;
        """)

        main_layout.addWidget(chart_title)
        main_layout.addWidget(self.canvas)
        self.setLayout(main_layout)
        self.setLayout(main_layout)
    def save_job(self):

        company = self.company_input.text()
        position = self.position_input.text()
        status = self.status_input.currentText()
        date = self.date_input.date().toString("yyyy-MM-dd")
        notes = self.notes_input.text()

        if company == "" or position == "":
            print("Company and Position are required.")
            return

        add_job(company, position, status, date, notes)

        print("Job saved successfully!")
        self.load_jobs()
        self.update_dashboard()
        self.update_chart()

        self.company_input.clear()
        self.position_input.clear()
        self.notes_input.clear()
    def load_jobs(self):
        jobs = get_all_jobs()
        self.table.setRowCount(len(jobs))
        for row, job in enumerate(jobs):

            for column, value in enumerate(job):

                self.table.setItem(
                    row,
                    column,
                    QTableWidgetItem(str(value))
                )
        self.update_chart()        
    def select_job(self, row, column):

        self.selected_job_id = int(self.table.item(row, 0).text())
        self.company_input.setText(self.table.item(row, 1).text())
        self.position_input.setText(self.table.item(row, 2).text())
        self.status_input.setCurrentText(self.table.item(row, 3).text())
        self.notes_input.setText(self.table.item(row, 5).text())
    def update_job(self):

        if self.selected_job_id is None:
            print("Please select a job.")
            return
        company = self.company_input.text()
        position = self.position_input.text()
        status = self.status_input.currentText()
        date = self.date_input.date().toString("yyyy-MM-dd")
        notes = self.notes_input.text()
        update_job(
            self.selected_job_id,
            company,
            position,
            status,
            date,
            notes
        )
        self.load_jobs()
        self.update_dashboard()
        self.update_chart()
        print("Job updated successfully!")
    def delete_job(self):

        if self.selected_job_id is None:
            QMessageBox.warning(
                self,
                "Warning",
                "Please select a job first."
            )
            return

        reply = QMessageBox.question(
            self,
            "Delete Job",
            "Are you sure you want to delete this application?",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:

            delete_job_db(self.selected_job_id)

            self.selected_job_id = None

            self.load_jobs()
            self.update_dashboard()
            self.update_chart()

            self.company_input.clear()
            self.position_input.clear()
            self.notes_input.clear()

            QMessageBox.information(
                self,
                "Success",
                "Application deleted successfully."
            )
    def update_dashboard(self):
        stats = get_dashboard_stats()

        self.applications_label.setText(
            f"Applications : {stats['applications']}"
        )

        self.applied_label.setText(
            f"Applied : {stats['applied']}"
        )

        self.interviews_label.setText(
            f"Interviews : {stats['interviews']}"
        )

        self.offers_label.setText(
            f"Offers : {stats['offers']}"
        )

        self.rejected_label.setText(
            f"Rejected : {stats['rejected']}"
        )
    def export_to_excel(self):

        file_name, _ = QFileDialog.getSaveFileName(
            self,
            "Export to Excel",
            "",
            "Excel Files (*.xlsx)"
        )
        if not file_name:
            return
        wb = Workbook()
        ws = wb.active
        ws.append([
            "Company",
            "Position",
            "Status",
            "Date",
            "Notes"
        ])

        for row in range(self.table.rowCount()):
            row_data = []
            for col in range(1, self.table.columnCount()):  # Ignore la colonne ID
                item = self.table.item(row, col)
                if item:
                    row_data.append(item.text())
                else:
                    row_data.append("")

            ws.append(row_data)

        wb.save(file_name)

        QMessageBox.information(
            self,
            "Success",
            "Excel file exported successfully!"
        )
    def update_chart(self):

        self.figure.clear()
        ax = self.figure.add_subplot(111)
        applied = 0
        interview = 0
        offer = 0
        rejected = 0
        for row in range(self.table.rowCount()):
            item = self.table.item(row, 3)
            if item is None:
                continue
            status = item.text()
            if status == "Applied":
                applied += 1
            elif status == "Interview":
                interview += 1
            elif status == "Offer":
                offer += 1
            elif status == "Rejected":
                rejected += 1
        labels = ["Applied", "Interview", "Offer", "Rejected"]
        sizes = [applied, interview, offer, rejected]
        colors = ["#2F6BDB", "#F4A62A", "#34A853", "#EA4335"]

        # Si aucune donnée
        if sum(sizes) == 0:
            ax.text(
                0.5,
                0.5,
                "No applications available",
                ha="center",
                va="center",
                fontsize=14
            )
            ax.set_title("Applications by Status")
            self.canvas.draw()
            return

        ax.pie(
            sizes,
            labels=labels,
            colors=colors,
            autopct="%1.1f%%",
            startangle=90
        )

        ax.set_title("Applications by Status")

        self.canvas.draw()
app = QApplication(sys.argv)
create_database()
with open("style.qss", "r") as file:
    app.setStyleSheet(file.read())
window = JobApplicationTracker()
window.show()
sys.exit(app.exec_())


