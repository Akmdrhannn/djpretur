import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import xml.etree.ElementTree as ET
import xml.dom.minidom as minidom
import re
from tkcalendar import DateEntry
from datetime import datetime

class djpreturtab:
    def __init__(self, parent):
        self.parent = parent
        self.rows_data = []

        self.build_ui()

    def build_ui(self):
        frame_header = ttk.LabelFrame(self.parent, text="Data Utama (Header)")
        frame_header.pack(fill="x", padx=10, pady=8)

                
        # ---------------------------
        # Mapping Bahasa Indonesia -> Tag XML
        # ---------------------------
        header_mapping = {
            "NPWP Pembeli": "TIN",
            "Nomor Faktur": "InvoiceNumber",
            "NPWP Penjual": "SellerTIN",
            "Tanggal Retur": "ReturnDate",
            "DPP Retur": "ReturnTaxBase",
            "DPP Lain Retur": "ReturnOtherTaxBase",
            "PPN Retur": "ReturnVAT",
            "PPnBM Retur": "ReturnSTLG"
        }

        row_mapping = {
            "Jenis Barang Jasa": "Type",
            "Nama Barang Jasa": "Name",
            "Kode Barang Jasa": "Code",
            "Jumlah Barang Jasa": "Quantity",
            "Satuan Ukur Barang Jasa": "Unit",
            "Harga Satuan": "UnitPrice",
            "Tarif PPnBM": "STLGRate",
            "Jumlah Barang Retur": "ReturnQuantity",
            "Diskon Retur": "ReturnDiscount",
            "DPP Retur": "ReturnTaxBase",
            "DPP Lain Retur": "ReturnOtherTaxBase",
            "Flag DPP Lain Retur": "ReturnOtherTaxBaseCheck",
            "PPN Retur": "ReturnVAT",
            "PPNBM Retur": "ReturnSTLG"
        }

        # Urutan output Rows sesuai format final
        row_output_order = [
            "Type",
            "Name",
            "Code",
            "Quantity",
            "Unit",
            "UnitPrice",
            "STLGRate",
            "ReturnQuantity",
            "ReturnDiscount",
            "ReturnTaxBase",
            "ReturnOtherTaxBase",
            "ReturnOtherTaxBaseCheck",
            "ReturnVAT",
            "ReturnSTLG"
        ]

        # Footer display (Indonesian) -> Tag XML
        footer_mapping = {
            "Total DPP Retur": "ReturnTaxBaseTotal",
            "Total DPP Lain Retur": "ReturnOtherTaxBaseTotal",
            "Total PPN Retur": "ReturnVATTotal",
            "Total PPnBM Retur": "ReturnSTLGTotal"
        }

        header_labels = list(header_mapping.keys())
        row_labels = list(row_mapping.keys())
        footer_labels = list(footer_mapping.keys())

        # Data untuk option list
        jenis_barang_jasa_options = [("A", "Barang"), ("B", "Jasa")]
        satuan_ukur_options = [
            ("UM.0003", "Kilogram"),
            ("UM.0004", "Gram"),
            ("UM.0005", "Karat"),
            ("UM.0001", "Metrik Ton"),
            ("UM.0002", "Wet Ton"),
            ("UM.0006", "Kiloliter"),
            ("UM.0007", "Liter"),
            ("UM.0008", "Barrel"),
            ("UM.0009", "MMBTU"),
            ("UM.0010", "Ampere"),
            ("UM.0011", "Sentimeter Kubik"),
            ("UM.0012", "Meter Persegi"),
            ("UM.0013", "Meter"),
            ("UM.0014", "Inches"),
            ("UM.0015", "Sentimeter"),
            ("UM.0016", "Yard"),
            ("UM.0017", "Lusin"),
            ("UM.0018", "Unit"),
            ("UM.0019", "Set"),
            ("UM.0020", "Lembar"),
            ("UM.0021", "Piece"),
            ("UM.0022", "Boks"),
            ("UM.0023", "Tahun"),
            ("UM.0024", "Bulan"),
            ("UM.0025", "Minggu"),
            ("UM.0026", "Hari"),
            ("UM.0027", "Jam"),
            ("UM.0028", "Menit"),
            ("UM.0029", "Persen"),
            ("UM.0030", "Kegiatan"),
            ("UM.0031", "Laporan"),
            ("UM.0032", "Bahan"),
            ("UM.0033", "Lainnya"),
        ]

        flag_dpp_lain_options = [("Yes", "Menggunakan DPP Lain"), ("No", "Tidak Menggunakan DPP Lain")]

        def parse_number(s):
            if s is None:
                return 0.0
            s = str(s).strip()
            if s == "":
                return 0.0
            s_clean = s.replace(",", "").replace(" ", "")
            if re.match(r'^-?\d+(\.\d+)?$', s_clean):
                try:
                    return float(s_clean)
                except:
                    return 0.0
            else:
                nums = re.findall(r'[-]?\d+(\.\d+)?', s)
                if nums:
                    try:
                        return float(nums[0])
                    except:
                        return 0.0
                return 0.0

        def fmt_number(n):
            try:
                f = float(n)
            except:
                return str(n)
            if abs(f - int(f)) < 1e-9:
                return str(int(round(f)))
            else:
                s = f"{f:.6f}".rstrip('0').rstrip('.')
                return s

        # self.parent = tk.Tk()
        # self.parent.title("XML Generator DJP Retur - Input Tax Invoice Return")
        # self.parent.geometry("1200x720")

        rows_data = []

        frame_header = ttk.LabelFrame(self.parent, text="Data Utama (Header)")
        frame_header.pack(fill="x", padx=10, pady=8)

        header_vars = {}
        for idx, label in enumerate(header_labels):
            # Special case for Tanggal Retur: DateEntry widget
            if label == "Tanggal Retur":
                var = tk.StringVar()
                header_vars[label] = var
                r = idx // 4
                c = (idx % 4) * 2
                ttk.Label(frame_header, text=label).grid(row=r, column=c, padx=6, pady=6, sticky="w")
                date_entry = DateEntry(frame_header, date_pattern='dd-MM-yyyy', textvariable=var)
                date_entry.grid(row=r, column=c+1, padx=6, pady=6, sticky="ew")
            else:
                var = tk.StringVar()
                header_vars[label] = var
                r = idx // 4
                c = (idx % 4) * 2
                ttk.Label(frame_header, text=label).grid(row=r, column=c, padx=6, pady=6, sticky="w")
                ttk.Entry(frame_header, textvariable=var).grid(row=r, column=c+1, padx=6, pady=6, sticky="ew")

        for col in range(8):
            frame_header.columnconfigure(col, weight=1)

        footer_frame = ttk.Frame(self.parent)
        footer_frame.pack(fill="x", padx=10, pady=(0,8))

        footer_vars = {}
        for i, label in enumerate(footer_labels):
            var = tk.StringVar(value="0")
            footer_vars[label] = var
            ttk.Label(footer_frame, text=label).grid(row=0, column=i*2, padx=6, pady=4, sticky="w")
            ttk.Entry(footer_frame, textvariable=var, state="readonly").grid(row=0, column=i*2+1, padx=6, pady=4, sticky="ew")

        for col in range(len(footer_labels)*2):
            footer_frame.columnconfigure(col, weight=1)

        frame_bottom = ttk.Frame(self.parent)
        frame_bottom.pack(fill="both", expand=True, padx=10, pady=6)

        frame_form_container = ttk.LabelFrame(frame_bottom, text="Tambah / Edit Baris (Rows)")
        frame_form_container.pack(side="left", fill="y", padx=6, pady=6)

        canvas_form = tk.Canvas(frame_form_container, width=360, height=420)
        vscroll_form = ttk.Scrollbar(frame_form_container, orient="vertical", command=canvas_form.yview)
        form_inner = ttk.Frame(canvas_form)

        form_inner.bind("<Configure>", lambda e: canvas_form.configure(scrollregion=canvas_form.bbox("all")))
        canvas_form.create_window((0,0), window=form_inner, anchor="nw")
        canvas_form.configure(yscrollcommand=vscroll_form.set)

        canvas_form.pack(side="left", fill="y", expand=False)
        vscroll_form.pack(side="right", fill="y")

        row_vars = {}

        # Function to create Combobox with (code + description) display but storing only code
        def create_combobox(parent, options, var, width=30):
            # options: list of tuples (code, desc)
            display_list = [f"{code} - {desc}" for code, desc in options]
            cb = ttk.Combobox(parent, values=display_list, state="readonly", width=width)
            cb.grid()
            # To select default (first option)
            cb.current(0)
            # When selection changes, update var with code only
            def on_select(event):
                sel = cb.get()
                code = sel.split(" - ")[0]
                var.set(code)
            cb.bind("<<ComboboxSelected>>", on_select)
            # Initialize var with first code
            var.set(options[0][0])
            return cb

        for i, label in enumerate(row_labels):
            ttk.Label(form_inner, text=label).grid(row=i, column=0, padx=6, pady=6, sticky="w")
            var = tk.StringVar()
            row_vars[label] = var

            # For Jenis Barang Jasa: combobox A/B
            if label == "Jenis Barang Jasa":
                cb = ttk.Combobox(form_inner, values=[f"{c} - {d}" for c,d in jenis_barang_jasa_options], state="readonly", width=30)
                cb.grid(row=i, column=1, padx=6, pady=6, sticky="w")
                cb.current(0)
                # set var to code when selected
                def on_select_jenis(event, var=var, cb=cb):
                    sel = cb.get()
                    code = sel.split(" - ")[0]
                    var.set(code)
                cb.bind("<<ComboboxSelected>>", on_select_jenis)
                var.set(jenis_barang_jasa_options[0][0])

            # For Satuan Ukur Barang Jasa: combobox with UM code + description
            elif label == "Satuan Ukur Barang Jasa":
                cb = ttk.Combobox(form_inner, values=[f"{c} - {d}" for c,d in satuan_ukur_options], state="readonly", width=30)
                cb.grid(row=i, column=1, padx=6, pady=6, sticky="w")
                cb.current(0)
                def on_select_satuan(event, var=var, cb=cb):
                    sel = cb.get()
                    code = sel.split(" - ")[0]
                    var.set(code)
                cb.bind("<<ComboboxSelected>>", on_select_satuan)
                var.set(satuan_ukur_options[0][0])

            # For Flag DPP Lain Retur: combobox Yes / No
            elif label == "Flag DPP Lain Retur":
                cb = ttk.Combobox(form_inner, values=[f"{c} - {d}" for c,d in flag_dpp_lain_options], state="readonly", width=30)
                cb.grid(row=i, column=1, padx=6, pady=6, sticky="w")
                cb.current(1)  # Default No
                def on_select_flag(event, var=var, cb=cb):
                    sel = cb.get()
                    code = sel.split(" - ")[0]
                    var.set(code)
                cb.bind("<<ComboboxSelected>>", on_select_flag)
                var.set(flag_dpp_lain_options[1][0])  # default No

            else:
                ttk.Entry(form_inner, textvariable=var, width=30).grid(row=i, column=1, padx=6, pady=6, sticky="w")

        btn_row_frame = ttk.Frame(form_inner)
        btn_row_frame.grid(row=len(row_labels), column=0, columnspan=2, pady=10)

        def add_or_update_row():
            row_dict = {}
            all_empty = True
            for disp_label, tag in row_mapping.items():
                val = row_vars[disp_label].get().strip()
                if val != "":
                    all_empty = False
                # For flag, normalize to "true"/"false"
                if tag == "ReturnOtherTaxBaseCheck":
                    if val == "":
                        val = "false"
                    else:
                        vlow = val.strip().lower()
                        if vlow in ("true","1","ya","yes","y","t","yes"):
                            val = "true"
                        else:
                            val = "false"
                row_dict[tag] = val
            if all_empty:
                messagebox.showwarning("Peringatan", "Form baris kosong. Isi minimal satu field.")
                return
            rows_data.append(row_dict)
            refresh_preview()
            clear_row_form()

        def clear_row_form():
            for v in row_vars.values():
                v.set("")
            # reset combobox defaults
            # Jenis Barang Jasa
            row_vars["Jenis Barang Jasa"].set(jenis_barang_jasa_options[0][0])
            # Satuan Ukur
            row_vars["Satuan Ukur Barang Jasa"].set(satuan_ukur_options[0][0])
            # Flag DPP Lain Retur
            row_vars["Flag DPP Lain Retur"].set(flag_dpp_lain_options[1][0])  # No

        ttk.Button(btn_row_frame, text="Tambah Baris", command=add_or_update_row).pack(side="left", padx=6)
        ttk.Button(btn_row_frame, text="Kosongkan Form", command=clear_row_form).pack(side="left", padx=6)

        frame_preview = ttk.LabelFrame(frame_bottom, text="Preview Baris (Klik untuk pilih)")
        frame_preview.pack(side="left", fill="both", expand=True, padx=6, pady=6)

        tree_frame = ttk.Frame(frame_preview)
        tree_frame.pack(fill="both", expand=True)

        scroll_y = ttk.Scrollbar(tree_frame, orient="vertical")
        scroll_x = ttk.Scrollbar(tree_frame, orient="horizontal")

        tree_preview = ttk.Treeview(
            tree_frame,
            columns=row_labels,
            show="headings",
            yscrollcommand=scroll_y.set,
            xscrollcommand=scroll_x.set
        )
        scroll_y.config(command=tree_preview.yview)
        scroll_x.config(command=tree_preview.xview)

        scroll_y.pack(side="right", fill="y")
        scroll_x.pack(side="bottom", fill="x")
        tree_preview.pack(fill="both", expand=True)

        for lbl in row_labels:
            tree_preview.heading(lbl, text=lbl, anchor="w")
            tree_preview.column(lbl, width=140, anchor="w")

        btn_preview_frame = ttk.Frame(frame_preview)
        btn_preview_frame.pack(fill="x", pady=6)

        def on_edit_selected():
            sel = tree_preview.selection()
            if not sel:
                messagebox.showwarning("Peringatan", "Pilih baris pada preview untuk diedit.")
                return
            idx = tree_preview.index(sel[0])
            data = rows_data.pop(idx)
            for disp_label, tag in row_mapping.items():
                row_vars[disp_label].set(data.get(tag, ""))
            refresh_preview()

        def on_delete_selected():
            sel = tree_preview.selection()
            if not sel:
                messagebox.showwarning("Peringatan", "Pilih baris pada preview untuk dihapus.")
                return
            idx = tree_preview.index(sel[0])
            if messagebox.askyesno("Konfirmasi", "Hapus baris terpilih?"):
                rows_data.pop(idx)
                refresh_preview()

        ttk.Button(btn_preview_frame, text="Edit Baris", command=on_edit_selected).pack(side="left", padx=6)
        ttk.Button(btn_preview_frame, text="Hapus Baris", command=on_delete_selected).pack(side="left", padx=6)

        def refresh_preview():
            # Clear tree
            for item in tree_preview.get_children():
                tree_preview.delete(item)
            
            # Insert rows
            for row in rows_data:
                vals = []
                for disp_label in row_labels:
                    tag = row_mapping[disp_label]
                    v = row.get(tag, "")
                    # Jika satuan ukur, tampilkan kode + deskripsi
                    if disp_label == "Satuan Ukur Barang Jasa" and v != "":
                        # Cari deskripsi dari kode
                        desc = next((desc for code, desc in satuan_ukur_options if code == v), None)
                        if desc:
                            v = f"{v} - {desc}"
                    # Jenis Barang Jasa
                    elif disp_label == "Jenis Barang Jasa" and v != "":
                        desc = next((desc for code, desc in jenis_barang_jasa_options if code == v), None)
                        if desc:
                            v = f"{v} - {desc}"
                    # Flag DPP Lain Retur
                    elif disp_label == "Flag DPP Lain Retur" and v != "":
                        desc = next((desc for code, desc in flag_dpp_lain_options if code == v), None)
                        if desc:
                            v = f"{v} - {desc}"
                    vals.append(v)
                tree_preview.insert("", "end", values=vals)
            update_footer_totals()

        def update_footer_totals():
            # Hitung total numerik dari semua rows untuk footer fields
            totals = {
                "Total DPP Retur": 0.0,
                "Total DPP Lain Retur": 0.0,
                "Total PPN Retur": 0.0,
                "Total PPnBM Retur": 0.0,
            }
            for row in rows_data:
                totals["Total DPP Retur"] += parse_number(row.get("ReturnTaxBase", "0"))
                totals["Total DPP Lain Retur"] += parse_number(row.get("ReturnOtherTaxBase", "0"))
                totals["Total PPN Retur"] += parse_number(row.get("ReturnVAT", "0"))
                totals["Total PPnBM Retur"] += parse_number(row.get("ReturnSTLG", "0"))
            for key in totals:
                footer_vars[key].set(fmt_number(totals[key]))

        def generate_xml():
            # Validasi header minimal NPWP Penjual dan Pembeli dan Nomor Faktur
            if not header_vars["NPWP Penjual"].get().strip():
                messagebox.showerror("Error", "NPWP Penjual harus diisi.")
                return
            if not header_vars["NPWP Pembeli"].get().strip():
                messagebox.showerror("Error", "NPWP Pembeli harus diisi.")
                return
            if not header_vars["Nomor Faktur"].get().strip():
                messagebox.showerror("Error", "Nomor Faktur harus diisi.")
                return
            if len(rows_data) == 0:
                messagebox.showerror("Error", "Data baris tidak boleh kosong.")
                return

            self.parent_el = ET.Element("InputTaxInvoiceReturn", {
                "xmlns:xsd": "http://www.w3.org/2001/XMLSchema",
                "xmlns:xsi": "http://www.w3.org/2001/XMLSchema-instance"
            })

            # TIN (NPWP Pembeli)
            tin_val = header_vars["NPWP Pembeli"].get().strip()
            ET.SubElement(self.parent_el, "TIN").text = tin_val

            input_return_data_list = ET.SubElement(self.parent_el, "InputReturnDataList")
            input_return_data = ET.SubElement(input_return_data_list, "InputReturnData")

            # TransactionDocumentData
            trans_doc_data = ET.SubElement(input_return_data, "TransactionDocumentData")
            # Mapping header tags here except NPWP Pembeli (TIN)
            for disp_label, tag in header_mapping.items():
                if tag == "TIN":
                    continue  # sudah dibuat di atas
                val = header_vars[disp_label].get().strip()
                if disp_label == "Tanggal Retur" and val:
                    # Pastikan format tanggal dd-MM-yyyy
                    try:
                        dt = datetime.strptime(val, "%d-%m-%Y")
                        val = dt.strftime("%d-%m-%Y")
                    except:
                        pass
                ET.SubElement(trans_doc_data, tag).text = val

            # TransactionDetailsData
            trans_detail_data = ET.SubElement(input_return_data, "TransactionDetailsData")

            # Rows (bisa banyak)
            for row in rows_data:
                row_el = ET.SubElement(trans_detail_data, "Rows")
                for tag in row_output_order:
                    val = row.get(tag, "")
                    # Untuk ReturnOtherTaxBaseCheck harus boolean lowercase
                    if tag == "ReturnOtherTaxBaseCheck":
                        if val.lower() in ("true", "1", "ya", "yes", "y", "t"):
                            val = "true"
                        else:
                            val = "false"
                    ET.SubElement(row_el, tag).text = val

            # FooterRow
            footer_row = ET.SubElement(trans_detail_data, "FooterRow")
            for disp_label, tag in footer_mapping.items():
                val = footer_vars[disp_label].get()
                ET.SubElement(footer_row, tag).text = val

            # Buat string XML indented
            raw_str = ET.tostring(self.parent_el, encoding="utf-8")
            reparsed = minidom.parseString(raw_str)
            pretty_xml = reparsed.toprettyxml(indent="  ")

            # Save file dialog
            filepath = filedialog.asksaveasfilename(
                defaultextension=".xml",
                filetypes=[("XML Files", "*.xml")],
                title="Simpan file XML"
            )
            if filepath:
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(pretty_xml)
                messagebox.showinfo("Sukses", f"File XML berhasil disimpan:\n{filepath}")

        def import_xml():
            filepath = filedialog.askopenfilename(
                filetypes=[("XML Files", "*.xml")],
                title="Pilih file XML untuk diimpor"
            )
            if not filepath:
                return
            try:
                tree = ET.parse(filepath)
                self.parent_el = tree.getself.parent()

                # Parsing Header (NPWP Pembeli ada di TIN)
                tin = self.parent_el.findtext("TIN", default="")
                if tin:
                    header_vars["NPWP Pembeli"].set(tin)

                input_return_data = self.parent_el.find("./InputReturnDataList/InputReturnData")
                if input_return_data is None:
                    messagebox.showerror("Error", "Format XML tidak sesuai (InputReturnData tidak ditemukan).")
                    return

                # Header selain TIN
                trans_doc_data = input_return_data.find("TransactionDocumentData")
                if trans_doc_data is not None:
                    for disp_label, tag in header_mapping.items():
                        if tag == "TIN":
                            continue
                        val = trans_doc_data.findtext(tag, default="")
                        header_vars[disp_label].set(val)

                # Rows
                trans_detail_data = input_return_data.find("TransactionDetailsData")
                if trans_detail_data is not None:
                    # Clear existing rows
                    rows_data.clear()
                    for row_el in trans_detail_data.findall("Rows"):
                        row_dict = {}
                        for tag in row_output_order:
                            val = row_el.findtext(tag, default="")
                            row_dict[tag] = val
                        rows_data.append(row_dict)

                    # FooterRow
                    footer_row = trans_detail_data.find("FooterRow")
                    if footer_row is not None:
                        for disp_label, tag in footer_mapping.items():
                            val = footer_row.findtext(tag, default="0")
                            footer_vars[disp_label].set(val)

                    refresh_preview()

                messagebox.showinfo("Sukses", f"Data berhasil diimpor dari:\n{filepath}")
            except Exception as e:
                messagebox.showerror("Error", f"Gagal membaca file XML:\n{e}")


        btn_generate_frame = ttk.Frame(self.parent)
        btn_generate_frame.pack(fill="x", padx=10, pady=6)
        ttk.Button(btn_generate_frame, text="Import XML", command=import_xml).pack(side="right", padx=6)
        ttk.Button(btn_generate_frame, text="Generate dan Simpan XML", command=generate_xml).pack(side="right")
        footer_label = ttk.Label(self.parent, text="Created by Raihan EDP V 1.0", font=("Arial", 9), foreground="gray")
        footer_label.pack(side="bottom", pady=4)

        # self.parent.mainloop()



                

