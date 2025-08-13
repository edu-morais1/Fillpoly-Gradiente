import tkinter as tk
from tkinter import colorchooser
from fillpoly import Poligono, _rgb_to_hex

# Classe para gerenciar a interface e os eventos de desenho
class TelaDesenho:
    def __init__(self, root):
        self.root = root
        self.canvas = tk.Canvas(root, width=800, height=600, bg="gray20")
        self.canvas.grid(row=0, column=0, sticky="nsew")

        self.poligonos = []
        self.poligono_atual = [] # Agora armazenará (x, y, r, g, b)
        self.poligonos_desfeitos = []

        # --- LÓGICA DE COR ATUALIZADA ---
        # Variável que guarda a cor selecionada pelo usuário.
        # Começamos com Ciano (0, 255, 255) como cor padrão.
        self.cor_atual_rgb = (0, 255, 255)

        self.desenhar_arestas = tk.BooleanVar(value=True)
        self.canvas.bind("<Button-1>", self.adicionar_vertice)
        self.canvas.bind("<Button-3>", self.finalizar_poligono)
        self.canvas.bind("<Button-2>", self.selecionar_poligono)
        
        # --- FRAME DE BOTÕES ---
        self.frame_botoes = tk.Frame(root)
        self.frame_botoes.grid(row=0, column=1, sticky="n", padx=10, pady=10)

        # Botão para o usuário escolher a cor do próximo vértice
        self.botao_cor_vertice = tk.Button(self.frame_botoes, text="Escolher Cor do Vértice", command=self.escolher_cor_vertice)
        self.botao_cor_vertice.grid(row=0, column=0, pady=5, sticky="ew")
        
        # Label que funciona como um "mostruário" da cor atual
        self.swatch_cor = tk.Label(self.frame_botoes, text="    ", bg=_rgb_to_hex(*self.cor_atual_rgb))
        self.swatch_cor.grid(row=1, column=0, pady=(0, 10), sticky="ew")

        # Demais botões da interface
        self.botao_limpar = tk.Button(self.frame_botoes, text="Limpar Tela", command=self.limpar_tela)
        self.botao_limpar.grid(row=2, column=0, pady=5, sticky="ew")

        #self.botao_cor_aresta = tk.Button(self.frame_botoes, text="Mudar Cor da Aresta", command=self.alterar_cor_aresta)
        #self.botao_cor_aresta.grid(row=3, column=0, pady=5, sticky="ew")

        self.botao_remover = tk.Button(self.frame_botoes, text="Remover Polígono", command=self.remover_poligono)
        self.botao_remover.grid(row=4, column=0, pady=5, sticky="ew")

        self.check_arestas = tk.Checkbutton(self.frame_botoes, text="Pintar Arestas", variable=self.desenhar_arestas, command=self.atualizar_canvas)
        self.check_arestas.grid(row=5, column=0, pady=5)

        #self.botao_desfazer = tk.Button(self.frame_botoes, text="Desfazer", command=self.desfazer)
        #self.botao_desfazer.grid(row=6, column=0, pady=5, sticky="ew")

        #self.botao_refazer = tk.Button(self.frame_botoes, text="Refazer", command=self.refazer)
        #self.botao_refazer.grid(row=7, column=0, pady=5, sticky="ew")

        self.label_selecao = tk.Label(self.frame_botoes, text="Nenhum Polígono Selecionado", fg="red")
        self.label_selecao.grid(row=8, column=0, pady=10)

    def escolher_cor_vertice(self):
        """Abre o seletor de cores e atualiza a cor atual."""
        # A função askcolor retorna: ((R, G, B), '#RRGGBB') ou (None, None) se cancelado.
        nova_cor = colorchooser.askcolor(title="Escolha a cor do vértice")

        if nova_cor[0]:  # Se o usuário escolheu uma cor (não cancelou)
            self.cor_atual_rgb = nova_cor[0]  # Atualiza o estado com a tupla (R, G, B)
            # Atualiza o fundo do label 'swatch' para dar feedback visual
            self.swatch_cor.config(bg=_rgb_to_hex(*self.cor_atual_rgb))

    def adicionar_vertice(self, event):
        """Adiciona um novo vértice ao polígono atual usando a cor selecionada."""
        # Pega a cor diretamente da variável de estado 'cor_atual_rgb'
        r, g, b = self.cor_atual_rgb
        
        self.poligono_atual.append((event.x, event.y, r, g, b))
        
        # Desenha um ponto no local do vértice para feedback visual
        raio = 4
        cor_hex = _rgb_to_hex(r, g, b)
        self.canvas.create_oval(event.x - raio, event.y - raio, event.x + raio, event.y + raio, fill=cor_hex, outline="white")

    def finalizar_poligono(self, event):
        if len(self.poligono_atual) > 2:
            novo_poligono = Poligono(self.poligono_atual, desenhar_arestas=self.desenhar_arestas.get())
            self.poligonos.append(novo_poligono)
        self.poligono_atual = []
        self.atualizar_canvas()

    def atualizar_canvas(self):
        self.canvas.delete("all")
        for poligono in self.poligonos:
            poligono.preencher(self.canvas)
            poligono.desenhar_arestas = self.desenhar_arestas.get()
            poligono.desenhar(self.canvas)

    def selecionar_poligono(self, event):
        selecionou = False
        for poligono in self.poligonos:
            poligono.selecionado = False
        
        for poligono in reversed(self.poligonos):
            if poligono.dentro_do_poligono(event.x, event.y):
                poligono.selecionado = True
                selecionou = True
                break
        
        if selecionou:
            self.label_selecao.config(text="Polígono Selecionado", fg="green")
        else:
            self.label_selecao.config(text="Nenhum Polígono Selecionado", fg="red")
        
        self.atualizar_canvas()

    def limpar_tela(self):
        self.poligonos.clear()
        self.poligonos_desfeitos.clear()
        self.atualizar_canvas()

    def alterar_cor_aresta(self):
        for poligono in self.poligonos:
            if poligono.selecionado:
                nova_cor_aresta = colorchooser.askcolor(title="Escolha a cor da aresta")[1]
                if nova_cor_aresta:
                    poligono.alterar_cor_aresta(nova_cor_aresta)
        self.atualizar_canvas()

    def remover_poligono(self):
        self.poligonos = [pol for pol in self.poligonos if not pol.selecionado]
        self.label_selecao.config(text="Nenhum polígono selecionado", fg="red")
        self.atualizar_canvas()

    def desfazer(self):
        if self.poligonos:
            self.poligonos_desfeitos.append(self.poligonos.pop())
            self.atualizar_canvas()

    def refazer(self):
        if self.poligonos_desfeitos:
            self.poligonos.append(self.poligonos_desfeitos.pop())
# Função principal
if __name__ == "__main__":
    root = tk.Tk()
    root.title("Fillpoly com Gradiente - Computação Gráfica")
    tela = TelaDesenho(root)
    root.mainloop()
