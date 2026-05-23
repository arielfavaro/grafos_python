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
        # Verifica se há aresta do último vértice incluído para o vértice v
        if adj_matrix[current_path[pos - 1]][v] == 0:
            return False
        
        # Verifica se o vértice já está no caminho (para não repetir)
        if v in current_path[:pos]:
            return False
            
        return True

    def solve(pos, current_path):
        nonlocal found_path, path_result, found_cycle, cycle_result
        
        # Otimização: Se já achou ambos, não precisa continuar
        if found_path and found_cycle:
            return

        # Caso base: se todos os vértices foram incluídos no caminho
        if pos == n:
            # Encontrou um caminho hamiltoniano
            if not found_path:
                found_path = True
                path_result = list(current_path)
            
            # Verifica se também forma um ciclo (aresta do último de volta ao primeiro)
            if adj_matrix[current_path[pos - 1]][current_path[0]] == 1:
                if not found_cycle:
                    found_cycle = True
                    cycle_result = list(current_path) + [current_path[0]]
            return

        # Tenta diferentes vértices para a próxima posição
        for v in range(n):
            if is_safe(v, pos, current_path):
                current_path[pos] = v
                solve(pos + 1, current_path)
                current_path[pos] = -1

    # Como um caminho pode começar de qualquer vértice, testamos todos como início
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
                
                # Verifica se só tem 0 ou 1
                if any(val not in (0, 1) for val in linha):
                    print("  -> Erro: A matriz de adjacencia so deve conter valores 0 ou 1.")
                    continue
                    
                adj_matrix.append(linha)
                break
            except ValueError:
                print("  -> Erro: Por favor, digite apenas numeros inteiros separados por espaco.")

    # Criando o grafo com a biblioteca NetworkX
    G = nx.Graph()
    for i in range(n):
        G.add_node(i) # Adiciona os vértices 0 até n-1
        for j in range(i, n):
            if adj_matrix[i][j] == 1:
                G.add_edge(i, j)

    # Executa a verificação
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

    # Desenhando o grafo na tela
    print("\nAbrindo janela com o desenho do grafo...")
    
    plt.figure(figsize=(8, 6))
    
    # Calcula uma boa posição visual para os nós (vértices)
    pos = nx.spring_layout(G, seed=42)
    
    # Modifica os labels para que apareçam com o valor inicial escolhido
    labels = {i: str(i + v_offset) for i in range(n)}
    
    # Desenha os nós e arestas padrões do grafo
    nx.draw(G, pos, labels=labels, with_labels=True, node_color='lightblue', 
            node_size=800, font_weight='bold', font_size=12,
            edge_color='gray', width=1.5)

    # Se for hamiltoniano (ciclo ou caminho), desenhamos as arestas correspondentes
    if has_cycle:
        cycle_edges = [(cycle[i], cycle[i+1]) for i in range(len(cycle)-1)]
        nx.draw_networkx_edges(G, pos, edgelist=cycle_edges, edge_color='red', width=3.0)
        plt.title("Grafo - Ciclo Hamiltoniano destacado em VERMELHO", fontsize=14, fontweight='bold')
    elif has_path:
        path_edges = [(path[i], path[i+1]) for i in range(len(path)-1)]
        nx.draw_networkx_edges(G, pos, edgelist=path_edges, edge_color='orange', width=3.0)
        plt.title("Grafo - Caminho Hamiltoniano destacado em LARANJA\n(Nao possui ciclo)", fontsize=14, fontweight='bold')
    else:
        plt.title("Grafo - Nao possui Caminho nem Ciclo Hamiltoniano", fontsize=14, fontweight='bold')

    # Mostra a janela (trava o terminal até fechar a janela)
    plt.show()

if __name__ == "__main__":
    main()
