import tkinter as tk
from ui import VoiceRecorderUI
import fonksiyon
if __name__ == "__main__":
    root = tk.Tk()
    app = VoiceRecorderUI(root)
    fonksiyon.update_file_list(app.file_listbox, app.current_category, app.search_entry)
    root.mainloop()
    