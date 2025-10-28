import tkinter as tk
from tkinter import ttk
from djpretur import djpreturtab
from fakturpk import fakturpktab

root = tk.Tk()
root.title("Aplikasi Efaktur DJP")
root.geometry("1200x800")

notebook = ttk.Notebook(root)
notebook.pack(fill='both', expand=True)

#Tab 1
tab1 = ttk.Frame(notebook)
notebook.add(tab1, text="DJP Retur")
djpreturtab(tab1)

#tab 2
tab2 = ttk.Frame(notebook)
notebook.add(tab2, text="Faktur PK")
fakturpktab(tab2)

root.mainloop()