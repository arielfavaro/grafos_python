import networkx as nx
import matplotlib.pyplot as plt

def analisar_hamiltoniano(adj_matrix):
    n = len(adj_matrix)
    
    if n == 0:
        return False, [], False, []
    if n == 1 or n == 2:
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
            
            if adj_matrix[current_path[pos - 1]][current_path[0]] == 1:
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


def main():
    print("=========================================")
    print("   VERIFICADOR DE GRAFO HAMILTONIANO")
    print("=========================================")
    
    try:
        n = int(input("Digite a quantidade de vertices do grafo: "))
    except ValueError:
        print("Erro: Por favor, digite um numero inteiro.")
        return

    if n <= 0:
        print("Erro: O numero de vertices deve ser maior que 0.")
        return

    try:
        offset_str = input("Em qual numero o vertice comeca? (ex: 0 ou 1) [Padrao = 0]: ")
        if offset_str.strip() == "":
            v_offset = 0
        else:
            v_offset = int(offset_str)
    except ValueError:
        print("Erro: Por favor, digite um numero inteiro.")
        return

    print(f"\nDigite a matriz de adjacencia {n}x{n}.")
    print("Insira uma linha de cada vez, separando os valores (0 ou 1) por espaco:")
    
    adj_matrix = []
    for i in range(n):
        while True:
            try:
                linha_str = input(f"Linha {i+1}: ")
                linha = [int(x) for x in linha_str.strip().split()]
                if len(linha) != n:
                    print(f"  -> Erro: A linha deve ter exatamente {n} valores. Tente novamente.")
                    continue
                
                if any(val not in (0, 1) for val in linha):
                    print("  -> Erro: A matriz de adjacencia so deve conter valores 0 ou 1.")
                    continue
                    
                adj_matrix.append(linha)
                break
            except ValueError:
                print("  -> Erro: Por favor, digite apenas numeros inteiros separados por espaco.")

    G = nx.Graph()
    for i in range(n):
        G.add_node(i)
        for j in range(i, n):
            if adj_matrix[i][j] == 1:
                G.add_edge(i, j)

    print("\nAnalisando o grafo...")
    has_cycle, cycle, has_path, path = analisar_hamiltoniano(adj_matrix)

    print("=========================================")
    if has_path:
        print(" => RESULTADO: O grafo POSSUI Caminho Hamiltoniano!")
        path_str = " -> ".join(str(v + v_offset) for v in path) 
        print(f" Caminho encontrado: {path_str}")
    else:
        print(" => RESULTADO: O grafo NAO possui Caminho Hamiltoniano.")
        
    print("-----------------------------------------")
    
    if has_cycle:
        print(" => RESULTADO: O grafo POSSUI Ciclo Hamiltoniano!")
        cycle_str = " -> ".join(str(v + v_offset) for v in cycle) 
        print(f" Ciclo encontrado: {cycle_str}")
    else:
        print(" => RESULTADO: O grafo NAO possui Ciclo Hamiltoniano.")
        print(" (Nao ha um caminho que passe por todos os vertices e retorne ao inicio).")
    print("=========================================")

    print("\nAbrindo janela com o desenho do grafo...")
    
    # === NOVA ESTILIZACAO ===
    plt.style.use('default')
    fig, ax = plt.subplots(figsize=(10, 8))
    fig.patch.set_facecolor('#ffffff')
    ax.set_facecolor('#ffffff')
    
    # Escolha de layout baseada no resultado para melhor visualizacao
    if has_cycle:
        pos = nx.circular_layout(G)
    else:
        pos = nx.kamada_kawai_layout(G)
        
    labels = {i: str(i + v_offset) for i in range(n)}
    
    # Desenho das arestas normais (base)
    nx.draw_networkx_edges(G, pos, edge_color='#d1d5db', width=1.5, alpha=0.8, ax=ax)
    
    # Desenho dos nos com bordas e cores modernas
    nx.draw_networkx_nodes(G, pos, node_color='#bfdbfe', 
                           node_size=1000, 
                           edgecolors='#3b82f6', linewidths=2.5, ax=ax)
    
    # Desenho das labels com fonte escura
    nx.draw_networkx_labels(G, pos, labels=labels, 
                            font_color='#111827', font_weight='bold', font_size=14, ax=ax)

    # Destaque para o ciclo ou caminho encontrado
    if has_cycle:
        cycle_edges = [(cycle[i], cycle[i+1]) for i in range(len(cycle)-1)]
        nx.draw_networkx_edges(G, pos, edgelist=cycle_edges, 
                               edge_color='#22c55e', width=4.0, alpha=0.9, ax=ax)
        plt.title("Grafo - Ciclo Hamiltoniano (Verde)", color='#166534', fontsize=16, fontweight='bold', pad=20)
    elif has_path:
        path_edges = [(path[i], path[i+1]) for i in range(len(path)-1)]
        nx.draw_networkx_edges(G, pos, edgelist=path_edges, 
                               edge_color='#f59e0b', width=4.0, alpha=0.9, ax=ax)
        plt.title("Grafo - Caminho Hamiltoniano (Laranja)\n(Não possui ciclo)", color='#b45309', fontsize=16, fontweight='bold', pad=20)
    else:
        plt.title("Grafo - Não possui Caminho nem Ciclo Hamiltoniano", color='#be123c', fontsize=16, fontweight='bold', pad=20)

    # Remover bordas do plot
    ax.axis('off')
    
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    main()
