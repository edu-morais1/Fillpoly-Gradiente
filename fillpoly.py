import tkinter as tk
from tkinter import colorchooser
import math

def _rgb_to_hex(r, g, b):
    return f"#{int(r):02x}{int(g):02x}{int(b):02x}"

# Classe para representar um Polígono
class Poligono:
    def __init__(self, vertices_rgb, cor="black", cor_aresta="yellow",desenhar_arestas=True):
        self.vertices_rgb = vertices_rgb  # Lista de coordenadas (x, y)
        self.cor_aresta = cor_aresta  # Cor das arestas
        self.selecionado = False
        self.arestas = self.calcular_arestas()
        self.desenhar_arestas = desenhar_arestas

    @property
    def vertices(self):
        # Propriedade para retornar apenas as coordenadas (x, y) para compatibilidade
        return [(v[0], v[1]) for v in self.vertices_rgb]

    def calcular_arestas(self):
        arestas =[]
        # Constrói a lista de arestas com base nos vértices
        n = len(self.vertices_rgb)
        if n == 0:
            return []
        for i in range(n):
            p1 = self.vertices_rgb[i]
            p2 = self.vertices_rgb[(i + 1) % n]#%n para fechar o polígono
            arestas.append((p1, p2))
        return arestas

    def desenhar(self, canvas):
        if len(self.vertices) > 1:
            canvas.create_polygon(
                self.vertices,
                outline=self.cor_aresta if self.desenhar_arestas else '',
                fill= '',
                width=3
            )

    def dentro_do_poligono(self, x, y):
        # Algoritmo de Paridade de Raio para verificar se o ponto (x, y) está dentro do polígono
        n = len(self.vertices)
        dentro = False
        j = n - 1
        for i in range(n):
            xi, yi = self.vertices[i]
            xj, yj = self.vertices[j]
            if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi) + xi):
                dentro = not dentro
            j = i
        return dentro

    def preencher(self, canvas):
        if len(self.vertices_rgb) < 3:
            return

        ymin, ymax = self.encontrar_limites_verticais()

        # Array de listas para armazenar as interseções,(x, r, g, b)
        scanlines = {y: [] for y in range(ymin, ymax + 1)}
        
        # Calcular as interseções de cada aresta com as scanlines
        for p1, p2 in self.arestas:
            self.processar_aresta(p1, p2, scanlines)

        # 2. INTERPOLAÇÃO HORIZONTAL (PIXEL A PIXEL)
        for y in range(ymin, ymax):
            intersecoes = scanlines.get(y, [])
            if len(intersecoes) > 1:
                intersecoes.sort() # Ordena pelas coordenadas x
                
                # Preenche entre pares de interseções
                for i in range(0, len(intersecoes) - 1, 2):
                    x_esq, r_esq, g_esq, b_esq = intersecoes[i]
                    x_dir, r_dir, g_dir, b_dir = intersecoes[i+1]

                    dx = x_dir - x_esq
                    if dx == 0: continue

                    # Calcula a variação da cor por pixel no eixo x
                    dr_dx = (r_dir - r_esq) / dx
                    dg_dx = (g_dir - g_esq) / dx
                    db_dx = (b_dir - b_esq) / dx

                    # Itera de x_esq a x_dir para pintar cada pixel
                    for x_pixel in range(math.ceil(x_esq), math.floor(x_dir) + 1):
                        # Calcula a cor do pixel atual
                        fator = x_pixel - x_esq
                        r_pixel = r_esq + fator * dr_dx
                        g_pixel = g_esq + fator * dg_dx
                        b_pixel = b_esq + fator * db_dx
                        
                        cor_hex = _rgb_to_hex(r_pixel, g_pixel, b_pixel)
                        canvas.create_line(x_pixel, y, x_pixel + 1, y, fill=cor_hex)

    def processar_aresta(self, p1, p2,scanlines):
        # p1 e p2 são tuplas (x, y, r, g, b)
        x1, y1, r1, g1, b1 = p1
        x2, y2, r2, g2, b2 = p2

        if y1 > y2: # Garante que p1 é o ponto com menor y
            x1, y1, r1, g1, b1, x2, y2, r2, g2, b2 = x2, y2, r2, g2, b2, x1, y1, r1, g1, b1
        
        if y1 == y2: # Ignora arestas horizontais
            return

        dy = y2 - y1
        
        # Calcula a variação de x e de cada cor por unidade de y
        dx_dy = (x2 - x1) / dy
        dr_dy = (r2 - r1) / dy
        dg_dy = (g2 - g1) / dy
        db_dy = (b2 - b1) / dy

        # Interpola para cada scanline que a aresta cruza
        x_atual, r_atual, g_atual, b_atual = x1, r1, g1, b1
        for y in range(y1, y2):
            scanlines[y].append((x_atual, r_atual, g_atual, b_atual))
            x_atual += dx_dy
            r_atual += dr_dy
            g_atual += dg_dy
            b_atual += db_dy

    def encontrar_limites_verticais(self):
        # Encontra ymin e ymax dos vértices
        ys = [v[1] for v in self.vertices_rgb]#
        return min(ys), max(ys)

    def alterar_cor_aresta(self, nova_cor_aresta):
        self.cor_aresta = nova_cor_aresta
