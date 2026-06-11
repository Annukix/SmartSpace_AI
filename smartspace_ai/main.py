import csv
import os
import string
from pathlib import Path

from PySide6.QtCore import QThread, Signal
from PySide6.QtWidgets import *

import download_model

try:
    from send2trash import send2trash
except Exception:
    send2trash = None

from .scanner import scan_path, ScanResult
from .organizer import organize_folder
from .utils import human_size, is_protected_path
from .ai_engine import ai_available, summarize_scan, get_ai_response


class ScanWorker(QThread):
    finished_scan = Signal(object)
    failed = Signal(str)

    def __init__(self, root):
        super().__init__()
        self.root = root

    def run(self):
        try:
            self.finished_scan.emit(scan_path(self.root))
        except Exception as exc:
            self.failed.emit(str(exc))


class DownloadAIWorker(QThread):
    progress = Signal(int, str)
    finished = Signal(bool, str)

    def run(self):
        try:
            self.progress.emit(0, "Starting download...")

            try:
                def callback(p, s):
                    self.progress.emit(p, s)

                success = download_model.main(progress_callback=callback)
            except TypeError:
                self.progress.emit(10, "Downloading (no progress bar available)...")
                success = download_model.main()

            if success or ai_available():
                self.finished.emit(True, "AI model installed successfully!")
            else:
                self.finished.emit(False, "Download completed but AI model was not found.")
        except Exception as e:
            self.finished.emit(False, f"Installation error: {str(e)}")


class SmartSpaceWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SmartSpace AI")
        self.resize(1100, 720)
        self.result = None
        self.worker = None
        self.download_worker = None

        root = QWidget()
        self.setCentralWidget(root)
        layout = QVBoxLayout(root)

        top = QHBoxLayout()
        self.path_box = QComboBox()
        self.path_box.setEditable(True)
        self.populate_drives()
        browse_btn = QPushButton("Select Folder")
        browse_btn.clicked.connect(self.select_folder)
        scan_btn = QPushButton("Scan")
        scan_btn.clicked.connect(self.start_scan)
        self.status = QLabel("Ready")
        top.addWidget(QLabel("Target:"))
        top.addWidget(self.path_box, 1)
        top.addWidget(browse_btn)
        top.addWidget(scan_btn)
        layout.addLayout(top)

        self.progress = QProgressBar()
        self.progress.setRange(0, 1)
        self.progress.setValue(0)
        layout.addWidget(self.progress)
        layout.addWidget(self.status)

        self.tabs = QTabWidget()
        layout.addWidget(self.tabs, 1)

        self.dashboard = QTextEdit()
        self.dashboard.setReadOnly(True)
        self.tabs.addTab(self.dashboard, "Dashboard")

        self.large_table = self.make_table(["Size", "Path"])
        self.tabs.addTab(self.large_table, "Large Files")

        duplicate_tab = QWidget()
        dl = QVBoxLayout(duplicate_tab)
        self.dup_table = self.make_table(["Recoverable", "Duplicate Group"])
        dl.addWidget(self.dup_table, 1)
        dup_buttons = QHBoxLayout()
        delete_selected_dup_btn = QPushButton("Move Selected Duplicate Groups to Recycle Bin")
        delete_selected_dup_btn.clicked.connect(self.trash_selected_duplicates)
        delete_all_dup_btn = QPushButton("Move All Duplicate Copies to Recycle Bin")
        delete_all_dup_btn.clicked.connect(self.trash_all_duplicates)
        dup_buttons.addWidget(delete_selected_dup_btn)
        dup_buttons.addWidget(delete_all_dup_btn)
        dl.addLayout(dup_buttons)
        self.tabs.addTab(duplicate_tab, "Duplicates")

        self.temp_table = self.make_table(["Size", "Path"])
        self.tabs.addTab(self.temp_table, "Temporary Files")

        self.empty_table = self.make_table(["Path"])
        self.tabs.addTab(self.empty_table, "Empty Folders")

        cleanup_tab = QWidget()
        cl = QVBoxLayout(cleanup_tab)
        self.cleanup_info = QTextEdit()
        self.cleanup_info.setReadOnly(True)
        cl.addWidget(self.cleanup_info)
        row = QHBoxLayout()
        export_btn = QPushButton("Export Report CSV")
        export_btn.clicked.connect(self.export_report)
        organize_btn = QPushButton("Organize Selected Folder")
        organize_btn.clicked.connect(self.organize_current)
        trash_temp_btn = QPushButton("Move Temp Files to Recycle Bin")
        trash_temp_btn.clicked.connect(self.trash_temp_files)
        trash_dups_btn = QPushButton("Move Duplicate Copies to Recycle Bin")
        trash_dups_btn.clicked.connect(self.trash_all_duplicates)
        row.addWidget(export_btn)
        row.addWidget(organize_btn)
        row.addWidget(trash_temp_btn)
        row.addWidget(trash_dups_btn)
        cl.addLayout(row)
        self.tabs.addTab(cleanup_tab, "Cleanup Center")

        ai_tab = QWidget()
        al = QVBoxLayout(ai_tab)
        self.ai_output = QTextEdit()
        self.ai_output.setReadOnly(True)
        self.ai_input = QLineEdit()
        self.ai_input.setPlaceholderText("Ask: How can I free up space safely?")
        ask_btn = QPushButton("Ask Local AI")
        ask_btn.clicked.connect(self.ask_ai)
        self.ai_install_btn = QPushButton("Install AI Features")
        self.ai_install_btn.clicked.connect(self.start_ai_download)
        self.ai_install_btn.setVisible(False)
        self.ai_progress = QProgressBar()
        self.ai_progress.setVisible(False)
        self.ai_progress.setRange(0, 100)
        self.ai_progress.setTextVisible(True)
        al.addWidget(QLabel("Local AI Assistant"))
        al.addWidget(self.ai_output, 1)
        airow = QHBoxLayout()
        airow.addWidget(self.ai_input, 1)
        airow.addWidget(ask_btn)
        al.addLayout(airow)
        al.addWidget(self.ai_install_btn)
        al.addWidget(self.ai_progress)
        self.tabs.addTab(ai_tab, "AI Assistant")

        self.update_ai_banner()

    def start_ai_download(self):
        self.ai_install_btn.setEnabled(False)
        self.ai_progress.setVisible(True)
        self.ai_progress.setValue(0)
        self.ai_output.setPlainText("Starting AI download...")

        self.download_worker = DownloadAIWorker()
        self.download_worker.progress.connect(self.on_download_progress)
        self.download_worker.finished.connect(self.on_download_finished)
        self.download_worker.start()

    def on_download_progress(self, percent: int, status: str):
        self.ai_progress.setValue(percent)
        self.ai_output.setPlainText(f"Downloading...\n{status}\n{percent}%")

    def on_download_finished(self, success: bool, message: str):
        self.ai_progress.setVisible(False)
        self.ai_install_btn.setEnabled(True)

        if success:
            self.ai_install_btn.setVisible(False)
            self.ai_output.setPlainText(message + "\n\nAI is now ready! You can ask questions.")
        else:
            self.ai_output.setPlainText(message)

        self.update_ai_banner()

    def update_ai_banner(self):
        ai_installed = ai_available()

        if hasattr(self, 'ai_install_btn'):
            self.ai_install_btn.setVisible(not ai_installed)

        if hasattr(self, 'ai_output'):
            if not ai_installed:
                self.ai_output.setPlainText(
                    "AI model not installed.\n\n"
                    "Click the button below to install it."
                )
            else:
                self.ai_output.setPlainText(
                    "✅ Local AI Assistant is ready!\n\nAsk anything about disk cleanup."
                )

    def populate_drives(self):
        if os.name == "nt":
            for letter in string.ascii_uppercase:
                drive = f"{letter}:\\"
                if os.path.exists(drive):
                    self.path_box.addItem(drive)
        else:
            self.path_box.addItem(str(Path.home()))

    def make_table(self, headers):
        table = QTableWidget(0, len(headers))
        table.setHorizontalHeaderLabels(headers)
        table.horizontalHeader().setStretchLastSection(True)
        table.setSelectionBehavior(QTableWidget.SelectRows)
        return table

    def select_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select folder or drive")
        if folder:
            self.path_box.setEditText(folder)

    def start_scan(self):
        root = self.path_box.currentText().strip()
        if not root or not os.path.exists(root):
            QMessageBox.warning(self, "Invalid target", "Please select a valid folder or drive.")
            return
        self.status.setText("Scanning...")
        self.progress.setRange(0, 0)
        self.worker = ScanWorker(root)
        self.worker.finished_scan.connect(self.on_scan_done)
        self.worker.failed.connect(self.on_scan_failed)
        self.worker.start()

    def on_scan_failed(self, msg):
        self.progress.setRange(0, 1)
        self.progress.setValue(0)
        self.status.setText("Scan failed")
        QMessageBox.critical(self, "Scan failed", msg)

    def on_scan_done(self, result: ScanResult):
        self.result = result
        self.progress.setRange(0, 1)
        self.progress.setValue(1)
        self.status.setText("Scan complete")
        self.render_result()

    def render_result(self):
        r = self.result
        duplicate_recoverable = sum(sum(x.size for x in group[1:]) for group in r.duplicates)
        temp_size = sum(x.size for x in r.temp_files)
        score = 100
        if duplicate_recoverable > 2 * 1024**3: score -= 15
        if temp_size > 1 * 1024**3: score -= 10
        if len(r.empty_folders) > 100: score -= 5
        score = max(40, score)

        self.dashboard.setPlainText(
            f"SmartSpace AI Dashboard\n\n"
            f"Target: {r.root}\n"
            f"System Health Score: {score}/100\n\n"
            f"Files indexed: {r.file_count}\n"
            f"Folders indexed: {r.folder_count}\n"
            f"Total indexed size: {human_size(r.total_size)}\n\n"
            f"Duplicate groups: {len(r.duplicates)}\n"
            f"Potential duplicate recovery: {human_size(duplicate_recoverable)}\n"
            f"Temporary files: {len(r.temp_files)} ({human_size(temp_size)})\n"
            f"Empty folders: {len(r.empty_folders)}\n\n"
            f"Safety note: SmartSpace AI never deletes files automatically."
        )

        self.fill_file_table(self.large_table, r.largest_files)
        self.fill_file_table(self.temp_table, r.temp_files)

        self.dup_table.setRowCount(0)
        for group in r.duplicates:
            recoverable = sum(x.size for x in group[1:])
            paths = "\n".join(x.path for x in group)
            row = self.dup_table.rowCount()
            self.dup_table.insertRow(row)
            self.dup_table.setItem(row, 0, QTableWidgetItem(human_size(recoverable)))
            self.dup_table.setItem(row, 1, QTableWidgetItem(paths))

        self.empty_table.setRowCount(0)
        for path in r.empty_folders:
            row = self.empty_table.rowCount()
            self.empty_table.insertRow(row)
            self.empty_table.setItem(row, 0, QTableWidgetItem(path))

        self.cleanup_info.setPlainText(
            f"Cleanup Preview\n\n"
            f"Duplicates recoverable: {human_size(duplicate_recoverable)}\n"
            f"Temporary files recoverable: {human_size(temp_size)}\n"
            f"Empty folders found: {len(r.empty_folders)}\n\n"
            f"Recommended safe actions:\n"
            f"1. Review duplicate groups\n"
            f"2. Move temporary files to Recycle Bin\n"
            f"3. Organize your folders"
        )
        self.update_ai_banner()

    def fill_file_table(self, table, items):
        table.setRowCount(0)
        for item in items:
            row = table.rowCount()
            table.insertRow(row)
            table.setItem(row, 0, QTableWidgetItem(human_size(item.size)))
            table.setItem(row, 1, QTableWidgetItem(item.path))

    def ask_ai(self):
        question = self.ai_input.text().strip()
        if not question:
            return
        context = summarize_scan(self.result) if self.result else "No scan has been run yet."
        self.ai_output.setPlainText("Thinking locally...")
        QApplication.processEvents()
        answer = get_ai_response(question, context)
        self.ai_output.setPlainText(answer)

    def export_report(self):
        if not self.result:
            QMessageBox.information(self, "No scan", "Run a scan first.")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export report", "smartspace_report.csv", "CSV Files (*.csv)")
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["Type", "Size", "Path"])
            for item in self.result.largest_files:
                w.writerow(["large", item.size, item.path])
            for item in self.result.temp_files:
                w.writerow(["temp", item.size, item.path])
            for p in self.result.empty_folders:
                w.writerow(["empty_folder", "", p])
        QMessageBox.information(self, "Exported", f"Report saved to:\n{path}")

    def organize_current(self):
        folder = self.path_box.currentText().strip()
        if not os.path.isdir(folder):
            QMessageBox.warning(self, "Invalid folder", "Select a folder first.")
            return
        reply = QMessageBox.question(self, "Organize folder", f"Organize files in:\n{folder}?")
        if reply != QMessageBox.Yes:
            return
        moved = organize_folder(folder)
        QMessageBox.information(self, "Done", f"Moved {moved} files.")

    def _duplicate_items_to_trash(self, selected_only=False):
        if not self.result:
            return []
        groups = self.result.duplicates
        if selected_only:
            selected_rows = sorted({idx.row() for idx in self.dup_table.selectedIndexes()})
            if not selected_rows:
                return []
            groups = [groups[i] for i in selected_rows if 0 <= i < len(groups)]

        to_trash = []
        for group in groups:
            existing = [item for item in group if os.path.exists(item.path) and not is_protected_path(item.path)]
            if len(existing) <= 1:
                continue
            to_trash.extend(existing[1:])
        return to_trash

    def trash_selected_duplicates(self):
        self._trash_duplicates(selected_only=True)

    def trash_all_duplicates(self):
        self._trash_duplicates(selected_only=False)

    def _trash_duplicates(self, selected_only=False):
        if not self.result:
            QMessageBox.information(self, "No scan", "Run a scan first.")
            return
        if send2trash is None:
            QMessageBox.warning(self, "Missing dependency", "send2trash is not available.")
            return

        items = self._duplicate_items_to_trash(selected_only=selected_only)
        if not items:
            QMessageBox.information(self, "No duplicates", "No duplicate copies found.")
            return

        recoverable = sum(item.size for item in items)
        scope = "selected" if selected_only else "all"
        reply = QMessageBox.question(self, "Confirm", f"Move extra duplicates to Recycle Bin?\n{len(items)} files (~{human_size(recoverable)})")
        if reply != QMessageBox.Yes:
            return

        count = 0
        for item in items:
            try:
                if os.path.exists(item.path):
                    send2trash(item.path)
                    count += 1
            except Exception:
                pass
        QMessageBox.information(self, "Done", f"Moved {count} files to Recycle Bin.")

    def trash_temp_files(self):
        if not self.result:
            QMessageBox.information(self, "No scan", "Run a scan first.")
            return
        if send2trash is None:
            QMessageBox.warning(self, "Missing dependency", "send2trash is not available.")
            return
        reply = QMessageBox.question(self, "Confirm", "Move temporary files to Recycle Bin?")
        if reply != QMessageBox.Yes:
            return
        count = 0
        for item in self.result.temp_files:
            try:
                if os.path.exists(item.path):
                    send2trash(item.path)
                    count += 1
            except Exception:
                pass
        QMessageBox.information(self, "Done", f"Moved {count} temporary files.")


def main():
    app = QApplication([])
    w = SmartSpaceWindow()
    w.show()
    app.exec()


if __name__ == "__main__":
    main()