"""Interface desktop Tk: nenhuma conexão de rede é necessária."""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path

from .data import ACTIONS, BEACHES, CATEGORIES
from .store import Store

NAVY = "#082538"
DEEP = "#103d55"
SEA = "#086c80"
MINT = "#65dfb2"
SAND = "#ffca75"
WHITE = "#f5fbfa"
MUTED = "#a7c2ca"


class RioTracker(tk.Tk):
    def __init__(self, store=None):
        super().__init__()
        self.store = store or Store()
        self.title("RioTracker — praias mais limpas")
        self.geometry("1100x750")
        self.minsize(860, 620)
        self.configure(bg=NAVY)
        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        self.style.configure("TFrame", background=NAVY)
        self.style.configure("TLabel", background=NAVY, foreground=WHITE, font=("Arial", 11))
        self.style.configure("TButton", font=("Arial", 10), padding=8)
        self.style.configure("Accent.TButton", background=MINT, foreground=NAVY)
        self.style.map("Accent.TButton", background=[("active", "#a5f2d5")])
        self.style.configure("TCombobox", padding=5)
        self.style.configure("Treeview", background=DEEP, fieldbackground=DEEP,
                             foreground=WHITE, rowheight=32, font=("Arial", 10))
        self.style.configure("Treeview.Heading", background=SEA, foreground=WHITE,
                             font=("Arial", 10, "bold"))
        self.style.map("Treeview", background=[("selected", SEA)])
        self.beach = tk.StringVar(value="Copacabana")
        self.category = tk.StringVar(value=CATEGORIES[0])
        self.action = tk.StringVar(value=ACTIONS[0])
        self.quantity = tk.StringVar(value="1")
        self.latitude = tk.StringVar()
        self.longitude = tk.StringVar()
        self.photo = tk.StringVar()
        self.filter_beach = tk.StringVar(value="Todas")
        self.status = tk.StringVar(value="Os dados ficam somente neste computador.")
        self._layout()
        self.beach.trace_add("write", self._beach_changed)
        self._set_reference()
        self.refresh()
        self.protocol("WM_DELETE_WINDOW", self._close)

    def _label(self, parent, text, size=11, color=WHITE, bold=False):
        return tk.Label(parent, text=text, bg=NAVY, fg=color,
                        font=("Arial", size, "bold" if bold else "normal"))

    def _layout(self):
        header = tk.Frame(self, bg=NAVY, padx=28, pady=20)
        header.pack(fill="x")
        tk.Label(header, text="◉  RioTracker", bg=NAVY, fg=MINT,
                 font=("Arial", 25, "bold")).pack(side="left")
        tk.Label(header, text="OBSERVE  ·  REGISTRE  ·  CUIDE", bg=NAVY, fg=MUTED,
                 font=("Arial", 10, "bold")).pack(side="right")
        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True, padx=20, pady=(0, 8))
        self.home = tk.Frame(self.tabs, bg=NAVY)
        self.register = tk.Frame(self.tabs, bg=NAVY)
        self.history = tk.Frame(self.tabs, bg=NAVY)
        self.tabs.add(self.home, text="  Panorama  ")
        self.tabs.add(self.register, text="  Novo registro  ")
        self.tabs.add(self.history, text="  Histórico  ")
        self._home_ui()
        self._register_ui()
        self._history_ui()
        tk.Label(self, textvariable=self.status, bg=NAVY, fg=MUTED, anchor="w",
                 font=("Arial", 9)).pack(fill="x", padx=28, pady=(0, 10))

    def _home_ui(self):
        self._label(self.home, "Um litoral melhor começa com um registro.", 19, WHITE, True).pack(
            anchor="w", padx=20, pady=(16, 4))
        self._label(self.home, "Mapa esquemático de praias · pontos aproximados de referência", 10, MUTED).pack(
            anchor="w", padx=20, pady=(0, 10))
        cards = tk.Frame(self.home, bg=NAVY)
        cards.pack(fill="x", padx=16)
        self.card_values = {}
        for key, title in (("total", "Registros"), ("collected", "Recolhimentos declarados"),
                           ("beaches", "Praias visitadas"), ("points", "Pontos de participação")):
            card = tk.Frame(cards, bg=DEEP, padx=17, pady=13)
            card.pack(side="left", fill="x", expand=True, padx=4)
            tk.Label(card, text=title, bg=DEEP, fg=MUTED, font=("Arial", 9)).pack(anchor="w")
            value = tk.Label(card, text="0", bg=DEEP, fg=MINT, font=("Arial", 23, "bold"))
            value.pack(anchor="w")
            self.card_values[key] = value
        self.map = tk.Canvas(self.home, bg="#0d5770", highlightthickness=0, height=310)
        self.map.pack(fill="both", expand=True, padx=20, pady=16)
        self.map.bind("<Configure>", lambda _: self.draw_map())
        bottom = tk.Frame(self.home, bg=NAVY)
        bottom.pack(fill="x", padx=20, pady=(0, 18))
        self._label(bottom, "Toque em uma praia para começar um registro.", 10, MUTED).pack(side="left")
        ttk.Button(bottom, text="+ Registrar ocorrência", style="Accent.TButton",
                   command=lambda: self.tabs.select(self.register)).pack(side="right")

    def draw_map(self):
        canvas = self.map
        canvas.delete("all")
        width, height = max(canvas.winfo_width(), 1), max(canvas.winfo_height(), 1)
        canvas.create_polygon(0, 0, width, 0, width, height * .27, width * .85, height * .34,
                              width * .66, height * .27, width * .48, height * .43,
                              width * .28, height * .38, 0, height * .52, fill="#e9c68c", outline="")
        canvas.create_text(25, 25, text="COSTA DO RIO DE JANEIRO", anchor="nw",
                           fill=NAVY, font=("Arial", 12, "bold"))
        canvas.create_text(width - 22, height - 20, text="OCEANO ATLÂNTICO", anchor="se",
                           fill="#b1e5e4", font=("Arial", 11, "bold"))
        # A linha costeira é ilustrativa; as posições são projetadas por latitude/longitude.
        longitudes = [c[1] for c in BEACHES.values()]
        latitudes = [c[0] for c in BEACHES.values()]
        for name, (lat, lon) in BEACHES.items():
            x = 60 + (max(longitudes) - lon) / (max(longitudes) - min(longitudes)) * (width - 120)
            y = height * (.32 + (max(latitudes) - lat) /
                          (max(latitudes) - min(latitudes)) * .26)
            tag = "beach_" + name.replace(" ", "_")
            canvas.create_oval(x - 8, y - 8, x + 8, y + 8, fill=MINT, outline=NAVY,
                               width=2, tags=tag)
            canvas.create_text(x, y + 19, text=name, fill=WHITE, font=("Arial", 9, "bold"), tags=tag)
            canvas.tag_bind(tag, "<Button-1>", lambda _, beach=name: self._choose_map(beach))
            canvas.tag_bind(tag, "<Enter>", lambda _: canvas.configure(cursor="hand2"))
            canvas.tag_bind(tag, "<Leave>", lambda _: canvas.configure(cursor=""))

    def _choose_map(self, name):
        self.beach.set(name)
        self.tabs.select(self.register)

    def _register_ui(self):
        body = tk.Frame(self.register, bg=NAVY, padx=24, pady=19)
        body.pack(fill="both", expand=True)
        self._label(body, "Registrar observação", 20, WHITE, True).grid(row=0, column=0,
            columnspan=2, sticky="w", pady=(0, 5))
        self._label(body, "Use sua localização observada. Coordenadas sugeridas são apenas o centro aproximado da praia.",
                    10, MUTED).grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 19))
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=1)

        def field(row, col, title, var, values=None):
            box = tk.Frame(body, bg=NAVY)
            box.grid(row=row, column=col, sticky="ew", padx=(0, 18), pady=(0, 12))
            self._label(box, title, 10, MUTED).pack(anchor="w", pady=(0, 4))
            if values:
                widget = ttk.Combobox(box, textvariable=var, values=values, state="readonly")
            else:
                widget = ttk.Entry(box, textvariable=var)
            widget.pack(fill="x")
            return widget

        field(2, 0, "Praia", self.beach, tuple(BEACHES))
        field(2, 1, "Tipo de resíduo", self.category, CATEGORIES)
        field(3, 0, "Ação", self.action, ACTIONS)
        field(3, 1, "Quantidade estimada de itens", self.quantity)
        field(4, 0, "Latitude (graus decimais)", self.latitude)
        field(4, 1, "Longitude (graus decimais)", self.longitude)
        ttk.Button(body, text="Usar referência da praia", command=self._set_reference).grid(
            row=5, column=0, sticky="w", pady=(0, 12))
        box = tk.Frame(body, bg=NAVY)
        box.grid(row=6, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        self._label(box, "Foto opcional · JPEG, PNG ou WebP · até 12 MB", 10, MUTED).pack(anchor="w")
        tk.Label(box, textvariable=self.photo, bg=NAVY, fg=WHITE, anchor="w",
                 font=("Arial", 10)).pack(side="left", fill="x", expand=True)
        ttk.Button(box, text="Escolher foto", command=self._pick_photo).pack(side="right")
        self._label(body, "Descrição opcional (até 500 caracteres)", 10, MUTED).grid(
            row=7, column=0, columnspan=2, sticky="w")
        self.notes = tk.Text(body, height=3, wrap="word", bg=DEEP, fg=WHITE,
                             insertbackground=WHITE, relief="flat", padx=10, pady=8)
        self.notes.grid(row=8, column=0, columnspan=2, sticky="ew", pady=(4, 12))
        self._label(body, "+2 pontos por observação · +10 por recolhimento declarado. "
                    "Pontos são simbólicos e não comprovam reciclagem.", 10, SAND).grid(
            row=9, column=0, columnspan=2, sticky="w", pady=(0, 12))
        ttk.Button(body, text="Salvar registro", style="Accent.TButton", command=self._save).grid(
            row=10, column=0, sticky="w")

    def _beach_changed(self, *_):
        self._set_reference()

    def _set_reference(self):
        coords = BEACHES.get(self.beach.get())
        if coords:
            self.latitude.set(str(coords[0]))
            self.longitude.set(str(coords[1]))

    def _pick_photo(self):
        path = filedialog.askopenfilename(title="Selecione uma foto", filetypes=[
            ("Imagens", "*.jpg *.jpeg *.png *.webp"), ("Todos os arquivos", "*")])
        if path:
            self.photo.set(path)

    def _save(self):
        try:
            record_id = self.store.add(self.beach.get(), self.category.get(), self.action.get(),
                                       int(self.quantity.get()), float(self.latitude.get().replace(",", ".")),
                                       float(self.longitude.get().replace(",", ".")),
                                       self.notes.get("1.0", "end").strip(), self.photo.get() or None)
        except (ValueError, OSError) as exc:
            messagebox.showerror("Verifique o registro", str(exc))
            return
        self.photo.set("")
        self.notes.delete("1.0", "end")
        self.quantity.set("1")
        self.status.set("Registro salvo offline: " + record_id[:8])
        self.refresh()
        self.tabs.select(self.history)

    def _history_ui(self):
        top = tk.Frame(self.history, bg=NAVY, padx=20, pady=16)
        top.pack(fill="x")
        self._label(top, "Seus registros", 18, WHITE, True).pack(side="left")
        ttk.Button(top, text="Exportar CSV", command=self._export).pack(side="right", padx=(8, 0))
        ttk.Combobox(top, textvariable=self.filter_beach, values=("Todas", *BEACHES),
                     state="readonly", width=20).pack(side="right")
        self.filter_beach.trace_add("write", lambda *_: self.refresh_history())
        columns = ("date", "beach", "category", "action", "quantity", "points")
        self.tree = ttk.Treeview(self.history, columns=columns, show="headings", selectmode="browse")
        for key, label, width in (("date", "Data", 150), ("beach", "Praia", 150),
                                  ("category", "Resíduo", 95), ("action", "Ação", 190),
                                  ("quantity", "Itens", 60), ("points", "Pontos", 70)):
            self.tree.heading(key, text=label)
            self.tree.column(key, width=width, minwidth=55)
        self.tree.pack(fill="both", expand=True, padx=20)
        bottom = tk.Frame(self.history, bg=NAVY, padx=20, pady=13)
        bottom.pack(fill="x")
        ttk.Button(bottom, text="Ver detalhes", command=self._details).pack(side="left")
        ttk.Button(bottom, text="Excluir registro", command=self._delete).pack(side="right")

    def refresh(self):
        summary, _ = self.store.summary()
        for key, widget in self.card_values.items():
            widget.configure(text=str(summary[key]))
        self.refresh_history()

    def refresh_history(self):
        if not hasattr(self, "tree"):
            return
        self.tree.delete(*self.tree.get_children())
        for row in self.store.list(self.filter_beach.get()):
            self.tree.insert("", "end", iid=row["id"], values=(row["created_at"][:16].replace("T", " "),
                row["beach"], row["category"], row["action"], row["quantity"], row["points"]))

    def _selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Histórico", "Selecione um registro na tabela.")
            return None
        return next((r for r in self.store.list() if r["id"] == selected[0]), None)

    def _details(self):
        row = self._selected()
        if row:
            messagebox.showinfo("Detalhes do registro", "\n".join((
                f"Praia: {row['beach']}", f"Data (UTC): {row['created_at'][:19]}",
                f"Resíduo: {row['category']} · {row['quantity']} item(ns)",
                f"Ação: {row['action']}", f"Coordenadas: {row['latitude']}, {row['longitude']}",
                f"Descrição: {row['notes'] or '—'}",
                f"Foto local: {self.store.photos / row['photo'] if row['photo'] else '—'}")))

    def _delete(self):
        row = self._selected()
        if row and messagebox.askyesno("Excluir registro", "Excluir este registro e sua foto local?"):
            self.store.delete(row["id"])
            self.refresh()
            self.status.set("Registro excluído.")

    def _export(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")],
                                            initialfile="riotracker-registros.csv")
        if path:
            try:
                self.store.export_csv(path)
            except OSError as exc:
                messagebox.showerror("Exportação", str(exc))
            else:
                self.status.set("Exportado: " + str(Path(path)))

    def _close(self):
        self.store.close()
        self.destroy()


def main():
    RioTracker().mainloop()
