import requests
import tkinter as tk
from tkinter import ttk, messagebox

# Cores do Tema (Estilo Dark/Academia)
COLOR_BG = "#2c3e50"        # Fundo principal (Cinza azulado)
COLOR_SIDEBAR = "#34495e"   # Fundo do carrinho
COLOR_ACCENT = "#e67e22"    # Laranja (Botões principais)
COLOR_TEXT = "#ecf0f1"      # Texto claro
COLOR_CARD = "#465c71"      # Fundo dos cartões de produto

SERVER_URL = "http://localhost:8000"

class LojaApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Iron Pump - Suplementos")
        self.geometry("1000x600")
        self.configure(bg=COLOR_BG)

        # Variáveis de estado
        self.cart_items = [] 

        # Configuração de Estilo (TTK)
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.style.configure("TLabel", background=COLOR_BG, foreground=COLOR_TEXT, font=("Helvetica", 10))
        self.style.configure("TButton", font=("Helvetica", 10, "bold"), background=COLOR_ACCENT, foreground="white", borderwidth=0)
        self.style.map("TButton", background=[('active', '#d35400')]) # Cor ao passar o mouse

        self.create_widgets()
        self.load_products_from_server()

    def create_widgets(self):
        # --- Layout Principal (Divisão Esquerda/Direita) ---
        
        # Frame Esquerdo: Loja e Produtos
        self.frame_store = tk.Frame(self, bg=COLOR_BG)
        self.frame_store.pack(side="left", fill="both", expand=True, padx=10, pady=10)

        # Cabeçalho da Loja
        lbl_title = tk.Label(self.frame_store, text="CATÁLOGO DE PRODUTOS", font=("Arial", 18, "bold"), bg=COLOR_BG, fg=COLOR_ACCENT)
        lbl_title.pack(pady=(0, 10), anchor="w")

        # Botão Atualizar e Adicionar Novo
        frame_actions = tk.Frame(self.frame_store, bg=COLOR_BG)
        frame_actions.pack(fill="x", pady=5)
        
        btn_refresh = tk.Button(frame_actions, text="↻ Atualizar Loja", command=self.load_products_from_server, bg="#7f8c8d", fg="white", relief="flat")
        btn_refresh.pack(side="left", padx=5)

        btn_new_prod = tk.Button(frame_actions, text="+ Novo Produto na Loja", command=self.show_add_product_window, bg="#27ae60", fg="white", relief="flat")
        btn_new_prod.pack(side="left", padx=5)

        # Área de Scroll para os produtos
        self.canvas_products = tk.Canvas(self.frame_store, bg=COLOR_BG, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self.frame_store, orient="vertical", command=self.canvas_products.yview)
        self.scrollable_frame = tk.Frame(self.canvas_products, bg=COLOR_BG)

        self.scrollable_frame.bind("<Configure>", lambda e: self.canvas_products.configure(scrollregion=self.canvas_products.bbox("all")))
        self.canvas_products.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas_products.configure(yscrollcommand=self.scrollbar.set)

        self.canvas_products.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        # --- Frame Direito: Carrinho de Compras ---
        self.frame_cart = tk.Frame(self, bg=COLOR_SIDEBAR, width=300)
        self.frame_cart.pack(side="right", fill="y", padx=0, pady=0)
        self.frame_cart.pack_propagate(False) # Mantém a largura fixa

        tk.Label(self.frame_cart, text="SEU CARRINHO", font=("Arial", 14, "bold"), bg=COLOR_SIDEBAR, fg="white").pack(pady=20)

        # Lista de itens do carrinho (Listbox)
        self.cart_listbox = tk.Listbox(self.frame_cart, bg="#ecf0f1", fg="#2c3e50", font=("Courier", 10), bd=0, highlightthickness=0)
        self.cart_listbox.pack(fill="both", expand=True, padx=10, pady=5)

        # Botão remover item
        btn_remove = tk.Button(self.frame_cart, text="Remover Selecionado", command=self.remove_from_cart, bg="#c0392b", fg="white", relief="flat")
        btn_remove.pack(pady=5, padx=10, fill="x")

        # Total e Finalizar
        self.lbl_total = tk.Label(self.frame_cart, text="Total: R$ 0.00", font=("Arial", 16, "bold"), bg=COLOR_SIDEBAR, fg=COLOR_ACCENT)
        self.lbl_total.pack(pady=20)

        btn_checkout = tk.Button(self.frame_cart, text="FINALIZAR COMPRA", font=("Arial", 12, "bold"), command=self.checkout, bg=COLOR_ACCENT, fg="white", relief="flat", pady=10)
        btn_checkout.pack(side="bottom", fill="x", padx=10, pady=20)

    def load_products_from_server(self):
        # Limpa os produtos atuais da tela
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        try:
            response = requests.get(f"{SERVER_URL}/products")
            if response.status_code == 200:
                products = response.json()
                for prod in products:
                    self.create_product_card(prod)
            else:
                messagebox.showerror("Erro", "Erro ao buscar produtos.")
        except Exception as e:
            messagebox.showerror("Erro Conexão", f"O servidor está offline?\nErro: {e}")

    def create_product_card(self, product):
        # Cria um "Cartão" visual para cada produto
        card = tk.Frame(self.scrollable_frame, bg=COLOR_CARD, bd=1, relief="solid", padx=10, pady=10)
        card.pack(fill="x", pady=5, padx=5)

        # Informações (Nome e Preço na mesma linha)
        header = tk.Frame(card, bg=COLOR_CARD)
        header.pack(fill="x")
        
        tk.Label(header, text=product['name'], font=("Arial", 12, "bold"), bg=COLOR_CARD, fg="white").pack(side="left")
        tk.Label(header, text=f"R$ {product['price']:.2f}", font=("Arial", 12, "bold"), bg=COLOR_CARD, fg="#2ecc71").pack(side="right")

        # Descrição
        tk.Label(card, text=product['description'], font=("Arial", 9), bg=COLOR_CARD, fg="#bdc3c7", wraplength=400, justify="left").pack(anchor="w", pady=5)

        # Botão Adicionar
        btn_add = tk.Button(card, text="Adicionar ao Carrinho", command=lambda p=product: self.add_to_cart(p), 
                            bg=COLOR_ACCENT, fg="white", font=("Arial", 9, "bold"), relief="flat")
        btn_add.pack(anchor="e")

    def add_to_cart(self, product):
        self.cart_items.append(product)
        self.update_cart_view()

    def remove_from_cart(self):
        selection = self.cart_listbox.curselection()
        if selection:
            index = selection[0]
            del self.cart_items[index]
            self.update_cart_view()
        else:
            messagebox.showwarning("Aviso", "Selecione um item na lista para remover.")

    def update_cart_view(self):
        self.cart_listbox.delete(0, tk.END)
        total = 0.0
        for item in self.cart_items:
            self.cart_listbox.insert(tk.END, f"{item['name']:<20} R$ {item['price']:.2f}")
            total += item['price']
        
        self.lbl_total.config(text=f"Total: R$ {total:.2f}")

    def checkout(self):
        if not self.cart_items:
            messagebox.showwarning("Carrinho Vazio", "Adicione produtos antes de finalizar.")
            return
        
        total = sum(item['price'] for item in self.cart_items)
        messagebox.showinfo("Sucesso", f"Compra finalizada!\nValor pago: R$ {total:.2f}")
        self.cart_items = []
        self.update_cart_view()

    def show_add_product_window(self):
        # Janela Pop-up (Toplevel) estilizada
        win = tk.Toplevel(self)
        win.title("Novo Produto")
        win.geometry("400x300")
        win.configure(bg=COLOR_BG)

        def save():
            name = entry_name.get()
            try:
                price = float(entry_price.get())
            except ValueError:
                messagebox.showerror("Erro", "Preço deve ser um número.")
                return
            desc = entry_desc.get()

            if name and desc:
                payload = {"name": name, "price": price, "description": desc}
                try:
                    res = requests.post(f"{SERVER_URL}/products", json=payload)
                    if res.status_code == 200:
                        messagebox.showinfo("Sucesso", "Produto criado na loja!")
                        self.load_products_from_server()
                        win.destroy()
                except:
                    messagebox.showerror("Erro", "Falha ao conectar ao servidor.")
            else:
                messagebox.showwarning("Erro", "Preencha todos os campos.")

        # Campos
        tk.Label(win, text="Nome:", bg=COLOR_BG, fg="white").pack(pady=5)
        entry_name = tk.Entry(win); entry_name.pack()
        
        tk.Label(win, text="Preço:", bg=COLOR_BG, fg="white").pack(pady=5)
        entry_price = tk.Entry(win); entry_price.pack()

        tk.Label(win, text="Descrição:", bg=COLOR_BG, fg="white").pack(pady=5)
        entry_desc = tk.Entry(win); entry_desc.pack()

        tk.Button(win, text="Salvar Produto", command=save, bg=COLOR_ACCENT, fg="white").pack(pady=20)

if __name__ == "__main__":
    app = LojaApp()
    app.mainloop()