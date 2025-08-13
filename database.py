import sqlite3

class Database:

    def __init__(self, db_file="loja_pecas.db"):
        try:
            self.conn = sqlite3.connect(db_file)
            self.cursor = self.conn.cursor()
            self.cursor.execute("PRAGMA foreign_keys = ON;")
            self.criar_tabelas()
            self.popular_categorias_iniciais()
        except sqlite3.Error as e:
            print(f"Erro ao conectar ao banco de dados: {e}")
            exit()

    def criar_tabelas(self):
        try:
            self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS categorias (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL UNIQUE
            );
            """)

            self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS pecas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                fabricante TEXT NOT NULL,
                preco REAL NOT NULL,
                estoque INTEGER NOT NULL,
                categoria_id INTEGER,
                FOREIGN KEY (categoria_id) REFERENCES categorias (id) ON DELETE SET NULL
            );
            """)
            self.conn.commit()
        except sqlite3.Error as e:
            print(f"Erro ao criar tabelas: {e}")

    def popular_categorias_iniciais(self):
        try:
            self.cursor.execute("SELECT COUNT(*) FROM categorias")
            if self.cursor.fetchone()[0] == 0:
                categorias_iniciais = ['Motor', 'Freios', 'Suspensão', 'Elétrica', 'Transmissão']
                for categoria in categorias_iniciais:
                    self.cursor.execute("INSERT INTO categorias (nome) VALUES (?)", (categoria,))
                self.conn.commit()
        except sqlite3.Error as e:
            print(f"Erro ao popular categorias iniciais: {e}")

    def ver_categorias(self):
        try:
            self.cursor.execute("SELECT * FROM categorias ORDER BY nome")
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Erro ao buscar categorias: {e}")
            return []

    def buscar_categoria_por_nome(self, nome):
        try:
            self.cursor.execute("SELECT id FROM categorias WHERE nome = ?", (nome,))
            resultado = self.cursor.fetchone()
            return resultado[0] if resultado else None
        except sqlite3.Error as e:
            print(f"Erro ao buscar categoria por nome: {e}")
            return None

    def adicionar_peca(self, nome, fabricante, preco, estoque, categoria_id):
        try:
            self.cursor.execute("""
            INSERT INTO pecas (nome, fabricante, preco, estoque, categoria_id)
            VALUES (?, ?, ?, ?, ?)
            """, (nome, fabricante, preco, estoque, categoria_id))
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Erro ao adicionar peça: {e}")
            return False

    def ver_pecas(self):
        try:
            self.cursor.execute("""
            SELECT p.id, p.nome, p.fabricante, p.preco, p.estoque, c.nome as categoria_nome
            FROM pecas p
            LEFT JOIN categorias c ON p.categoria_id = c.id
            ORDER BY p.nome
            """)
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Erro ao visualizar peças: {e}")
            return []

    def atualizar_peca(self, id, nome, fabricante, preco, estoque, categoria_id):
        try:
            self.cursor.execute("""
            UPDATE pecas
            SET nome = ?, fabricante = ?, preco = ?, estoque = ?, categoria_id = ?
            WHERE id = ?
            """, (nome, fabricante, preco, estoque, categoria_id, id))
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Erro ao atualizar peça: {e}")
            return False

    def deletar_peca(self, id):
        try:
            self.cursor.execute("DELETE FROM pecas WHERE id = ?", (id,))
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Erro ao deletar peça: {e}")
            return False
    def __del__(self):

        if self.conn:
            self.conn.close()