#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔═══════════════════════════════════════════════════════════════════╗
║           ANALISADOR COMPLETO DE GRAFOS - CLI                     ║
║  Entrada: Matriz de Adjacência ou Matriz de Incidência            ║
║  Análises: Euler · Hamilton · Conectividade · Planaridade · ...   ║
╚═══════════════════════════════════════════════════════════════════╝

Autor: Gerado para disciplina de Matemática da Computação - FATEC
Dependências: networkx, matplotlib
"""

import sys
import os
import itertools

try:
    import networkx as nx
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    from matplotlib.lines import Line2D
except ImportError:
    print("╔════════════════════════════════════════════════════════════╗")
    print("║  ERRO: Bibliotecas necessárias não encontradas!           ║")
    print("║  Execute: pip install networkx matplotlib                  ║")
    print("╚════════════════════════════════════════════════════════════╝")
    sys.exit(1)


# ═══════════════════════════════════════════════════════════════
#  CORES E ESTILOS PARA O TERMINAL
# ═══════════════════════════════════════════════════════════════

class Cores:
    """Códigos ANSI para cores no terminal (Windows 10+ suporta)."""
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"
    CYAN    = "\033[96m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    RED     = "\033[91m"
    MAGENTA = "\033[95m"
    BLUE    = "\033[94m"
    WHITE   = "\033[97m"
    BG_BLUE = "\033[44m"
    BG_GREEN= "\033[42m"
    BG_RED  = "\033[41m"
    UNDERLINE = "\033[4m"


def _habilitar_cores_windows():
    """Habilita suporte a cores ANSI no terminal do Windows."""
    if os.name == 'nt':
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
        except Exception:
            pass

_habilitar_cores_windows()


C = Cores  # atalho


def titulo(texto):
    """Imprime um título estilizado."""
    largura = 63
    print()
    print(f"{C.CYAN}{C.BOLD}{'═' * largura}{C.RESET}")
    print(f"{C.CYAN}{C.BOLD}  {texto.center(largura - 4)}{C.RESET}")
    print(f"{C.CYAN}{C.BOLD}{'═' * largura}{C.RESET}")


def subtitulo(texto):
    """Imprime um subtítulo estilizado."""
    print(f"\n{C.YELLOW}{C.BOLD}  ┌─ {texto}{C.RESET}")
    print(f"{C.YELLOW}  │{C.RESET}")


def resultado(rotulo, valor, cor=C.WHITE):
    """Imprime uma linha de resultado."""
    print(f"{C.YELLOW}  │{C.RESET}  {C.DIM}{rotulo}:{C.RESET} {cor}{valor}{C.RESET}")


def resultado_destaque(rotulo, valor, positivo=True):
    """Imprime um resultado com destaque verde (positivo) ou vermelho (negativo)."""
    cor = C.GREEN if positivo else C.RED
    icone = "✓" if positivo else "✗"
    print(f"{C.YELLOW}  │{C.RESET}  {cor}{C.BOLD}{icone} {rotulo}:{C.RESET} {cor}{valor}{C.RESET}")


def separador():
    print(f"{C.YELLOW}  │{C.RESET}")


def fim_secao():
    print(f"{C.YELLOW}  └{'─' * 58}{C.RESET}")


# ═══════════════════════════════════════════════════════════════
#  LEITURA DE DADOS
# ═══════════════════════════════════════════════════════════════

def ler_inteiro(prompt, minimo=None, maximo=None, padrao=None):
    """Lê um inteiro do terminal com validação e valor padrão opcional."""
    while True:
        try:
            entrada = input(f"{C.BLUE}  ▸ {prompt}: {C.RESET}").strip()
            if entrada == '' and padrao is not None:
                return padrao
            if entrada.lower() == 'q':
                print(f"\n{C.CYAN}  Até mais! 👋{C.RESET}\n")
                sys.exit(0)
            val = int(entrada)
            if minimo is not None and val < minimo:
                print(f"{C.RED}    Erro: valor deve ser >= {minimo}{C.RESET}")
                continue
            if maximo is not None and val > maximo:
                print(f"{C.RED}    Erro: valor deve ser <= {maximo}{C.RESET}")
                continue
            return val
        except ValueError:
            print(f"{C.RED}    Erro: digite um número inteiro válido.{C.RESET}")
        except (KeyboardInterrupt, EOFError):
            print(f"\n{C.CYAN}  Até mais! 👋{C.RESET}\n")
            sys.exit(0)


def ler_linha_inteiros(prompt, qtd_esperada):
    """Lê uma linha de inteiros separados por espaço."""
    while True:
        try:
            entrada = input(f"{C.DIM}    {prompt}: {C.RESET}").strip()
            valores = [int(x) for x in entrada.split()]
            if len(valores) != qtd_esperada:
                print(f"{C.RED}    Erro: esperado {qtd_esperada} valores, recebeu {len(valores)}.{C.RESET}")
                continue
            return valores
        except ValueError:
            print(f"{C.RED}    Erro: todos os valores devem ser inteiros.{C.RESET}")


def ler_matriz_adjacencia():
    """Lê uma matriz de adjacência NxN do terminal."""
    titulo("ENTRADA: MATRIZ DE ADJACÊNCIA")
    
    n = ler_inteiro("Número de vértices", minimo=1, maximo=50)
    v_offset = ler_inteiro("Numeração dos vértices começa em (0 ou 1)", minimo=0, maximo=1)
    
    print(f"\n{C.CYAN}  Insira a matriz {n}x{n} (valores separados por espaço):{C.RESET}")
    
    matriz = []
    for i in range(n):
        linha = ler_linha_inteiros(f"Linha {i + 1}", n)
        matriz.append(linha)
    
    return matriz, n, v_offset


def ler_matriz_incidencia():
    """Lê uma matriz de incidência (vértices x arestas) do terminal."""
    titulo("ENTRADA: MATRIZ DE INCIDÊNCIA")
    
    n = ler_inteiro("Número de vértices", minimo=1, maximo=50)
    m = ler_inteiro("Número de arestas", minimo=0, maximo=200)
    v_offset = ler_inteiro("Numeração dos vértices começa em (0 ou 1)", minimo=0, maximo=1)
    
    print(f"\n{C.CYAN}  Insira a matriz {n}x{m} (vértices x arestas):{C.RESET}")
    print(f"{C.DIM}  (Use 1 para incidência, -1 para arco saindo, 2 para laço){C.RESET}")
    
    matriz_inc = []
    for i in range(n):
        linha = ler_linha_inteiros(f"Vértice {i + 1}", m)
        matriz_inc.append(linha)
    
    # Converter matriz de incidência para matriz de adjacência
    adj = [[0] * n for _ in range(n)]
    
    for j in range(m):  # para cada aresta
        vertices_aresta = []
        laco = False
        for i in range(n):  # para cada vértice
            if matriz_inc[i][j] == 2:
                # Laço
                adj[i][i] += 1
                laco = True
            elif matriz_inc[i][j] != 0:
                vertices_aresta.append(i)
        
        if not laco and len(vertices_aresta) == 2:
            u, v = vertices_aresta
            adj[u][v] += 1
            adj[v][u] += 1
        elif not laco and len(vertices_aresta) > 2:
            # Hiperaresta - conecta todos os pares
            for u, v in itertools.combinations(vertices_aresta, 2):
                adj[u][v] += 1
                adj[v][u] += 1
    
    print(f"\n{C.GREEN}  ✓ Matriz de adjacência gerada a partir da incidência.{C.RESET}")
    
    return adj, n, v_offset


# ═══════════════════════════════════════════════════════════════
#  CONSTRUÇÃO DO GRAFO
# ═══════════════════════════════════════════════════════════════

def construir_grafo(adj_matrix, n):
    """Constrói um grafo NetworkX a partir da matriz de adjacência."""
    G = nx.Graph()
    G.add_nodes_from(range(n))
    
    for i in range(n):
        for j in range(i, n):
            if adj_matrix[i][j] > 0:
                if i == j:
                    G.add_edge(i, j)  # laço
                else:
                    # Suporta multigrafos representados por valores > 1
                    for _ in range(adj_matrix[i][j]):
                        G.add_edge(i, j)
    
    return G


# ═══════════════════════════════════════════════════════════════
#  ANÁLISES DO GRAFO
# ═══════════════════════════════════════════════════════════════

def analisar_graus(adj_matrix, n, v_offset):
    """Analisa os graus de todos os vértices."""
    subtitulo("GRAUS DOS VÉRTICES")
    
    graus = []
    graus_impares = 0
    graus_pares = 0
    grau_min = float('inf')
    grau_max = 0
    soma_graus = 0
    
    for i in range(n):
        grau = sum(adj_matrix[i])
        # Laço contribui com 2 para o grau
        grau += adj_matrix[i][i]  # soma extra pelo laço
        graus.append(grau)
        soma_graus += grau
        
        if grau % 2 == 0:
            graus_pares += 1
        else:
            graus_impares += 1
        
        grau_min = min(grau_min, grau)
        grau_max = max(grau_max, grau)
        
        cor_grau = C.GREEN if grau % 2 == 0 else C.YELLOW
        resultado(f"Vértice {i + v_offset}", f"grau = {grau} {'(par)' if grau % 2 == 0 else '(ímpar)'}", cor_grau)
    
    separador()
    resultado("Grau mínimo (δ)", str(grau_min), C.CYAN)
    resultado("Grau máximo (Δ)", str(grau_max), C.CYAN)
    resultado("Soma dos graus", str(soma_graus), C.CYAN)
    resultado("Número de arestas (soma/2)", str(soma_graus // 2), C.CYAN)
    resultado("Vértices de grau par", str(graus_pares), C.GREEN)
    resultado("Vértices de grau ímpar", str(graus_impares), C.YELLOW)
    
    # Sequência de graus
    seq = sorted(graus, reverse=True)
    resultado("Sequência de graus", str(seq), C.MAGENTA)
    
    # Verificar se é regular
    if grau_min == grau_max:
        resultado_destaque("Grafo regular", f"Sim ({grau_min}-regular)", True)
    else:
        resultado_destaque("Grafo regular", "Não", False)
    
    fim_secao()
    return graus, graus_impares, soma_graus


def analisar_conectividade(G, n, v_offset):
    """Analisa a conectividade do grafo."""
    subtitulo("CONECTIVIDADE")
    
    conexo = nx.is_connected(G)
    resultado_destaque("Grafo conexo", "Sim" if conexo else "Não", conexo)
    
    componentes = list(nx.connected_components(G))
    resultado("Componentes conexas", str(len(componentes)), C.CYAN)
    
    for idx, comp in enumerate(componentes, 1):
        vertices_str = ", ".join(str(v + v_offset) for v in sorted(comp))
        resultado(f"  Componente {idx}", f"{{{vertices_str}}}", C.DIM)
    
    if conexo and n >= 2:
        # Vértices de articulação (corte)
        articulacoes = list(nx.articulation_points(G))
        if articulacoes:
            art_str = ", ".join(str(v + v_offset) for v in sorted(articulacoes))
            resultado("Vértices de articulação", art_str, C.RED)
        else:
            resultado("Vértices de articulação", "Nenhum (grafo biconexo)", C.GREEN)
        
        # Pontes
        pontes = list(nx.bridges(G))
        if pontes:
            pontes_str = ", ".join(f"({u + v_offset},{v + v_offset})" for u, v in pontes)
            resultado("Pontes (arestas de corte)", pontes_str, C.RED)
        else:
            resultado("Pontes", "Nenhuma", C.GREEN)
    
    fim_secao()
    return conexo, componentes


def analisar_euler(G, adj_matrix, n, v_offset, graus_impares, conexo):
    """Análise completa de propriedades Eulerianas."""
    subtitulo("ANÁLISE DE EULER")
    
    resultado("Vértices de grau ímpar", str(graus_impares), C.CYAN)
    
    # Condições de Euler
    # Ciclo Euleriano: grafo conexo + todos os graus pares
    # Caminho Euleriano: grafo conexo + exatamente 2 vértices de grau ímpar
    
    tem_ciclo_euler = False
    tem_caminho_euler = False
    
    if conexo:
        if graus_impares == 0:
            tem_ciclo_euler = True
            resultado_destaque("Ciclo Euleriano", "SIM — Todos os vértices têm grau par", True)
            resultado_destaque("Caminho Euleriano", "SIM — (Todo ciclo euleriano contém um caminho)", True)
            
            # Tentar encontrar o circuito
            try:
                circuito = list(nx.eulerian_circuit(G))
                caminho_str = " → ".join(str(u + v_offset) for u, v in circuito)
                caminho_str += f" → {circuito[0][0] + v_offset}"
                resultado("Circuito encontrado", caminho_str, C.GREEN)
            except Exception:
                resultado("Circuito", "(não foi possível computar)", C.DIM)
                
        elif graus_impares == 2:
            tem_caminho_euler = True
            resultado_destaque("Ciclo Euleriano", "NÃO — Existem vértices de grau ímpar", False)
            resultado_destaque("Caminho Euleriano", "SIM — Exatamente 2 vértices de grau ímpar", True)
            
            # Encontrar os vértices de grau ímpar
            impares = [i for i in range(n) if G.degree(i) % 2 != 0]
            impares_str = ", ".join(str(v + v_offset) for v in impares)
            resultado("Extremidades do caminho", impares_str, C.MAGENTA)
            
            # Tentar encontrar o caminho
            try:
                caminho_euler = list(nx.eulerian_path(G, source=impares[0]))
                caminho_str = " → ".join(str(u + v_offset) for u, v in caminho_euler)
                caminho_str += f" → {caminho_euler[-1][1] + v_offset}"
                resultado("Caminho encontrado", caminho_str, C.GREEN)
            except Exception:
                resultado("Caminho", "(não foi possível computar)", C.DIM)
        else:
            resultado_destaque("Ciclo Euleriano", f"NÃO — {graus_impares} vértices de grau ímpar (precisaria 0)", False)
            resultado_destaque("Caminho Euleriano", f"NÃO — {graus_impares} vértices de grau ímpar (precisaria 2)", False)
    else:
        resultado_destaque("Ciclo Euleriano", "NÃO — Grafo desconexo", False)
        resultado_destaque("Caminho Euleriano", "NÃO — Grafo desconexo", False)
    
    separador()
    
    # Classificação de Euler
    if tem_ciclo_euler:
        print(f"{C.YELLOW}  │{C.RESET}  {C.BG_GREEN}{C.WHITE}{C.BOLD} CLASSIFICAÇÃO: GRAFO EULERIANO {C.RESET}")
    elif tem_caminho_euler:
        print(f"{C.YELLOW}  │{C.RESET}  {C.BG_BLUE}{C.WHITE}{C.BOLD} CLASSIFICAÇÃO: GRAFO SEMI-EULERIANO {C.RESET}")
    else:
        print(f"{C.YELLOW}  │{C.RESET}  {C.BG_RED}{C.WHITE}{C.BOLD} CLASSIFICAÇÃO: NÃO EULERIANO {C.RESET}")
    
    fim_secao()
    return tem_ciclo_euler, tem_caminho_euler


def _busca_hamiltoniano(adj_matrix, n):
    """Busca por caminho e ciclo hamiltoniano via backtracking."""
    if n <= 2:
        return False, [], False, []
    
    path = [-1] * n
    found_path = False
    path_result = []
    found_cycle = False
    cycle_result = []
    
    def is_safe(v, pos, current_path):
        if adj_matrix[current_path[pos - 1]][v] == 0:
            return False
        if v in current_path[:pos]:
            return False
        return True
    
    def solve(pos, current_path):
        nonlocal found_path, path_result, found_cycle, cycle_result
        
        if found_path and found_cycle:
            return
        
        if pos == n:
            if not found_path:
                found_path = True
                path_result = list(current_path)
            
            if adj_matrix[current_path[pos - 1]][current_path[0]] > 0:
                if not found_cycle:
                    found_cycle = True
                    cycle_result = list(current_path) + [current_path[0]]
            return
        
        for v in range(n):
            if is_safe(v, pos, current_path):
                current_path[pos] = v
                solve(pos + 1, current_path)
                current_path[pos] = -1
    
    for i in range(n):
        path[0] = i
        solve(1, path)
        path[0] = -1
        if found_path and found_cycle:
            break
    
    return found_cycle, cycle_result, found_path, path_result


def analisar_hamilton(adj_matrix, n, v_offset, graus):
    """Análise completa de propriedades Hamiltonianas."""
    subtitulo("ANÁLISE DE HAMILTON")
    
    # Condições necessárias e suficientes
    # Teorema de Dirac: se n >= 3 e grau(v) >= n/2 para todo v, então hamiltoniano
    # Teorema de Ore: se n >= 3 e para todo par não adjacente u,v: grau(u)+grau(v) >= n

    # Verificar Teorema de Dirac
    dirac_satisfeito = False
    if n >= 3:
        grau_minimo = min(graus)
        if grau_minimo >= n / 2:
            dirac_satisfeito = True
    
    if dirac_satisfeito:
        resultado_destaque("Teorema de Dirac", f"Satisfeito (δ={grau_minimo} ≥ n/2={n/2:.1f}) → Garante Hamiltoniano", True)
    else:
        if n >= 3:
            resultado("Teorema de Dirac", f"Não satisfeito (δ={min(graus)} < n/2={n/2:.1f})", C.DIM)
        else:
            resultado("Teorema de Dirac", "Não aplicável (n < 3)", C.DIM)
    
    # Verificar Teorema de Ore
    ore_satisfeito = True
    if n >= 3:
        for i in range(n):
            for j in range(i + 1, n):
                if adj_matrix[i][j] == 0:  # par não adjacente
                    if graus[i] + graus[j] < n:
                        ore_satisfeito = False
                        break
            if not ore_satisfeito:
                break
    else:
        ore_satisfeito = False
    
    if ore_satisfeito and n >= 3:
        resultado_destaque("Teorema de Ore", "Satisfeito → Garante Hamiltoniano", True)
    else:
        resultado("Teorema de Ore", "Não satisfeito (não garante, mas não descarta)", C.DIM)
    
    separador()
    
    # Busca por backtracking (para grafos pequenos)
    if n <= 20:
        resultado("Busca exaustiva", "Executando backtracking...", C.DIM)
        has_cycle, cycle, has_path, path = _busca_hamiltoniano(adj_matrix, n)
        
        if has_path:
            path_str = " → ".join(str(v + v_offset) for v in path)
            resultado_destaque("Caminho Hamiltoniano", f"ENCONTRADO: {path_str}", True)
        else:
            resultado_destaque("Caminho Hamiltoniano", "NÃO ENCONTRADO", False)
        
        if has_cycle:
            cycle_str = " → ".join(str(v + v_offset) for v in cycle)
            resultado_destaque("Ciclo Hamiltoniano", f"ENCONTRADO: {cycle_str}", True)
        else:
            resultado_destaque("Ciclo Hamiltoniano", "NÃO ENCONTRADO", False)
        
        separador()
        
        if has_cycle:
            print(f"{C.YELLOW}  │{C.RESET}  {C.BG_GREEN}{C.WHITE}{C.BOLD} CLASSIFICAÇÃO: GRAFO HAMILTONIANO {C.RESET}")
        elif has_path:
            print(f"{C.YELLOW}  │{C.RESET}  {C.BG_BLUE}{C.WHITE}{C.BOLD} CLASSIFICAÇÃO: GRAFO SEMI-HAMILTONIANO {C.RESET}")
        else:
            print(f"{C.YELLOW}  │{C.RESET}  {C.BG_RED}{C.WHITE}{C.BOLD} CLASSIFICAÇÃO: NÃO HAMILTONIANO {C.RESET}")
    else:
        has_cycle, cycle, has_path, path = False, [], False, []
        resultado("Busca exaustiva", f"Desabilitada (n={n} > 20, custo exponencial)", C.YELLOW)
        
        if dirac_satisfeito or ore_satisfeito:
            print(f"{C.YELLOW}  │{C.RESET}  {C.BG_GREEN}{C.WHITE}{C.BOLD} PELOS TEOREMAS: GRAFO HAMILTONIANO {C.RESET}")
        else:
            resultado("Conclusão", "Inconclusivo — teoremas não satisfeitos e busca desabilitada", C.YELLOW)
    
    fim_secao()
    return has_cycle, cycle, has_path, path


def analisar_propriedades_extras(G, adj_matrix, n, v_offset, soma_graus):
    """Análises adicionais: bipartido, planar, árvore, ciclos etc."""
    subtitulo("PROPRIEDADES ADICIONAIS")
    
    num_arestas = G.number_of_edges()
    resultado("Número de vértices (n)", str(n), C.CYAN)
    resultado("Número de arestas (m)", str(num_arestas), C.CYAN)
    
    separador()
    
    # Verificar se é simples (sem laços nem arestas múltiplas)
    tem_laco = any(adj_matrix[i][i] > 0 for i in range(n))
    tem_multi = any(adj_matrix[i][j] > 1 for i in range(n) for j in range(i+1, n))
    
    if not tem_laco and not tem_multi:
        resultado_destaque("Grafo simples", "Sim (sem laços nem arestas múltiplas)", True)
    else:
        detalhes = []
        if tem_laco:
            detalhes.append("contém laço(s)")
        if tem_multi:
            detalhes.append("contém aresta(s) múltipla(s)")
        resultado_destaque("Grafo simples", f"Não ({', '.join(detalhes)})", False)
    
    # Verificar se é completo
    # Um grafo simples completo tem n*(n-1)/2 arestas
    arestas_completo = n * (n - 1) // 2
    if num_arestas == arestas_completo and not tem_laco and not tem_multi:
        resultado_destaque("Grafo completo (Kn)", f"Sim (K{n})", True)
    else:
        resultado("Grafo completo", f"Não ({num_arestas}/{arestas_completo} arestas)", C.DIM)
    
    # Bipartido
    bipartido = nx.is_bipartite(G)
    if bipartido:
        conjuntos = nx.bipartite.sets(G)
        a_str = ", ".join(str(v + v_offset) for v in sorted(conjuntos[0]))
        b_str = ", ".join(str(v + v_offset) for v in sorted(conjuntos[1]))
        resultado_destaque("Bipartido", f"Sim  →  A={{{a_str}}}  B={{{b_str}}}", True)
    else:
        resultado_destaque("Bipartido", "Não", False)
    
    # Planaridade (para grafos simples)
    if not tem_multi and not tem_laco:
        try:
            planar, _ = nx.check_planarity(G)
            if planar:
                # Fórmula de Euler: V - E + F = 2
                # Para grafos planares conexos: E <= 3V - 6
                resultado_destaque("Planar", "Sim", True)
                if nx.is_connected(G):
                    faces = 2 - n + num_arestas  # F = 2 - V + E (Euler)
                    resultado("Fórmula de Euler (V-E+F=2)", f"{n} - {num_arestas} + {faces} = 2", C.MAGENTA)
            else:
                resultado_destaque("Planar", "Não (contém subdivisão de K5 ou K3,3)", False)
        except Exception:
            resultado("Planar", "(não foi possível verificar)", C.DIM)
    else:
        resultado("Planar", "(verificação apenas para grafos simples)", C.DIM)
    
    # Árvore
    conexo = nx.is_connected(G)
    if conexo and num_arestas == n - 1:
        resultado_destaque("Árvore", "Sim (conexo com n-1 arestas)", True)
    elif not conexo and not any(nx.cycle_basis(G)):
        resultado_destaque("Floresta", "Sim (acíclico e desconexo)", True)
    else:
        resultado("Árvore", "Não", C.DIM)
    
    # Ciclos
    try:
        ciclos = nx.cycle_basis(G)
        if ciclos:
            resultado("Ciclos fundamentais", str(len(ciclos)), C.CYAN)
            # Número ciclomático (circuito rank): m - n + p (p = componentes)
            p = nx.number_connected_components(G)
            ciclomatico = num_arestas - n + p
            resultado("Número ciclomático (m-n+p)", str(ciclomatico), C.MAGENTA)
            
            # Cintura (girth): menor ciclo
            menor_ciclo = min(len(c) for c in ciclos)
            resultado("Cintura (girth)", str(menor_ciclo), C.CYAN)
            
            # Mostrar até 5 ciclos
            for idx, ciclo in enumerate(ciclos[:5], 1):
                ciclo_str = " → ".join(str(v + v_offset) for v in ciclo)
                ciclo_str += f" → {ciclo[0] + v_offset}"
                resultado(f"  Ciclo {idx}", ciclo_str, C.DIM)
            if len(ciclos) > 5:
                resultado("  ...", f"(+{len(ciclos) - 5} ciclos omitidos)", C.DIM)
        else:
            resultado("Ciclos", "Nenhum (grafo acíclico)", C.GREEN)
    except Exception:
        pass
    
    separador()
    
    # Diâmetro e raio (apenas se conexo)
    if conexo:
        try:
            diametro = nx.diameter(G)
            raio = nx.radius(G)
            centro = nx.center(G)
            periferia = nx.periphery(G)
            
            resultado("Diâmetro", str(diametro), C.CYAN)
            resultado("Raio", str(raio), C.CYAN)
            resultado("Centro", ", ".join(str(v + v_offset) for v in centro), C.MAGENTA)
            resultado("Periferia", ", ".join(str(v + v_offset) for v in periferia), C.MAGENTA)
        except Exception:
            pass
    
    # Complemento — propriedades
    separador()
    try:
        G_comp = nx.complement(G)
        comp_arestas = G_comp.number_of_edges()
        resultado("Arestas do complemento", str(comp_arestas), C.CYAN)
        resultado("Verificação (m + m̄ = n(n-1)/2)", f"{num_arestas} + {comp_arestas} = {num_arestas + comp_arestas} (esperado: {arestas_completo})", C.MAGENTA)
    except Exception:
        pass
    
    # Número cromático (estimativa para grafos pequenos)
    if n <= 15 and not tem_multi and not tem_laco:
        separador()
        try:
            # Greedy coloring dá um upper bound
            coloring = nx.coloring.greedy_color(G, strategy='largest_first')
            num_cores = max(coloring.values()) + 1 if coloring else 0
            cores_str = ", ".join(f"v{k + v_offset}=cor{v}" for k, v in sorted(coloring.items()))
            resultado("Coloração (greedy, upper bound)", f"{num_cores} cores", C.CYAN)
            resultado("  Atribuição", cores_str, C.DIM)
            
            # Clique number (lower bound para cromático)
            clique_max = nx.graph_clique_number(G)
            resultado("Número de clique (ω)", str(clique_max), C.CYAN)
            resultado("  (Obs: ω ≤ χ ≤ Δ+1)", f"{clique_max} ≤ χ ≤ {max(dict(G.degree()).values()) + 1 if n > 0 else 0}", C.DIM)
        except Exception:
            pass
    
    fim_secao()


def imprimir_matriz(adj_matrix, n, v_offset, titulo_mat="MATRIZ DE ADJACÊNCIA"):
    """Imprime a matriz de adjacência formatada."""
    subtitulo(titulo_mat)
    
    # Cabeçalho
    header = "      " + "".join(f"{C.CYAN}{i + v_offset:>3}{C.RESET}" for i in range(n))
    print(f"{C.YELLOW}  │{C.RESET}{header}")
    print(f"{C.YELLOW}  │{C.RESET}    {'───' * n}")
    
    for i in range(n):
        linha = f"  {C.CYAN}{i + v_offset:>2}{C.RESET} │ "
        for j in range(n):
            val = adj_matrix[i][j]
            if val > 0:
                linha += f"{C.GREEN}{val:>2}{C.RESET} "
            else:
                linha += f"{C.DIM} 0{C.RESET} "
        print(f"{C.YELLOW}  │{C.RESET}{linha}")
    
    fim_secao()


# ═══════════════════════════════════════════════════════════════
#  VISUALIZAÇÃO
# ═══════════════════════════════════════════════════════════════

def desenhar_grafo(G, n, v_offset, adj_matrix, graus,
                   euler_ciclo, euler_caminho,
                   ham_ciclo, ham_cycle, ham_caminho, ham_path,
                   dark_mode=False):
    """Desenha o grafo com destaque para propriedades encontradas."""
    
    # Paleta de cores baseada no tema
    if dark_mode:
        tema = {
            'bg':           '#0f172a',
            'edge_base':    '#334155',
            'node_border':  '#e2e8f0',
            'label_color':  '#0f172a',
            'title_color':  '#e2e8f0',
            'legend_face':  '#1e293b',
            'legend_edge':  '#475569',
            'legend_label': '#e2e8f0',
            'legend_marker': '#0f172a',
            'euler_color':  '#22d3ee',
            'ham_color':    '#f472b6',
            'marker_fill':  '#63c8ff',
        }
    else:
        tema = {
            'bg':           '#ffffff',
            'edge_base':    '#cbd5e1',
            'node_border':  '#3b82f6',
            'label_color':  '#1e293b',
            'title_color':  '#1e293b',
            'legend_face':  '#f8fafc',
            'legend_edge':  '#94a3b8',
            'legend_label': '#334155',
            'legend_marker': '#ffffff',
            'euler_color':  '#0891b2',
            'ham_color':    '#db2777',
            'marker_fill':  '#3b82f6',
        }
    
    # Estilo
    fig, axes = plt.subplots(1, 1, figsize=(12, 9))
    fig.patch.set_facecolor(tema['bg'])
    ax = axes
    ax.set_facecolor(tema['bg'])
    
    # ─── Layout inteligente com heurísticas ───
    layout_usado = ""
    
    # 1) Árvore → layout hierárquico (raiz = vértice de maior grau)
    if nx.is_tree(G):
        raiz = max(range(n), key=lambda v: G.degree(v))
        try:
            # Usa BFS layers para criar um layout hierárquico
            camadas = list(nx.bfs_layers(G, raiz))
            pos = {}
            for profundidade, camada in enumerate(camadas):
                largura = len(camada)
                for idx, v in enumerate(camada):
                    x = (idx - (largura - 1) / 2) * 1.5
                    y = -profundidade * 1.5
                    pos[v] = (x, y)
            layout_usado = "Hierárquico (árvore)"
        except Exception:
            pos = nx.kamada_kawai_layout(G)
            layout_usado = "Kamada-Kawai (fallback)"
    
    # 2) Bipartido → duas colunas separadas
    elif nx.is_bipartite(G):
        try:
            conj_a, conj_b = nx.bipartite.sets(G)
            pos = nx.bipartite_layout(G, conj_a, align='vertical', scale=2, aspect_ratio=1.2)
            layout_usado = "Bipartido (duas colunas)"
        except Exception:
            pos = nx.kamada_kawai_layout(G)
            layout_usado = "Kamada-Kawai (fallback)"
    
    # 3) Planar → layout planar (sem cruzamento de arestas)
    elif nx.is_planar(G):
        try:
            pos = nx.planar_layout(G, scale=2)
            layout_usado = "Planar (sem cruzamentos)"
        except Exception:
            pos = nx.kamada_kawai_layout(G)
            layout_usado = "Kamada-Kawai (fallback)"
    
    # 4) Grafo regular ou completo → circular
    elif min(graus) == max(graus) or G.number_of_edges() == n * (n - 1) // 2:
        pos = nx.circular_layout(G, scale=2)
        layout_usado = "Circular (grafo regular/completo)"
    
    # 5) Ciclo hamiltoniano encontrado → circular fica bonito
    elif ham_ciclo:
        pos = nx.circular_layout(G, scale=2)
        layout_usado = "Circular (ciclo hamiltoniano)"
    
    # 6) Shell layout — agrupa por grau em camadas concêntricas
    elif n >= 8 and max(graus) - min(graus) >= 2:
        try:
            grau_para_vertices = {}
            for v in range(n):
                g = graus[v]
                grau_para_vertices.setdefault(g, []).append(v)
            shells = [vs for g, vs in sorted(grau_para_vertices.items(), reverse=True)]
            pos = nx.shell_layout(G, nlist=shells, scale=2)
            layout_usado = "Shell (camadas por grau)"
        except Exception:
            pos = nx.kamada_kawai_layout(G)
            layout_usado = "Kamada-Kawai (fallback)"
    
    # 7) Spectral — eigenvectors do Laplaciano (bom para grafos estruturados)
    elif n >= 4 and nx.is_connected(G):
        try:
            pos = nx.spectral_layout(G, scale=2)
            # Refinar com spring para evitar sobreposição
            pos = nx.spring_layout(G, pos=pos, iterations=50, seed=42, k=2.0/n**0.5)
            layout_usado = "Spectral + Spring (refinado)"
        except Exception:
            pos = nx.kamada_kawai_layout(G)
            layout_usado = "Kamada-Kawai (fallback)"
    
    # 8) Fallback geral — Kamada-Kawai (minimiza energia de distâncias)
    else:
        pos = nx.kamada_kawai_layout(G, scale=2)
        layout_usado = "Kamada-Kawai (geral)"
    
    print(f"{C.DIM}  Layout escolhido: {layout_usado}{C.RESET}")
    
    labels = {i: str(i + v_offset) for i in range(n)}
    
    # Escala de cores dos nós baseada no grau
    graus_norm = graus.copy()
    max_g = max(graus_norm) if graus_norm and max(graus_norm) > 0 else 1
    graus_norm = [g / max_g for g in graus_norm]
    
    # Paleta de cores: azul claro → roxo → rosa
    node_colors = []
    for g in graus_norm:
        r = int(99 + g * 156)   # 99 → 255
        gr = int(200 - g * 100) # 200 → 100
        b = int(255 - g * 55)   # 255 → 200
        node_colors.append(f'#{r:02x}{gr:02x}{b:02x}')
    
    # 1) Desenhar arestas base
    nx.draw_networkx_edges(G, pos, edge_color=tema['edge_base'], width=1.5, alpha=0.6, ax=ax)
    
    # 2) Destacar caminho/ciclo de Euler se encontrado
    euler_edges = []
    if euler_ciclo:
        try:
            circuito = list(nx.eulerian_circuit(G))
            euler_edges = circuito
        except Exception:
            pass
    elif euler_caminho:
        impares = [i for i in range(n) if G.degree(i) % 2 != 0]
        try:
            caminho = list(nx.eulerian_path(G, source=impares[0]))
            euler_edges = caminho
        except Exception:
            pass
    
    # 3) Destacar caminho/ciclo de Hamilton se encontrado
    ham_edges_list = []
    if ham_ciclo and ham_cycle:
        ham_edges_list = [(ham_cycle[i], ham_cycle[i+1]) for i in range(len(ham_cycle)-1)]
    elif ham_caminho and ham_path:
        ham_edges_list = [(ham_path[i], ham_path[i+1]) for i in range(len(ham_path)-1)]
    
    # Desenhar destaques
    if euler_edges:
        nx.draw_networkx_edges(G, pos, edgelist=euler_edges,
                               edge_color=tema['euler_color'], width=3.5, alpha=0.8,
                               ax=ax, style='dashed',
                               connectionstyle='arc3,rad=0.1')
    
    if ham_edges_list:
        nx.draw_networkx_edges(G, pos, edgelist=ham_edges_list,
                               edge_color=tema['ham_color'], width=4.0, alpha=0.9,
                               ax=ax)
    
    # 4) Desenhar nós
    nx.draw_networkx_nodes(G, pos, node_color=node_colors,
                           node_size=900, edgecolors=tema['node_border'],
                           linewidths=2.5, ax=ax)
    
    # 5) Desenhar labels
    nx.draw_networkx_labels(G, pos, labels=labels,
                            font_color=tema['label_color'], font_weight='bold',
                            font_size=13, ax=ax)
    
    # 6) Legenda
    legend_items = []
    legend_items.append(Line2D([0], [0], marker='o', color=tema['legend_marker'],
                               markerfacecolor=tema['marker_fill'], markersize=10,
                               label=f'Vértices (n={n})'))
    legend_items.append(Line2D([0], [0], color=tema['edge_base'], linewidth=1.5,
                               label=f'Arestas (m={G.number_of_edges()})'))
    
    if euler_edges:
        lbl = 'Circuito Euleriano' if euler_ciclo else 'Caminho Euleriano'
        legend_items.append(Line2D([0], [0], color=tema['euler_color'], linewidth=3, linestyle='dashed',
                                   label=lbl))
    
    if ham_edges_list:
        lbl = 'Ciclo Hamiltoniano' if ham_ciclo else 'Caminho Hamiltoniano'
        legend_items.append(Line2D([0], [0], color=tema['ham_color'], linewidth=3,
                                   label=lbl))
    
    ax.legend(handles=legend_items, loc='lower left',
              fontsize=10, facecolor=tema['legend_face'], edgecolor=tema['legend_edge'],
              labelcolor=tema['legend_label'], framealpha=0.95)
    
    # 7) Título
    titulo_fig = "Análise Completa do Grafo"
    subtitulos = []
    
    if euler_ciclo:
        subtitulos.append("Euleriano ✓")
    elif euler_caminho:
        subtitulos.append("Semi-Euleriano")
    else:
        subtitulos.append("Não Euleriano")
    
    if ham_ciclo:
        subtitulos.append("Hamiltoniano ✓")
    elif ham_caminho:
        subtitulos.append("Semi-Hamiltoniano")
    else:
        subtitulos.append("Não Hamiltoniano")
    
    sub_text = " │ ".join(subtitulos)
    
    ax.set_title(f"{titulo_fig}\n{sub_text}",
                 fontsize=16, fontweight='bold', color=tema['title_color'], pad=20)
    
    ax.axis('off')
    plt.tight_layout()
    
    print(f"\n{C.CYAN}  Abrindo janela com a visualização do grafo...{C.RESET}")
    print(f"{C.DIM}  (Feche a janela para encerrar o programa){C.RESET}")
    plt.show()


# ═══════════════════════════════════════════════════════════════
#  MENU PRINCIPAL
# ═══════════════════════════════════════════════════════════════

def exibir_menu():
    """Exibe o menu principal e retorna a opção escolhida."""
    print()
    print(f"{C.CYAN}{C.BOLD}╔═══════════════════════════════════════════════════════════════╗{C.RESET}")
    print(f"{C.CYAN}{C.BOLD}║                                                               ║{C.RESET}")
    print(f"{C.CYAN}{C.BOLD}║         ╔═╗╔╗╔╔═╗╦  ╦╔═╗╔═╗╔╦╗╔═╗╦═╗                        ║{C.RESET}")
    print(f"{C.CYAN}{C.BOLD}║         ╠═╣║║║╠═╣║  ║╚═╗╠═╣ ║║║ ║╠╦╝                        ║{C.RESET}")
    print(f"{C.CYAN}{C.BOLD}║         ╩ ╩╝╚╝╩ ╩╩═╝╩╚═╝╩ ╩═╩╝╚═╝╩╚═                        ║{C.RESET}")
    print(f"{C.CYAN}{C.BOLD}║              DE  GRAFOS  v1.0                                  ║{C.RESET}")
    print(f"{C.CYAN}{C.BOLD}║                                                               ║{C.RESET}")
    print(f"{C.CYAN}{C.BOLD}║   Euler · Hamilton · Conectividade · Planaridade · Graus       ║{C.RESET}")
    print(f"{C.CYAN}{C.BOLD}║   Pontes · Articulações · Ciclos · Coloração · ...             ║{C.RESET}")
    print(f"{C.CYAN}{C.BOLD}║                                                               ║{C.RESET}")
    print(f"{C.CYAN}{C.BOLD}╚═══════════════════════════════════════════════════════════════╝{C.RESET}")
    
    print()
    print(f"  {C.WHITE}{C.BOLD}Como deseja informar o grafo?{C.RESET}")
    print()
    print(f"  {C.GREEN}[1]{C.RESET} Matriz de Adjacência  {C.DIM}(NxN — vértice × vértice){C.RESET}")
    print(f"  {C.GREEN}[2]{C.RESET} Matriz de Incidência  {C.DIM}(NxM — vértice × aresta){C.RESET}")
    print(f"  {C.RED}[0]{C.RESET} Sair")
    print()
    
    return ler_inteiro("Opção", minimo=0, maximo=2)


def executar_analise(adj_matrix, n, v_offset):
    """Executa todas as análises sobre o grafo."""
    
    # Imprimir matriz
    imprimir_matriz(adj_matrix, n, v_offset)
    
    # Construir grafo NetworkX
    G = construir_grafo(adj_matrix, n)
    
    # 1) Graus
    graus, graus_impares, soma_graus = analisar_graus(adj_matrix, n, v_offset)
    
    # 2) Conectividade
    conexo, componentes = analisar_conectividade(G, n, v_offset)
    
    # 3) Euler
    euler_ciclo, euler_caminho = analisar_euler(G, adj_matrix, n, v_offset, graus_impares, conexo)
    
    # 4) Hamilton
    ham_ciclo, ham_cycle, ham_caminho, ham_path = analisar_hamilton(adj_matrix, n, v_offset, graus)
    
    # 5) Propriedades extras
    analisar_propriedades_extras(G, adj_matrix, n, v_offset, soma_graus)
    
    # 6) Resumo final
    titulo("RESUMO FINAL")
    
    resumo = [
        ("Vértices", str(n)),
        ("Arestas", str(G.number_of_edges())),
        ("Conexo", "Sim" if conexo else "Não"),
        ("Euleriano", "Euleriano" if euler_ciclo else ("Semi-Euleriano" if euler_caminho else "Não")),
        ("Hamiltoniano", "Hamiltoniano" if ham_ciclo else ("Semi-Hamiltoniano" if ham_caminho else "Não / Inconclusivo")),
    ]
    
    for rotulo, valor in resumo:
        cor = C.GREEN if valor in ("Sim", "Euleriano", "Hamiltoniano") else (C.YELLOW if "Semi" in valor else C.WHITE)
        print(f"  {C.DIM}{rotulo:>20}:{C.RESET} {cor}{C.BOLD}{valor}{C.RESET}")
    
    print()
    
    # 7) Escolha do tema do gráfico
    print(f"  {C.WHITE}{C.BOLD}Tema da visualização do grafo:{C.RESET}")
    print(f"  {C.GREEN}[1]{C.RESET} Light Mode  {C.DIM}(fundo branco — padrão){C.RESET}")
    print(f"  {C.GREEN}[2]{C.RESET} Dark Mode   {C.DIM}(fundo escuro){C.RESET}")
    print()
    tema_opcao = ler_inteiro("Opção (Enter = 1)", minimo=1, maximo=2, padrao=1)
    dark_mode = (tema_opcao == 2)
    
    # 8) Visualização
    desenhar_grafo(G, n, v_offset, adj_matrix, graus,
                   euler_ciclo, euler_caminho,
                   ham_ciclo, ham_cycle, ham_caminho, ham_path,
                   dark_mode=dark_mode)


def main():
    """Função principal — loop do menu."""
    while True:
        opcao = exibir_menu()
        
        if opcao == 0:
            print(f"\n{C.CYAN}  Até mais! 👋{C.RESET}\n")
            break
        elif opcao == 1:
            adj_matrix, n, v_offset = ler_matriz_adjacencia()
            executar_analise(adj_matrix, n, v_offset)
        elif opcao == 2:
            adj_matrix, n, v_offset = ler_matriz_incidencia()
            executar_analise(adj_matrix, n, v_offset)
        
        print(f"\n{C.DIM}  Pressione Enter para voltar ao menu...{C.RESET}")
        input()


if __name__ == "__main__":
    main()
