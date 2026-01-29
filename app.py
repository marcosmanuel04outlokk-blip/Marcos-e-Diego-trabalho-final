import tkinter as tk
from tkinter import ttk, messagebox

from db import init_db
import services


class LoginWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SmartCanteen - Login Funcionário")
        self.geometry("420x220")
        self.resizable(False, False)

        frm = ttk.Frame(self, padding=16)
        frm.pack(fill="both", expand=True)

        ttk.Label(frm, text="Login de Funcionário", font=("Arial", 14, "bold")).pack(anchor="w")
        ttk.Label(frm, text="(Por defeito: username=admin, password=admin)").pack(anchor="w", pady=(4, 12))

        form = ttk.Frame(frm)
        form.pack(fill="x")

        ttk.Label(form, text="Username").grid(row=0, column=0, sticky="w")
        self.username = ttk.Entry(form)
        self.username.grid(row=0, column=1, sticky="ew", pady=6)

        ttk.Label(form, text="Password").grid(row=1, column=0, sticky="w")
        self.password = ttk.Entry(form, show="*")
        self.password.grid(row=1, column=1, sticky="ew", pady=6)

        form.columnconfigure(1, weight=1)

        btns = ttk.Frame(frm)
        btns.pack(fill="x", pady=(14, 0))
        ttk.Button(btns, text="Entrar", command=self.do_login).pack(side="right")

        self.username.insert(0, "admin")
        self.password.focus_set()

        self.bind("<Return>", lambda e: self.do_login())

    def do_login(self):
        user = services.login_funcionario(self.username.get(), self.password.get())
        if not user:
            messagebox.showerror("Erro", "Credenciais inválidas")
            return
        self.destroy()
        MainWindow(user).mainloop()


class MainWindow(tk.Tk):
    def __init__(self, funcionario):
        super().__init__()
        self.funcionario = funcionario
        self.title(f"SmartCanteen - {funcionario.nome}")
        self.geometry("1050x650")

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True)

        self.tab_students = ttk.Frame(self.notebook, padding=10)
        self.tab_meals = ttk.Frame(self.notebook, padding=10)
        self.tab_topups = ttk.Frame(self.notebook, padding=10)
        self.tab_purchases = ttk.Frame(self.notebook, padding=10)
        self.tab_reports = ttk.Frame(self.notebook, padding=10)

        self.notebook.add(self.tab_students, text="Estudantes")
        self.notebook.add(self.tab_meals, text="Refeições")
        self.notebook.add(self.tab_topups, text="Carregamentos")
        self.notebook.add(self.tab_purchases, text="Compras")
        self.notebook.add(self.tab_reports, text="Relatórios")

        self._build_students_tab()
        self._build_meals_tab()
        self._build_topups_tab()
        self._build_purchases_tab()
        self._build_reports_tab()

        self.refresh_all()

    # ---------- common ----------

    def refresh_all(self):
        self.refresh_students()
        self.refresh_meals()
        self.refresh_meals_today_in_purchase()
        self.refresh_reports()

    # ---------- Students ----------

    def _build_students_tab(self):
        top = ttk.Frame(self.tab_students)
        top.pack(fill="x")

        ttk.Label(top, text="Gestão de Estudantes", font=("Arial", 12, "bold")).pack(side="left")
        ttk.Button(top, text="Atualizar", command=self.refresh_students).pack(side="right")

        form = ttk.LabelFrame(self.tab_students, text="Novo / Editar", padding=10)
        form.pack(fill="x", pady=10)

        self.stu_id = tk.StringVar()
        self.stu_nome = tk.StringVar()
        self.stu_numero = tk.StringVar()
        self.stu_curso = tk.StringVar()
        self.stu_email = tk.StringVar()

        fields = [
            ("ID", self.stu_id),
            ("Nome", self.stu_nome),
            ("Número", self.stu_numero),
            ("Curso", self.stu_curso),
            ("Email", self.stu_email),
        ]

        for i, (label, var) in enumerate(fields):
            ttk.Label(form, text=label).grid(row=i // 3, column=(i % 3) * 2, sticky="w", padx=(0, 6), pady=4)
            e = ttk.Entry(form, textvariable=var)
            e.grid(row=i // 3, column=(i % 3) * 2 + 1, sticky="ew", padx=(0, 16), pady=4)
            if label == "ID":
                e.configure(state="readonly")

        form.columnconfigure(1, weight=1)
        form.columnconfigure(3, weight=1)
        form.columnconfigure(5, weight=1)

        btns = ttk.Frame(form)
        btns.grid(row=2, column=0, columnspan=6, sticky="e", pady=(8, 0))
        ttk.Button(btns, text="Limpar", command=self.clear_student_form).pack(side="right", padx=6)
        ttk.Button(btns, text="Remover", command=self.delete_student).pack(side="right", padx=6)
        ttk.Button(btns, text="Guardar", command=self.save_student).pack(side="right", padx=6)

        table = ttk.Frame(self.tab_students)
        table.pack(fill="both", expand=True)

        cols = ("id", "nome", "numero", "curso", "email", "saldo")
        self.students_tree = ttk.Treeview(table, columns=cols, show="headings", height=12)
        for c, w in [("id", 60), ("nome", 200), ("numero", 110), ("curso", 120), ("email", 200), ("saldo", 90)]:
            self.students_tree.heading(c, text=c.upper())
            self.students_tree.column(c, width=w, anchor="w")
        self.students_tree.pack(side="left", fill="both", expand=True)

        sb = ttk.Scrollbar(table, orient="vertical", command=self.students_tree.yview)
        self.students_tree.configure(yscroll=sb.set)
        sb.pack(side="right", fill="y")

        self.students_tree.bind("<<TreeviewSelect>>", self.on_student_select)

    def refresh_students(self):
        for i in self.students_tree.get_children():
            self.students_tree.delete(i)
        for u in services.listar_estudantes():
            self.students_tree.insert("", "end", values=(u.id, u.nome, u.numero, u.curso_departamento, u.email, f"{u.saldo:.2f}"))

    def on_student_select(self, _evt=None):
        sel = self.students_tree.selection()
        if not sel:
            return
        vals = self.students_tree.item(sel[0], "values")
        self.stu_id.set(vals[0])
        self.stu_nome.set(vals[1])
        self.stu_numero.set(vals[2])
        self.stu_curso.set(vals[3])
        self.stu_email.set(vals[4])

    def clear_student_form(self):
        self.stu_id.set("")
        self.stu_nome.set("")
        self.stu_numero.set("")
        self.stu_curso.set("")
        self.stu_email.set("")

    def save_student(self):
        try:
            if not self.stu_nome.get().strip() or not self.stu_numero.get().strip():
                messagebox.showerror("Erro", "Nome e Número são obrigatórios")
                return

            if self.stu_id.get().strip():
                services.atualizar_estudante(
                    int(self.stu_id.get()),
                    self.stu_nome.get(),
                    self.stu_numero.get(),
                    self.stu_curso.get(),
                    self.stu_email.get(),
                )
            else:
                services.criar_estudante(
                    self.stu_nome.get(),
                    self.stu_numero.get(),
                    self.stu_curso.get(),
                    self.stu_email.get(),
                    0.0,
                )

            self.refresh_students()
            self.refresh_reports()
            messagebox.showinfo("OK", "Guardado com sucesso")
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def delete_student(self):
        if not self.stu_id.get().strip():
            messagebox.showwarning("Atenção", "Selecione um estudante")
            return
        if not messagebox.askyesno("Confirmar", "Remover estudante? (apaga compras/carregamentos) "):
            return
        try:
            services.remover_estudante(int(self.stu_id.get()))
            self.clear_student_form()
            self.refresh_all()
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    # ---------- Meals ----------

    def _build_meals_tab(self):
        top = ttk.Frame(self.tab_meals)
        top.pack(fill="x")
        ttk.Label(top, text="Gestão de Refeições", font=("Arial", 12, "bold")).pack(side="left")
        ttk.Button(top, text="Atualizar", command=self.refresh_meals).pack(side="right")

        form = ttk.LabelFrame(self.tab_meals, text="Novo / Editar", padding=10)
        form.pack(fill="x", pady=10)

        self.meal_id = tk.StringVar()
        self.meal_nome = tk.StringVar()
        self.meal_cat = tk.StringVar()
        self.meal_preco = tk.StringVar()
        self.meal_qtd = tk.StringVar()

        fields = [
            ("ID", self.meal_id),
            ("Nome", self.meal_nome),
            ("Categoria", self.meal_cat),
            ("Preço", self.meal_preco),
            ("Qtd diária", self.meal_qtd),
        ]

        for i, (label, var) in enumerate(fields):
            ttk.Label(form, text=label).grid(row=0, column=i * 2, sticky="w", padx=(0, 6), pady=4)
            e = ttk.Entry(form, textvariable=var)
            e.grid(row=0, column=i * 2 + 1, sticky="ew", padx=(0, 12), pady=4)
            if label == "ID":
                e.configure(state="readonly")

        for i in range(1, 10, 2):
            form.columnconfigure(i, weight=1)

        btns = ttk.Frame(form)
        btns.grid(row=1, column=0, columnspan=10, sticky="e", pady=(8, 0))
        ttk.Button(btns, text="Limpar", command=self.clear_meal_form).pack(side="right", padx=6)
        ttk.Button(btns, text="Repor stock hoje", command=self.reset_today_stock).pack(side="right", padx=6)
        ttk.Button(btns, text="Remover", command=self.delete_meal).pack(side="right", padx=6)
        ttk.Button(btns, text="Guardar", command=self.save_meal).pack(side="right", padx=6)

        table = ttk.Frame(self.tab_meals)
        table.pack(fill="both", expand=True)
        cols = ("id", "nome", "categoria", "preco", "qtd_diaria", "stock_hoje")
        self.meals_tree = ttk.Treeview(table, columns=cols, show="headings", height=14)
        for c, w in [("id", 60), ("nome", 220), ("categoria", 140), ("preco", 90), ("qtd_diaria", 90), ("stock_hoje", 90)]:
            self.meals_tree.heading(c, text=c.upper())
            self.meals_tree.column(c, width=w, anchor="w")
        self.meals_tree.pack(side="left", fill="both", expand=True)

        sb = ttk.Scrollbar(table, orient="vertical", command=self.meals_tree.yview)
        self.meals_tree.configure(yscroll=sb.set)
        sb.pack(side="right", fill="y")

        self.meals_tree.bind("<<TreeviewSelect>>", self.on_meal_select)

    def refresh_meals(self):
        for i in self.meals_tree.get_children():
            self.meals_tree.delete(i)
        meals = services.listar_refeicoes_hoje()
        for m in meals:
            self.meals_tree.insert("", "end", values=(m.id, m.nome, m.categoria, f"{m.preco:.2f}", m.quantidade_diaria, m.stock_hoje))

    def on_meal_select(self, _evt=None):
        sel = self.meals_tree.selection()
        if not sel:
            return
        vals = self.meals_tree.item(sel[0], "values")
        self.meal_id.set(vals[0])
        self.meal_nome.set(vals[1])
        self.meal_cat.set(vals[2])
        self.meal_preco.set(vals[3])
        self.meal_qtd.set(vals[4])

    def clear_meal_form(self):
        self.meal_id.set("")
        self.meal_nome.set("")
        self.meal_cat.set("")
        self.meal_preco.set("")
        self.meal_qtd.set("")

    def save_meal(self):
        try:
            if not self.meal_nome.get().strip() or not self.meal_cat.get().strip():
                messagebox.showerror("Erro", "Nome e Categoria são obrigatórios")
                return
            preco = float(self.meal_preco.get())
            qtd = int(float(self.meal_qtd.get()))

            if self.meal_id.get().strip():
                services.atualizar_refeicao(int(self.meal_id.get()), self.meal_nome.get(), self.meal_cat.get(), preco, qtd)
            else:
                services.criar_refeicao(self.meal_nome.get(), self.meal_cat.get(), preco, qtd)

            self.refresh_meals()
            self.refresh_meals_today_in_purchase()
            self.refresh_reports()
            messagebox.showinfo("OK", "Guardado com sucesso")
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def delete_meal(self):
        if not self.meal_id.get().strip():
            messagebox.showwarning("Atenção", "Selecione uma refeição")
            return
        if not messagebox.askyesno("Confirmar", "Remover refeição? (apaga compras associadas)"):
            return
        try:
            services.remover_refeicao(int(self.meal_id.get()))
            self.clear_meal_form()
            self.refresh_all()
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def reset_today_stock(self):
        if not self.meal_id.get().strip():
            messagebox.showwarning("Atenção", "Selecione uma refeição")
            return
        services.repor_stock_hoje(int(self.meal_id.get()))
        self.refresh_meals()
        self.refresh_meals_today_in_purchase()

    # ---------- Topups ----------

    def _build_topups_tab(self):
        top = ttk.Frame(self.tab_topups)
        top.pack(fill="x")
        ttk.Label(top, text="Carregamentos de Saldo", font=("Arial", 12, "bold")).pack(side="left")

        frm = ttk.Frame(self.tab_topups)
        frm.pack(fill="x", pady=12)

        ttk.Label(frm, text="Estudante (ID)").grid(row=0, column=0, sticky="w")
        self.topup_student_id = ttk.Entry(frm, width=12)
        self.topup_student_id.grid(row=0, column=1, sticky="w", padx=(6, 16))

        ttk.Label(frm, text="Valor").grid(row=0, column=2, sticky="w")
        self.topup_value = ttk.Entry(frm, width=12)
        self.topup_value.grid(row=0, column=3, sticky="w", padx=(6, 16))

        ttk.Button(frm, text="Carregar", command=self.do_topup).grid(row=0, column=4, sticky="w")

        hint = ttk.Label(self.tab_topups, text="Dica: vai ao separador Estudantes para veres o ID.")
        hint.pack(anchor="w", pady=(0, 10))

        # simple movements list (last 50)
        cols = ("id", "estudante", "valor", "data", "funcionario")
        self.topups_tree = ttk.Treeview(self.tab_topups, columns=cols, show="headings", height=18)
        for c, w in [("id", 60), ("estudante", 220), ("valor", 100), ("data", 110), ("funcionario", 220)]:
            self.topups_tree.heading(c, text=c.upper())
            self.topups_tree.column(c, width=w, anchor="w")
        self.topups_tree.pack(fill="both", expand=True)

        ttk.Button(self.tab_topups, text="Atualizar lista", command=self.refresh_topups).pack(anchor="e", pady=8)

    def refresh_topups(self):
        for i in self.topups_tree.get_children():
            self.topups_tree.delete(i)
        # Query directly for convenience
        import sqlite3
        from db import connect
        conn = connect()
        try:
            rows = conn.execute(
                """SELECT c.id, u.nome AS estudante, c.valor, c.data, f.nome AS funcionario
                   FROM carregamento c
                   JOIN utilizador u ON u.id=c.id_utilizador
                   LEFT JOIN utilizador f ON f.id=c.funcionario_id
                   ORDER BY c.id DESC
                   LIMIT 50"""
            ).fetchall()
            for r in rows:
                self.topups_tree.insert("", "end", values=(r[0], r[1], f"{float(r[2]):.2f}", r[3], r[4] or ""))
        finally:
            conn.close()

    def do_topup(self):
        try:
            sid = int(self.topup_student_id.get())
            val = float(self.topup_value.get())
        except Exception:
            messagebox.showerror("Erro", "ID/Valor inválidos")
            return

        ok, msg = services.carregar_saldo(sid, val, self.funcionario.id)
        if ok:
            messagebox.showinfo("OK", msg)
            self.refresh_students()
            self.refresh_reports()
            self.refresh_topups()
        else:
            messagebox.showerror("Erro", msg)

    # ---------- Purchases ----------

    def _build_purchases_tab(self):
        top = ttk.Frame(self.tab_purchases)
        top.pack(fill="x")
        ttk.Label(top, text="Compras de Refeições", font=("Arial", 12, "bold")).pack(side="left")

        frm = ttk.Frame(self.tab_purchases)
        frm.pack(fill="x", pady=12)

        ttk.Label(frm, text="Estudante (ID)").grid(row=0, column=0, sticky="w")
        self.buy_student_id = ttk.Entry(frm, width=12)
        self.buy_student_id.grid(row=0, column=1, sticky="w", padx=(6, 16))

        ttk.Label(frm, text="Refeição (hoje)").grid(row=0, column=2, sticky="w")
        self.buy_meal_combo = ttk.Combobox(frm, state="readonly", width=40)
        self.buy_meal_combo.grid(row=0, column=3, sticky="w", padx=(6, 16))

        ttk.Label(frm, text="Qtd").grid(row=0, column=4, sticky="w")
        self.buy_qty = ttk.Entry(frm, width=6)
        self.buy_qty.grid(row=0, column=5, sticky="w", padx=(6, 16))
        self.buy_qty.insert(0, "1")

        ttk.Button(frm, text="Comprar", command=self.do_buy).grid(row=0, column=6, sticky="w")

        cols = ("id", "estudante", "refeicao", "qtd", "data")
        self.buys_tree = ttk.Treeview(self.tab_purchases, columns=cols, show="headings", height=18)
        for c, w in [("id", 60), ("estudante", 220), ("refeicao", 260), ("qtd", 60), ("data", 110)]:
            self.buys_tree.heading(c, text=c.upper())
            self.buys_tree.column(c, width=w, anchor="w")
        self.buys_tree.pack(fill="both", expand=True)
        ttk.Button(self.tab_purchases, text="Atualizar lista", command=self.refresh_buys).pack(anchor="e", pady=8)

    def refresh_meals_today_in_purchase(self):
        meals = services.listar_refeicoes_hoje()
        self._meal_map = {f"{m.nome} | {m.categoria} | {m.preco:.2f} | stock:{m.stock_hoje}": m.id for m in meals}
        self.buy_meal_combo["values"] = list(self._meal_map.keys())
        if meals and not self.buy_meal_combo.get():
            self.buy_meal_combo.current(0)

    def refresh_buys(self):
        for i in self.buys_tree.get_children():
            self.buys_tree.delete(i)
        from db import connect
        conn = connect()
        try:
            rows = conn.execute(
                """SELECT c.id, u.nome, r.nome, c.quantidade, c.data
                   FROM compra c
                   JOIN utilizador u ON u.id=c.id_utilizador
                   JOIN refeicao r ON r.id=c.id_refeicao
                   ORDER BY c.id DESC
                   LIMIT 50"""
            ).fetchall()
            for r in rows:
                self.buys_tree.insert("", "end", values=(r[0], r[1], r[2], r[3], r[4]))
        finally:
            conn.close()

    def do_buy(self):
        try:
            sid = int(self.buy_student_id.get())
            qty = int(self.buy_qty.get())
        except Exception:
            messagebox.showerror("Erro", "ID/Qtd inválidos")
            return

        label = self.buy_meal_combo.get()
        if not label or label not in self._meal_map:
            messagebox.showerror("Erro", "Selecione uma refeição")
            return

        meal_id = self._meal_map[label]
        ok, msg = services.comprar_refeicao(sid, meal_id, qty)
        if ok:
            messagebox.showinfo("OK", msg)
            self.refresh_students()
            self.refresh_meals()
            self.refresh_meals_today_in_purchase()
            self.refresh_reports()
            self.refresh_buys()
        else:
            messagebox.showerror("Erro", msg)

    # ---------- Reports ----------

    def _build_reports_tab(self):
        top = ttk.Frame(self.tab_reports)
        top.pack(fill="x")
        ttk.Label(top, text="Relatórios", font=("Arial", 12, "bold")).pack(side="left")
        ttk.Button(top, text="Atualizar", command=self.refresh_reports).pack(side="right")

        self.report_box = tk.Text(self.tab_reports, height=30)
        self.report_box.pack(fill="both", expand=True)

    def refresh_reports(self):
        self.report_box.delete("1.0", "end")
        self.report_box.insert("end", "=== Refeições mais vendidas ===\n")
        for r in services.relatorio_refeicoes_mais_vendidas():
            self.report_box.insert("end", f"- {r['nome']} ({r['categoria']}): {r['total_vendido'] or 0}\n")

        self.report_box.insert("end", "\n=== Total de compras por estudante ===\n")
        for r in services.relatorio_compras_por_estudante():
            self.report_box.insert("end", f"- {r['nome']} ({r['numero']}): compras={r['total_compras']} itens={r['total_itens']}\n")

        self.report_box.insert("end", "\n=== Vendas por categoria ===\n")
        for r in services.relatorio_vendas_por_categoria():
            self.report_box.insert("end", f"- {r['categoria']}: itens={r['total_itens']} valor={float(r['total_valor']):.2f}\n")

        self.report_box.insert("end", "\n=== Movimentos diários ===\n")
        for r in services.relatorio_movimentos_diarios():
            self.report_box.insert(
                "end",
                f"- {r['data']}: carregamentos={r['total_carregamentos']} (CV$ {float(r['valor_carregado']):.2f}) | "
                f"compras={r['total_compras']} (CV$ {float(r['valor_vendido']):.2f})\n",
            )


def main():
    init_db()
    LoginWindow().mainloop()


if __name__ == "__main__":
    main()
