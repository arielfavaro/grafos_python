# Algoritmos de Grafos em Python

Este repositório contém scripts em Python para verificação de propriedades em grafos, baseados nas implementações originais em Fortran. 
Os scripts solicitam a matriz de adjacência dinamicamente via terminal e, ao final, exibem uma visualização do grafo utilizando `networkx` e `matplotlib`.

## Scripts Disponíveis

### 🔹 `analisador_grafos.py` — Script Unificado (PRINCIPAL)
Script completo com menu CLI interativo que suporta entrada por **Matriz de Adjacência** ou **Matriz de Incidência** e realiza todas as análises abaixo:

- **Graus**: grau de cada vértice, sequência de graus, regularidade, grau mín/máx
- **Conectividade**: componentes conexas, vértices de articulação, pontes
- **Euler**: ciclo/caminho euleriano, classificação (Euleriano / Semi-Euleriano / Não Euleriano)
- **Hamilton**: teoremas de Dirac e Ore, busca exaustiva por backtracking, ciclo/caminho hamiltoniano
- **Propriedades extras**: grafo simples, completo, bipartido, planar (Euler F=2-V+E), árvore/floresta, ciclos fundamentais, cintura, diâmetro, raio, centro, periferia, complemento, coloração greedy, número de clique
- **Visualização**: grafo desenhado com `matplotlib`, fundo escuro, nós coloridos por grau, destaques para circuitos/caminhos encontrados

### Scripts Individuais (legado)
- `verificar_grafo_euleriano.py`: Verifica se um dado grafo é Euleriano, Semi-Euleriano ou nenhum dos dois.
- `verificar_grafo_hamiltoniano.py`: Verifica se o grafo é Hamiltoniano.
- `verificar_grafo_hamiltoniano_alt.py`: Versão alternativa do verificador Hamiltoniano.

## Como configurar o ambiente e executar

1. **Criar o ambiente virtual (recomendado)**:
   ```bash
   python -m venv env
   ```

2. **Ativar o ambiente virtual**:
   - No Windows:
     ```bash
     env\Scripts\activate
     ```
   - No Linux/macOS:
     ```bash
     source env/bin/activate
     ```

3. **Instalar as dependências**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Executar um dos scripts**:
   ```bash
   python verificar_grafo_euleriano.py
   ```