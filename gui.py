import tkinter as tk
from tkinter import ttk, messagebox
from database import Database

class App:
    def __init__(self, master):
        self.master = master
        self.master.title("Sistema de Gestão - Loja de Peças")
        self.master.geometry("950x600")

        self.db = Database()

        frame_form = tk.Frame(self.master, padx=10, pady=10)
        frame_form.pack(pady=10)

        frame_botoes = tk.Frame(self.master, padx=10, pady=10)
        frame_botoes.pack(pady=5)

        frame_lista = tk.Frame(self.master, padx=10, pady=10)
        frame_lista.pack(fill="both", expand=True)

        tk.Label(frame_form, text="Nome da Peça:", font=("Arial", 12)).grid(row=0, column=0, padx=5, pady=5, sticky='w')
        self.entry_nome = tk.Entry(frame_form, width=30, font=("Arial", 12))
        self.entry_nome.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(frame_form, text="Fabricante:", font=("Arial", 12)).grid(row=0, column=2, padx=5, pady=5, sticky='w')
        self.entry_fabricante = tk.Entry(frame_form, width=30, font=("Arial", 12))
        self.entry_fabricante.grid(row=0, column=3, padx=5, pady=5)

        tk.Label(frame_form, text="Preço (R$):", font=("Arial", 12)).grid(row=1, column=0, padx=5, pady=5, sticky='w')
        self.entry_preco = tk.Entry(frame_form, width=15, font=("Arial", 12))
        self.entry_preco.grid(row=1, column=1, padx=5, pady=5, sticky='w')

        tk.Label(frame_form, text="Estoque:", font=("Arial", 12)).grid(row=1, column=2, padx=5, pady=5, sticky='w')
        self.entry_estoque = tk.Entry(frame_form, width=15, font=("Arial", 12))
        self.entry_estoque.grid(row=1, column=3, padx=5, pady=5, sticky='w')
        
        tk.Label(frame_form, text="Categoria:", font=("Arial", 12)).grid(row=2, column=0, padx=5, pady=5, sticky='w')
        self.combo_categorias = ttk.Combobox(frame_form, width=28, font=("Arial", 12), state="readonly")
        self.combo_categorias.grid(row=2, column=1, padx=5, pady=5)
        self.carregar_categorias()

        self.btn_adicionar = tk.Button(frame_botoes, text="Adicionar Peça", command=self.adicionar_peca, font=("Arial", 11), bg="#4CAF50", fg="white", width=15)
        self.btn_adicionar.grid(row=0, column=0, padx=10)

        self.btn_atualizar = tk.Button(frame_botoes, text="Atualizar Peça", command=self.atualizar_peca, font=("Arial", 11), bg="#2196F3", fg="white", width=15)
        self.btn_atualizar.grid(row=0, column=1, padx=10)

        self.btn_deletar = tk.Button(frame_botoes, text="Excluir Peça", command=self.deletar_peca, font=("Arial", 11), bg="#f44336", fg="white", width=15)
        self.btn_deletar.grid(row=0, column=2, padx=10)
        
        self.btn_limpar = tk.Button(frame_botoes, text="Limpar Campos", command=self.limpar_campos, font=("Arial", 11), width=15)
        self.btn_limpar.grid(row=0, column=3, padx=10)
        
        colunas = ('id', 'nome', 'fabricante', 'preco', 'estoque', 'categoria')
        self.tree = ttk.Treeview(frame_lista, columns=colunas, show='headings')
        
        self.tree.heading('id', text='ID')
        self.tree.heading('nome', text='Nome da Peça')
        self.tree.heading('fabricante', text='Fabricante')
        self.tree.heading('preco', text='Preço (R$)')
        self.tree.heading('estoque', text='Estoque')
        self.tree.heading('categoria', text='Categoria')

        self.tree.column('id', width=40, anchor='center')
        self.tree.column('nome', width=250)
        self.tree.column('fabricante', width=200)
        self.tree.column('preco', width=100, anchor='e')
        self.tree.column('estoque', width=80, anchor='center')
        self.tree.column('categoria', width=150)
        
        scrollbar = ttk.Scrollbar(frame_lista, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind('<<TreeviewSelect>>', self.item_selecionado)

        self.carregar_pecas()

    def carregar_categorias(self):
        categorias = self.db.ver_categorias()
        nomes_categorias = [cat[1] for cat in categorias]
        self.combo_categorias['values'] = nomes_categorias

    def carregar_pecas(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        
        pecas = self.db.ver_pecas()
        for peca in pecas:
            preco_formatado = f"{peca[3]:.2f}".replace('.', ',')
            dados_peca = peca[:3] + (preco_formatado,) + peca[4:]
            self.tree.insert('', 'end', values=dados_peca)
    
    def validar_campos(self):
        nome = self.entry_nome.get()
        fabricante = self.entry_fabricante.get()
        preco_str = self.entry_preco.get().replace(',', '.')
        estoque_str = self.entry_estoque.get()
        categoria = self.combo_categorias.get()

        if not all([nome, fabricante, preco_str, estoque_str, categoria]):
            messagebox.showerror("Erro de Validação", "Todos os campos são obrigatórios.")
            return None
        
        try:
            preco = float(preco_str)
            estoque = int(estoque_str)
            if preco < 0 or estoque < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Erro de Validação", "Preço e Estoque devem ser números positivos.")
            return None
            
        categoria_id = self.db.buscar_categoria_por_nome(categoria)
        if categoria_id is None:
            messagebox.showerror("Erro de Validação", "Categoria inválida selecionada.")
            return None

        return nome, fabricante, preco, estoque, categoria_id

    def adicionar_peca(self):
        dados_validos = self.validar_campos()
        if dados_validos:
            nome, fabricante, preco, estoque, categoria_id = dados_validos
            if self.db.adicionar_peca(nome, fabricante, preco, estoque, categoria_id):
                messagebox.showinfo("Sucesso", "Peça adicionada com sucesso!")
                self.carregar_pecas()
                self.limpar_campos()
            else:
                messagebox.showerror("Erro de Banco de Dados", "Não foi possível adicionar a peça.")

    def atualizar_peca(self):
        selecionado = self.tree.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Selecione uma peça para atualizar.")
            return

        dados_validos = self.validar_campos()
        if dados_validos:
            id_peca = self.tree.item(selecionado[0])['values'][0]
            nome, fabricante, preco, estoque, categoria_id = dados_validos
            
            if self.db.atualizar_peca(id_peca, nome, fabricante, preco, estoque, categoria_id):
                messagebox.showinfo("Sucesso", "Peça atualizada com sucesso!")
                self.carregar_pecas()
                self.limpar_campos()
            else:
                messagebox.showerror("Erro de Banco de Dados", "Não foi possível atualizar a peça.")

    def deletar_peca(self):
        selecionado = self.tree.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Selecione uma peça para excluir.")
            return
        
        id_peca = self.tree.item(selecionado[0])['values'][0]
        nome_peca = self.tree.item(selecionado[0])['values'][1]

        if messagebox.askyesno("Confirmar Exclusão", f"Tem certeza que deseja excluir a peça '{nome_peca}'?"):
            if self.db.deletar_peca(id_peca):
                messagebox.showinfo("Sucesso", "Peça excluída com sucesso!")
                self.carregar_pecas()
                self.limpar_campos()
            else:
                messagebox.showerror("Erro de Banco de Dados", "Não foi possível excluir a peça.")

    def limpar_campos(self):
        self.entry_nome.delete(0, 'end')
        self.entry_fabricante.delete(0, 'end')
        self.entry_preco.delete(0, 'end')
        self.entry_estoque.delete(0, 'end')
        self.combo_categorias.set('')
        
        if self.tree.selection():
            self.tree.selection_remove(self.tree.selection()[0])

    def item_selecionado(self, event):
        selecionado = self.tree.selection()
        if not selecionado:
            return

        self.entry_nome.delete(0, 'end')
        self.entry_fabricante.delete(0, 'end')
        self.entry_preco.delete(0, 'end')
        self.entry_estoque.delete(0, 'end')

        item = self.tree.item(selecionado[0])['values']
        
        self.entry_nome.insert(0, item[1])
        self.entry_fabricante.insert(0, item[2])
        self.entry_preco.insert(0, str(item[3]).replace(',', '.'))
        self.entry_estoque.insert(0, item[4])
        self.combo_categorias.set(item[5])