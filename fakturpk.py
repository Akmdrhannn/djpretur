# fakturpk.py
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import xml.etree.ElementTree as ET
from xml.dom import minidom
from datetime import datetime
from tkcalendar import DateEntry

class fakturpktab(ttk.Frame):

    def __init__(self, master):
        super().__init__(master)
        self.pack(fill="both", expand=True)
        # internal storage (list of dict items)
        self.items = []
        # default seller TIN (you can later set via header if needed)
        self.default_tin = ""
        self._build_style()
        self._build_ui()

    # -------------------- Styling --------------------
    def _build_style(self):
        style = ttk.Style(self)
        # Use default theme, but tweak some things
        try:
            style.configure("TLabelframe", padding=10)
            style.configure("TLabel", font=("Segoe UI", 9))
            style.configure("TButton", font=("Segoe UI", 9))
            style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))
        except Exception:
            pass

    # -------------------- Option lists --------------------
    def _option_lists(self):
        # Transaction codes 01..10 with descriptions
        trx_codes = [
            "01 - Kepada selain pemungut PPN",
            "02 - Kepada pemungut PPN Instansi pemerintah",
            "03 - Kepada pemungut PPN selain instansi pemerintah",
            "04 - DPP Nilai Lain",
            "05 - Besaran tertentu",
            "06 - Kepada orang pribadi pemegang paspor luar negeri (16E UU PPN)",
            "07 - Penyerahan dengan fasilitas PPN atau PPN dan PPnBM tidak dipungut/ditanggung pemerintah",
            "08 - Penyerahan dengan fasilitas dibebaskan PPN atau PPN dan PPnBM",
            "09 - Penyerahan aktiva yang menurut tujuan semula tidak diperjualbelikan (16D UU PPN)",
            "10 - Penyerahan lainnya"
        ]

        # AddInfo codes (subset common ones; expandable)
        addinfo = ["",
                    "TD.00501 - Pajak Pertambahan Nilai Tidak Dipungut berdasarkan PP Nomor 10 Tahun 2012",
                    "TD.00502 - Pajak Pertambahan Nilai atau Pajak Pertambahan Nilai dan Pajak Penjualan atas Barang Mewah tidak dipungut",
                    "TD.00503 - Pajak Pertambahan Nilai dan Pajak Penjualan atas Barang Mewah Tidak Dipungut",
                    "TD.00504 - Pajak Pertambahan Nilai Tidak Dipungut Sesuai PP Nomor 71 Tahun 2012",
                    "TD.00505 - (Tidak ada Cap)",
                    "TD.00506 - PPN dan/atau PPnBM tidak dipungut berdasarkan PMK No. 194/PMK.03/2012",
                   "TD.00507 - PPN Tidak Dipungut Berdasarkan PP Nomor 15 Tahun 2015",
                   "TD.00508 - PPN Tidak Dipungut Berdasarkan PP Nomor 69 Tahun 2015",
                   "TD.00509 - PPN Tidak Dipungut Berdasarkan PP Nomor 96 Tahun 2015",
                   "TD.00510 - PPN Tidak Dipungut Berdasarkan PP Nomor 106 Tahun 2015",
                   "TD.00511 - PPN Tidak Dipungut Sesuai PP Nomor 50 Tahun 2019",
                   "TD.00512 - PPN atau PPN dan PPnBM Tidak Dipungut Sesuai Dengan PP Nomor 27 Tahun 2017",
                   "TD.00513 - PPN ditanggung PEMERINTAH EX PMK 21/PMK.010/21",
                   "TD.00514 - PPN DITANGGUNG PEMERINTAH EKS PMK 102/PMK.010/2021",
                   "TD.00515 - PPN DITANGGUNG PEMERINTAH EKS PMK 239/PMK.03/2020",
                   "TD.00516 - Insentif PPN DITANGGUNG PEMERINTAH EKSEKUSI PMK NOMOR 103/PMK.010/2021",
                   "TD.00517 - PAJAK PERTAMBAHAN NILAI TIDAK DIPUNGUT BERDASARKAN PP NOMOR 40 TAHUN 2021",
                   "TD.00518 - PAJAK PERTAMBAHAN NILAI TIDAK DIPUNGUT BERDASARKAN PP NOMOR 41 TAHUN 2021",
                   "TD.00519 - PPN DITANGGUNG PEMERINTAH EKS PMK 6/PMK.010/2022",
                   "TD.00520 - PPN DITANGGUNG PEMERINTAH EKSEKUSI PMK NOMOR 226/PMK.03/2021",
                   "TD.00521 - PPN ATAU PPN DAN PPnBM TIDAK DIPUNGUT SESUAI DENGAN PP NOMOR 53 TAHUN 2017",
                   "TD.00522 - PPN tidak dipungut berdasarkan PP Nomor 70 Tahun 2021",
                   "TD.00523 - PPN ditanggung Pemerintah Ex PMK-125/PMK.01/2020",
                   "TD.00524 - (Tidak ada Cap)",
                   "TD.00525 - PPN tidak dipungut berdasarkan PP Nomor 49 Tahun 2022",
                   "TD.00526 - PPN tidak dipungut berdasarkan PP Nomor 12 Tahun 2023",
                   "TD.00527 - PPN ditanggung Pemerintah berdasarkan PMK Nomor 38 Tahun 2023"]

        # Facility stamps (subset)
        facility = ["", 
                    "TD.01101 - Untuk Kawasan Bebas",
                    "TD.01102 - Untuk Tempat Penimbunan Berikat",
                    "TD.01103 - Untuk Hibah dan Bantuan Luar Negeri",
                    "TD.01104 - Untuk Avtur",
                    "TD.01105 - Untuk Lainnya",
                    "TD.01106 - Untuk Kontraktor Perjanjian Karya Pengusahaan Pertambangan Batubara Generasi I",
                    "TD.01107 - Untuk Penyerahan bahan bakar minyak untuk Kapal Angkutan Laut Luar Negeri",
                    "TD.01108 - Untuk Penyerahan jasa kena pajak terkait alat angkutan tertentu",
                    "TD.01109 - Untuk Penyerahan BKP Tertentu di KEK",
                    "TD.01110 - Untuk BKP tertentu yang bersifat strategis berupa anode slime",
                    "TD.01111 - Untuk Penyerahan alat angkutan tertentu dan/atau Jasa Kena Pajak terkait alat angkutan tertentu",
                    "TD.01112 - Untuk Penyerahan kepada Kontraktor Kerja Sama Migas yang mengikuti ketentuan Peraturan Pemerintah Nomor 27 Tahun 2017",
                    "TD.01113 - Penyerahan Rumah Tapak dan Satuan Rumah Susun Rumah Susun Ditanggung Pemerintah Tahun Anggaran 2021",
                    "TD.01114 - Penyerahan Jasa Sewa Ruangan atau Bangunan Kepada Pedagang Eceran yang Ditanggung Pemerintah Tahun Anggaran 2021",
                    "TD.01115 - Penyerahan Barang dan Jasa Dalam Rangka Penanganan Pandemi COVID-19 (PMK 239/PMK. 03/2020)",
                    "TD.01116 - Insentif PMK-103/PMK.010/2021 berupa PPN atas Penyerahan Rumah Tapak dan Unit Hunian Rumah Susun yang Ditanggung Pemerintah Tahun Anggaran 2021",
                    "TD.01117 - Kawasan Ekonomi Khusus PP nomor 40 Tahun 2021",
                    "TD.01118 - Kawasan Ekonomi Khusus PP nomor 40 Tahun 2021",
                    "TD.01119 - Penyerahan Rumah Tapak dan Unit Hunian Rumah Susun yang Ditanggung Pemerintah Tahun Anggaran 2022",
                    "TD.01120 - PPN Ditanggung Pemerintah dalam rangka Penanganan Pandemi Corona Virus",
                    "TD.01121 - Penyerahan kepada Kontraktor Kerja Sama Migas yang mengikuti ketentuan Peraturan Pemerintah Nomor 53 Tahun 2017",
                    "TD.01122 - BKP strategis tertentu dalam bentuk anode slime dan emas butiran",
                    "TD.01123 - Untuk penyerahan kertas koran dan/atau majalah",
                    "TD.01124 - PPN tidak dipungut oleh Pemerintah lainnya",
                    "TD.01125 - BKP dan JKP tertentu",
                    "TD.01126 - Penyerahan BKP dan JKP di Ibu Kota Negara baru",
                    "TD.01127 - Penyerahan kendaraan listrik berbasis baterai"]

        # Buyer ID types
        buyer_doc_types = ["TIN","National ID","Passport","Other ID"]

        # Unit codes
        units = ["UM.0003","UM.0004","UM.0005","UM.0001","UM.0002","UM.0006","UM.0007",
                 "UM.0008","UM.0009","UM.0010","UM.0011","UM.0012","UM.0013","UM.0014",
                 "UM.0015","UM.0016","UM.0017","UM.0018","UM.0019","UM.0020","UM.0021",
                 "UM.0022","UM.0023","UM.0024","UM.0025","UM.0026","UM.0027","UM.0028",
                 "UM.0029","UM.0030","UM.0031","UM.0032","UM.0033"]

        # Countries (include IDN as default; others optional)
        countries = ["IDN"]  # keep minimal as requested

        # Opt (A/B)
        opt_list = ["A","B"]

        return {
            "trx_codes": trx_codes,
            "addinfo": addinfo,
            "facility": facility,
            "buyer_doc_types": buyer_doc_types,
            "units": units,
            "countries": countries,
            "opt": opt_list
        }

    # -------------------- Build UI --------------------
    def _build_ui(self):
        opts = self._option_lists()

        # Header area
        hdr_frame = ttk.LabelFrame(self, text="Data Utama (Header)")
        hdr_frame.pack(fill="x", padx=10, pady=(10,6))

        # header in grid: 3 cols (label+widget pairs)
        header_fields = [
            ("NPWP Penjual (TIN)", "TIN"),
            ("TaxInvoice Date", "TaxInvoiceDate"),
            ("Jenis Faktur", "TaxInvoiceOpt"),
            ("Kode Transaksi", "TrxCode"),
            ("Keterangan Tambahan", "AddInfo"),
            ("Dokumen Pendukung", "CustomDoc"),
            ("Period Dok Pendukung", "CustomDocMonthYear"),
            ("Referensi", "RefDesc"),
            ("Cap Fasilitas", "FacilityStamp"),
            ("ID TKU Penjual", "SellerIDTKU"),
            ("NPWP/NIK Pembeli", "BuyerTin"),
            ("Jenis ID Pembeli", "BuyerDocument"),
            ("Negara Pembeli", "BuyerCountry"),
            ("Nomor Dokumen Pembeli", "BuyerDocumentNumber"),
            ("Nama Pembeli", "BuyerName"),
            ("Alamat Pembeli", "BuyerAdress"),
            ("Email Pembeli", "BuyerEmail"),
            ("Buyer ID TKU", "BuyerIDTKU"),
        ]

        self.header_vars = {}
        for idx, (label_text, key) in enumerate(header_fields):
            r = idx // 3
            c = (idx % 3) * 2
            ttk.Label(hdr_frame, text=label_text).grid(row=r, column=c, padx=6, pady=6, sticky="w")

            # choose widget type for certain keys
            if key == "TaxInvoiceOpt":
                cb = ttk.Combobox(hdr_frame, values=["Normal","Koreksi","Lain-lain"], state="readonly", width=18)
                cb.set("Normal")
                cb.grid(row=r, column=c+1, padx=6, pady=6, sticky="w")
                self.header_vars[key] = cb
            elif key == "TaxInvoiceDate":
                de = DateEntry(hdr_frame, width=18, date_pattern='y-mm-dd')
                de.set_date(datetime.today().date())
                de.grid(row=r, column=c+1, padx=6, pady=6, sticky="w")
                self.header_vars[key] = de
            elif key == "TrxCode":
                cb = ttk.Combobox(hdr_frame, values=opts["trx_codes"], state="readonly", width=20)
                cb.set("08 - Penyerahan dengan fasilitas dibebaskan PPN atau PPN dan PPnBM")
                cb.grid(row=r, column=c+1, padx=6, pady=6, sticky="w")
                self.header_vars[key] = cb
            elif key == "AddInfo":
                cb = ttk.Combobox(hdr_frame, values=opts["addinfo"], state="readonly", width=18)
                cb.grid(row=r, column=c+1, padx=6, pady=6, sticky="w")
                self.header_vars[key] = cb
            elif key == "FacilityStamp":
                cb = ttk.Combobox(hdr_frame, values=opts["facility"], state="readonly", width=14)
                cb.grid(row=r, column=c+1, padx=6, pady=6, sticky="w")
                self.header_vars[key] = cb
            elif key == "BuyerDocument":
                cb = ttk.Combobox(hdr_frame, values=opts["buyer_doc_types"], state="readonly", width=14)
                cb.set("TIN")
                cb.grid(row=r, column=c+1, padx=6, pady=6, sticky="w")
                self.header_vars[key] = cb
            elif key == "BuyerCountry":
                cb = ttk.Combobox(hdr_frame, values=opts["countries"], state="readonly", width=8)
                cb.set("IDN")
                cb.grid(row=r, column=c+1, padx=6, pady=6, sticky="w")
                self.header_vars[key] = cb
            else:
                ent = ttk.Entry(hdr_frame, width=24)
                ent.grid(row=r, column=c+1, padx=6, pady=6, sticky="w")
                self.header_vars[key] = ent

        # Detail section - Treeview + inline entry row
        detail_frame = ttk.LabelFrame(self, text="Detail Faktur / Barang-Jasa")
        detail_frame.pack(fill="both", expand=True, padx=10, pady=(0,10))

        cols = ["Opt","Code","Name","Unit","Price","Qty","TotalDiscount","TaxBase","OtherTaxBase","VATRate","VAT","STLGRate","STLG"]
        col_titles = {
            "Opt":"Opt","Code":"Kode","Name":"Nama Barang/Jasa","Unit":"Satuan",
            "Price":"Harga Satuan","Qty":"Jumlah","TotalDiscount":"Total Diskon",
            "TaxBase":"DPP","OtherTaxBase":"DPP Nilai Lain","VATRate":"Tarif PPN",
            "VAT":"PPN","STLGRate":"Tarif PPnBM","STLG":"PPnBM"
        }

        self.tree = ttk.Treeview(detail_frame, columns=cols, show="headings", height=10)
        for c in cols:
            self.tree.heading(c, text=col_titles.get(c,c))
            if c in ("Name",):
                self.tree.column(c, width=220, anchor="w")
            elif c in ("Price","TaxBase","OtherTaxBase","TotalDiscount","VAT","STLG"):
                self.tree.column(c, width=120, anchor="e")
            else:
                self.tree.column(c, width=90, anchor="center")
        vsb = ttk.Scrollbar(detail_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        detail_frame.columnconfigure(0, weight=1)

        # Inline entry row (no popup). We'll build a small row of widgets matching columns.
        entry_row = ttk.Frame(detail_frame, padding=(6,8))
        entry_row.grid(row=1, column=0, columnspan=2, sticky="ew")

        # Create widgets for inline entry
        self.entry_vars = {}
        # Opt combobox
        self.entry_vars["Opt"] = ttk.Combobox(entry_row, values=opts["opt"], state="readonly", width=3)
        self.entry_vars["Opt"].set("A")
        self.entry_vars["Opt"].grid(row=0, column=0, padx=4)
        # Code, Name
        self.entry_vars["Code"] = ttk.Entry(entry_row, width=12); self.entry_vars["Code"].grid(row=0, column=1, padx=4)
        self.entry_vars["Name"] = ttk.Entry(entry_row, width=28); self.entry_vars["Name"].grid(row=0, column=2, padx=4)
        # Unit combobox
        self.entry_vars["Unit"] = ttk.Combobox(entry_row, values=opts["units"], state="readonly", width=10)
        self.entry_vars["Unit"].set("UM.0002")
        self.entry_vars["Unit"].grid(row=0, column=3, padx=4)
        # Price
        self.entry_vars["Price"] = ttk.Entry(entry_row, width=14); self.entry_vars["Price"].grid(row=0, column=4, padx=4)
        # Qty
        self.entry_vars["Qty"] = ttk.Entry(entry_row, width=8); self.entry_vars["Qty"].grid(row=0, column=5, padx=4)
        # TotalDiscount
        self.entry_vars["TotalDiscount"] = ttk.Entry(entry_row, width=12); self.entry_vars["TotalDiscount"].grid(row=0, column=6, padx=4)
        # TaxBase (computed but editable)
        self.entry_vars["TaxBase"] = ttk.Entry(entry_row, width=14); self.entry_vars["TaxBase"].grid(row=0, column=7, padx=4)
        # OtherTaxBase (editable)
        self.entry_vars["OtherTaxBase"] = ttk.Entry(entry_row, width=14); self.entry_vars["OtherTaxBase"].grid(row=0, column=8, padx=4)
        # VATRate
        self.entry_vars["VATRate"] = ttk.Entry(entry_row, width=6); self.entry_vars["VATRate"].grid(row=0, column=9, padx=4)
        # VAT (computed editable)
        self.entry_vars["VAT"] = ttk.Entry(entry_row, width=14); self.entry_vars["VAT"].grid(row=0, column=10, padx=4)
        # STLGRate
        self.entry_vars["STLGRate"] = ttk.Entry(entry_row, width=6); self.entry_vars["STLGRate"].grid(row=0, column=11, padx=4)
        # STLG
        self.entry_vars["STLG"] = ttk.Entry(entry_row, width=14); self.entry_vars["STLG"].grid(row=0, column=12, padx=4)

        # Bind events to auto-calc when Price/Qty/Discount/VATRate/STLGRate change
        for key in ("Price","Qty","TotalDiscount","VATRate","STLGRate"):
            w = self.entry_vars[key]
            w.bind("<FocusOut>", lambda e, k=key: self._compute_inline_fields())
            w.bind("<KeyRelease>", lambda e, k=key: self._compute_inline_fields())

        # Buttons under inline row
        btnframe = ttk.Frame(detail_frame)
        btnframe.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(6,4))
        ttk.Button(btnframe, text="➕ Tambah Item", command=self._add_item_inline).pack(side="left", padx=6)
        ttk.Button(btnframe, text="✏️ Edit Item", command=self._start_edit_item).pack(side="left", padx=6)
        ttk.Button(btnframe, text="🗑️ Hapus Item", command=self._delete_selected_items).pack(side="left", padx=6)

        # Bottom action buttons
        action_frame = ttk.Frame(self)
        action_frame.pack(fill="x", padx=10, pady=(0,12))
        ttk.Button(action_frame, text="💾 Generate & Simpan XML", command=self._save_xml).pack(side="right", padx=6)
        ttk.Button(action_frame, text="🔄 Reset Form", command=self._reset_form).pack(side="right", padx=6)

        # Initialize inline computed fields empty
        self._clear_inline_entries()

    # -------------------- Inline helpers --------------------
    def _get_float(self, s):
        try:
            return float(str(s).replace(",",""))
        except:
            return 0.0

    def _fmt(self, n):
        # format number: integer as int, else up to 6 decimals trimmed
        try:
            f = float(n)
        except:
            return str(n)
        if abs(f - int(f)) < 1e-9:
            return str(int(round(f)))
        s = f"{f:.6f}".rstrip("0").rstrip(".")
        return s

    def _compute_inline_fields(self):
        # calculate TaxBase, VAT, STLG and populate inline entries
        price = self._get_float(self.entry_vars["Price"].get())
        qty = self._get_float(self.entry_vars["Qty"].get())
        disc = self._get_float(self.entry_vars["TotalDiscount"].get())
        vat_rate = self._get_float(self.entry_vars["VATRate"].get())
        stlg_rate = self._get_float(self.entry_vars["STLGRate"].get())

        taxbase = price * qty - disc
        if taxbase < 0:
            taxbase = 0.0
        vat = taxbase * (vat_rate / 100.0)
        stlg = taxbase * (stlg_rate / 100.0)
        other = taxbase  # default

        # set values (but keep entry editable)
        self.entry_vars["TaxBase"].delete(0, "end"); self.entry_vars["TaxBase"].insert(0, self._fmt(round(taxbase,2)))
        # only set OtherTaxBase if empty or equals previous computed value
        cur_other = self.entry_vars["OtherTaxBase"].get().strip()
        if cur_other == "" or float(self._get_float(cur_other)) == 0.0:
            self.entry_vars["OtherTaxBase"].delete(0, "end"); self.entry_vars["OtherTaxBase"].insert(0, self._fmt(round(other,2)))
        self.entry_vars["VAT"].delete(0, "end"); self.entry_vars["VAT"].insert(0, self._fmt(round(vat,2)))
        self.entry_vars["STLG"].delete(0, "end"); self.entry_vars["STLG"].insert(0, self._fmt(round(stlg,2)))

    def _clear_inline_entries(self):
        for k,w in self.entry_vars.items():
            try:
                if isinstance(w, ttk.Combobox):
                    if k == "Opt":
                        w.set("A")
                    elif k == "Unit":
                        w.set("UM.0002")
                    else:
                        w.set("")
                else:
                    w.delete(0, "end")
            except Exception:
                pass
        # ensure computed fields blank
        for k in ("TaxBase","VAT","STLG","OtherTaxBase"):
            self.entry_vars[k].delete(0, "end")

    # -------------------- Item CRUD (inline) --------------------
    def _add_item_inline(self):
        # read inline entries, validate, compute fields and add to tree + internal list
        code = self.entry_vars["Code"].get().strip()
        name = self.entry_vars["Name"].get().strip()
        if not code or not name:
            messagebox.showwarning("Peringatan", "Kode dan Nama barang harus diisi.")
            return
        try:
            opt = self.entry_vars["Opt"].get().strip() or "A"
            unit = self.entry_vars["Unit"].get().strip() or "UM.0002"
            price = self._fmt(self._get_float(self.entry_vars["Price"].get()))
            qty = self._fmt(self._get_float(self.entry_vars["Qty"].get()))
            totaldiscount = self._fmt(self._get_float(self.entry_vars["TotalDiscount"].get()))
            taxbase = self._fmt(self._get_float(self.entry_vars["TaxBase"].get()))
            othertb = self._fmt(self._get_float(self.entry_vars["OtherTaxBase"].get()))
            vatrate = self._fmt(self._get_float(self.entry_vars["VATRate"].get()))
            vat = self._fmt(self._get_float(self.entry_vars["VAT"].get()))
            stlgrate = self._fmt(self._get_float(self.entry_vars["STLGRate"].get()))
            stlg = self._fmt(self._get_float(self.entry_vars["STLG"].get()))
        except Exception as e:
            messagebox.showerror("Error", f"Kesalahan pembacaan angka: {e}")
            return

        item = {
            "Opt": opt, "Code": code, "Name": name, "Unit": unit,
            "Price": price, "Qty": qty, "TotalDiscount": totaldiscount,
            "TaxBase": taxbase, "OtherTaxBase": othertb,
            "VATRate": vatrate, "VAT": vat, "STLGRate": stlgrate, "STLG": stlg
        }
        # add to treeview
        vals = [item[c] for c in ["Opt","Code","Name","Unit","Price","Qty","TotalDiscount","TaxBase","OtherTaxBase","VATRate","VAT","STLGRate","STLG"]]
        self.tree.insert("", "end", values=vals)
        self.items.append(item)
        self._clear_inline_entries()
        self.entry_vars["Opt"].set("A")
        self.entry_vars["Unit"].set("UM.0002")

    def _start_edit_item(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Peringatan", "Pilih 1 item pada tabel untuk diedit.")
            return
        if len(sel) > 1:
            messagebox.showwarning("Peringatan", "Pilih hanya 1 item untuk diedit.")
            return
        idx = self.tree.index(sel[0])
        item = self.items.pop(idx)
        # populate inline entries
        for k,v in item.items():
            w = self.entry_vars.get(k)
            if w is None:
                continue
            try:
                w.delete(0, "end")
            except:
                pass
            try:
                # set value
                if isinstance(w, ttk.Combobox):
                    w.set(v)
                else:
                    w.insert(0, v)
            except:
                pass
        # remove from tree
        self.tree.delete(sel[0])
        self._compute_inline_fields()

    def _delete_selected_items(self):
        sels = self.tree.selection()
        if not sels:
            messagebox.showwarning("Peringatan", "Pilih item yang ingin dihapus.")
            return
        if not messagebox.askyesno("Konfirmasi", f"Hapus {len(sels)} item terpilih?"):
            return
        # delete in reverse index order to keep indexing correct
        idxs = [self.tree.index(s) for s in sels]
        for s in sels:
            self.tree.delete(s)
        for i in sorted(idxs, reverse=True):
            if i < len(self.items):
                self.items.pop(i)

    # -------------------- Reset/Validation --------------------
    def _reset_form(self):
        # clear header fields and detail table
        for v in self.header_vars.values():
            try:
                if isinstance(v, ttk.Combobox):
                    v.set("")
                else:
                    v.delete(0, "end")
            except:
                try:
                    v.set("")
                except:
                    pass
        # set defaults
        try:
            self.header_vars["BuyerCountry"].set("IDN")
            self.header_vars["TaxInvoiceOpt"].set("Normal")
            self.header_vars["TrxCode"].set("08 - ")
        except:
            pass

        for it in self.tree.get_children():
            self.tree.delete(it)
        self.items.clear()
        self._clear_inline_entries()

    # -------------------- XML Generation --------------------
    def _build_xml_tree(self):
        # Validate header minimal
        tin = self.header_vars["TIN"].get().strip()
        taxdate = self.header_vars["TaxInvoiceDate"].get().strip()
        if not tin:
            # default fallback: user might not fill NPWP Penjual in this tab
            tin = self.default_tin or ""
        if not tin:
            raise ValueError("NPWP Penjual (TIN) harus diisi pada header.")
        if not taxdate:
            raise ValueError("Tanggal Faktur harus diisi (YYYY-MM-DD).")

        # Build root and required order exactly as example
        root = ET.Element("TaxInvoiceBulk", {
            "xmlns:xsd":"http://www.w3.org/2001/XMLSchema",
            "xmlns:xsi":"http://www.w3.org/2001/XMLSchema-instance"
        })
        ET.SubElement(root, "TIN").text = tin

        list_of_tax = ET.SubElement(root, "ListOfTaxInvoice")
        taxinv = ET.SubElement(list_of_tax, "TaxInvoice")

        # Header tags in specific order
        def add_tag(parent, tag, value):
            el = ET.SubElement(parent, tag)
            if value is None or str(value) == "":
                # leave empty element (will render as <Tag />)
                return
            el.text = str(value)

        add_tag(taxinv, "TaxInvoiceDate", taxdate)
        add_tag(taxinv, "TaxInvoiceOpt", self.header_vars["TaxInvoiceOpt"].get().strip() or "Normal")
        add_tag(taxinv, "TrxCode", self.header_vars["TrxCode"].get().strip().split(" - ")[0])
        add_tag(taxinv, "AddInfo", self.header_vars["AddInfo"].get().strip())
        add_tag(taxinv, "CustomDoc", self.header_vars["CustomDoc"].get().strip())
        add_tag(taxinv, "CustomDocMonthYear", self.header_vars["CustomDocMonthYear"].get().strip())
        add_tag(taxinv, "RefDesc", self.header_vars["RefDesc"].get().strip())
        add_tag(taxinv, "FacilityStamp", self.header_vars["FacilityStamp"].get().strip())
        add_tag(taxinv, "SellerIDTKU", self.header_vars["SellerIDTKU"].get().strip())
        add_tag(taxinv, "BuyerTin", self.header_vars["BuyerTin"].get().strip())
        add_tag(taxinv, "BuyerDocument", self.header_vars["BuyerDocument"].get().strip())
        add_tag(taxinv, "BuyerCountry", self.header_vars["BuyerCountry"].get().strip() or "IDN")
        add_tag(taxinv, "BuyerDocumentNumber", self.header_vars["BuyerDocumentNumber"].get().strip())
        add_tag(taxinv, "BuyerName", self.header_vars["BuyerName"].get().strip())
        add_tag(taxinv, "BuyerAdress", self.header_vars["BuyerAdress"].get().strip())
        add_tag(taxinv, "BuyerEmail", self.header_vars["BuyerEmail"].get().strip())
        add_tag(taxinv, "BuyerIDTKU", self.header_vars["BuyerIDTKU"].get().strip())

        # ListOfGoodService
        list_goods = ET.SubElement(taxinv, "ListOfGoodService")
        # iterate items in insertion order
        for itm in self.items:
            gs = ET.SubElement(list_goods, "GoodService")
            # exact order
            add_tag(gs, "Opt", itm.get("Opt","A"))
            add_tag(gs, "Code", itm.get("Code",""))
            add_tag(gs, "Name", itm.get("Name",""))
            add_tag(gs, "Unit", itm.get("Unit",""))
            add_tag(gs, "Price", itm.get("Price",""))
            add_tag(gs, "Qty", itm.get("Qty",""))
            add_tag(gs, "TotalDiscount", itm.get("TotalDiscount",""))
            add_tag(gs, "TaxBase", itm.get("TaxBase",""))
            add_tag(gs, "OtherTaxBase", itm.get("OtherTaxBase",""))
            add_tag(gs, "VATRate", itm.get("VATRate",""))
            add_tag(gs, "VAT", itm.get("VAT",""))
            add_tag(gs, "STLGRate", itm.get("STLGRate",""))
            add_tag(gs, "STLG", itm.get("STLG",""))

        return root

    def _save_xml(self):
        # Build XML and open Save As dialog
        try:
            root = self._build_xml_tree()
        except Exception as e:
            messagebox.showerror("Error", f"Gagal membangun XML:\n{e}")
            return

        # pretty print
        raw = ET.tostring(root, encoding="utf-8")
        reparsed = minidom.parseString(raw)
        pretty = reparsed.toprettyxml(indent="  ", encoding="utf-8")

        fp = filedialog.asksaveasfilename(defaultextension=".xml",
                                          filetypes=[("XML Files","*.xml")],
                                          title="Simpan XML TaxInvoiceBulk")
        if not fp:
            return
        try:
            with open(fp, "wb") as f:
                f.write(pretty)
            messagebox.showinfo("Sukses", f"File XML berhasil disimpan:\n{fp}")
        except Exception as e:
            messagebox.showerror("Error", f"Gagal menyimpan file:\n{e}")
