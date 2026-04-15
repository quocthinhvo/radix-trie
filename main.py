import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QFormLayout, QLineEdit, QPushButton, QTextEdit, QTreeWidget,
    QTreeWidgetItem, QLabel, QMessageBox
)
from PyQt6.QtCore import Qt
from radix_trie import RadixTrie

class DictionaryApp(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("English Dictionary - Radix Trie")
        self.resize(900, 600)

        # Initialize the Radix Trie internal data structure
        self.trie = RadixTrie()

        # Build the User Interface
        self.init_ui()

    def init_ui(self):
        # Central widget and main horizontal layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)

        # Left Panel (Controls and Logs)
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)

        # Form for Word and Meaning inputs
        form_layout = QFormLayout()
        self.word_input = QLineEdit()
        self.word_input.setPlaceholderText("Enter word...")
        self.meaning_input = QLineEdit()
        self.meaning_input.setPlaceholderText("Enter meaning...")
        
        form_layout.addRow("Word:", self.word_input)
        form_layout.addRow("Meaning:", self.meaning_input)
        left_layout.addLayout(form_layout)

        # Buttons Layout
        buttons_layout = QHBoxLayout()
        self.btn_add = QPushButton("Add")
        self.btn_search = QPushButton("Search")
        self.btn_delete = QPushButton("Delete")

        buttons_layout.addWidget(self.btn_add)
        buttons_layout.addWidget(self.btn_search)
        buttons_layout.addWidget(self.btn_delete)
        left_layout.addLayout(buttons_layout)

        # Logs Text Area
        log_label = QLabel("Operation Logs:")
        left_layout.addWidget(log_label)
        
        self.log_area = QTextEdit()
        self.log_area.setReadOnly(True)
        left_layout.addWidget(self.log_area)

        # Add left panel to main layout
        main_layout.addWidget(left_panel, stretch=1)

        # Right Panel (Radix Trie Visualization)
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        tree_label = QLabel("Radix Trie Structure:")
        right_layout.addWidget(tree_label)

        self.tree_widget = QTreeWidget()
        self.tree_widget.setHeaderLabel("Prefix Paths")
        right_layout.addWidget(self.tree_widget)

        # Add right panel to main layout
        main_layout.addWidget(right_panel, stretch=1)

        # Connect button signals to slots
        self.btn_add.clicked.connect(self.on_add)
        self.btn_search.clicked.connect(self.on_search)
        self.btn_delete.clicked.connect(self.on_delete)

        # Draw the initial empty tree
        self.update_tree_view()

    def print_logs(self, logs):
        """Append a list of string logs to the text area."""
        for log in logs:
            self.log_area.append(log)
        self.log_area.append("-" * 40) # Separator

    def on_add(self):
        """Handler for adding a new word."""
        word = self.word_input.text().strip().lower()
        meaning = self.meaning_input.text().strip()

        if not word or not meaning:
            QMessageBox.warning(self, "Validation Error", "Please provide both a word and its meaning.")
            return

        logs = self.trie.insert(word, meaning)
        self.print_logs(logs)

        # Refresh the visualization
        self.update_tree_view()
        
        # Clear inputs after successful addition
        self.word_input.clear()
        self.meaning_input.clear()

    def on_search(self):
        """Handler for searching a word."""
        word = self.word_input.text().strip().lower()

        if not word:
            QMessageBox.warning(self, "Validation Error", "Please provide a word to search.")
            return

        meaning, logs = self.trie.search(word)
        self.print_logs(logs)

        if meaning:
            self.meaning_input.setText(meaning)
        else:
            self.meaning_input.clear()
            QMessageBox.information(self, "Result", f"Word '{word}' not found in the dictionary.")

    def on_delete(self):
        """Handler for deleting a word."""
        word = self.word_input.text().strip().lower()

        if not word:
            QMessageBox.warning(self, "Validation Error", "Please provide a word to delete.")
            return

        success, logs = self.trie.delete(word)
        self.print_logs(logs)
        
        if success:
            # Refresh the visualization since nodes might have merged or been pruned
            self.update_tree_view()
            self.word_input.clear()
            self.meaning_input.clear()
            QMessageBox.information(self, "Result", f"Word '{word}' deleted successfully.")
        else:
            QMessageBox.warning(self, "Result", f"Word '{word}' could not be deleted (not found).")

    def update_tree_view(self):
        """
        Recursively traverse the Radix Trie and populate the QTreeWidget
        to visualize the state of the data structure.
        """
        self.tree_widget.clear()

        # Create virtual root for better visualization context
        root_item = QTreeWidgetItem(self.tree_widget)
        root_item.setText(0, "[ ROOT ]")
        
        def add_nodes(parent_item, radix_node):
            # Sort the children keys alphabetically for consistent viewing
            for char_key in sorted(radix_node.children.keys()):
                child_node = radix_node.children[char_key]
                item = QTreeWidgetItem(parent_item)
                
                # The text reflects the edge prefix
                display_text = child_node.prefix
                
                if child_node.is_word:
                    # Append meaning if it marks the end of a word
                    display_text += f" -> ( {child_node.meaning} )"
                    # Make it bold to stand out as a complete word
                    font = item.font(0)
                    font.setBold(True)
                    item.setFont(0, font)

                item.setText(0, display_text)
                
                # Recursively add deeper nodes
                add_nodes(item, child_node)

        # Start traversal from the trie's root node
        add_nodes(root_item, self.trie.root)
        
        # Expand all nodes to immediately show changes
        self.tree_widget.expandAll()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Ensure standard Windows styling is used natively by PyQT
    app.setStyle("windowsvista") # Modern default windows style
    
    window = DictionaryApp()
    window.show()
    sys.exit(app.exec())
