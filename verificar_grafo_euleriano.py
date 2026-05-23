import sys
try:
    import networkx as nx
    import matplotlib.pyplot as plt
except ImportError:
    print("As bibliotecas 'networkx' e 'matplotlib' sao necessarias para desenhar o grafo.")
    print("Instale-as executando: pip install networkx matplotlib")
    sys.exit(1)

def main():
    print("Digite o numero de vertices do grafo:")
    try:
        # Lê o número de vértices
        while True:
            linha = sys.stdin.readline()
            if not linha:
                return
            linha = linha.strip()
            if linha:
                num_vertices = int(linha.split()[0])
                break
    except ValueError:
        print("Entrada invalida.")
        return

    print("Digite a matriz de adjacencia (valores separados por espaco ou Enter):")
    adj_mat = []
    
    # Lendo a matriz linha por linha (simulando o comportamento do Fortran)
    for linha_idx in range(1, num_vertices + 1):
        print(f"Digite os valores para a linha {linha_idx}:")
        row = []
        while len(row) < num_vertices:
            try:
                line_input = input().strip()
                if line_input:
                    row.extend([int(x) for x in line_input.split()])
            except EOFError:
                break
        adj_mat.append(row[:num_vertices])

    print("--- Matriz de Adjacencia ---")
    for linha_idx in range(num_vertices):
        # Formatando de forma similar ao (I2,1X) do Fortran
        row_str = "".join(f"{val:2} " for val in adj_mat[linha_idx])
        print(row_str)

    print("\n--- Graus dos Vertices ---")
    
    num_impares = 0
    deg_vert = []
    
    for linha_idx in range(num_vertices):
        grau = sum(adj_mat[linha_idx])
        deg_vert.append(grau)
        
        # Em Fortran a indexação começava em 1
        print(f"Grau do vertice {linha_idx + 1}: {grau}")
        
        if grau % 2 != 0:
            num_impares += 1

    print("\n--- Resultado da Verificacao ---")
    if num_impares == 0:
        print("=> Classificacao: Grafo Euleriano (contem um ciclo euleriano).")
    elif num_impares == 2:
        print("=> Classificacao: Grafo Semi-Euleriano (contem um caminho euleriano).")
    else:
        print("=> Classificacao: O grafo nao e Euleriano nem Semi-Euleriano.")

    # Construindo o grafo com NetworkX
    G = nx.Graph()
    G.add_nodes_from(range(1, num_vertices + 1))
    
    for i in range(num_vertices):
        for j in range(i, num_vertices):
            # Se houver conexão na matriz de adjacência e não for um grafo direcionado
            # Pela definição, vamos assumir que valores > 0 representam arestas
            if adj_mat[i][j] > 0:
                G.add_edge(i + 1, j + 1)
                
    # Desenhando o grafo com Matplotlib
    print("\nDesenhando o grafo... (Verifique a nova janela que se abrira)")
    pos = nx.spring_layout(G)
    plt.figure(figsize=(8, 6))
    nx.draw(G, pos, with_labels=True, node_color='lightblue', edge_color='gray', node_size=700, font_size=16, font_weight='bold')
    plt.title("Visualização do Grafo")
    plt.show()

if __name__ == "__main__":
    main()
