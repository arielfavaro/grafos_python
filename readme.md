# Algoritmos de Grafos em Python

Este repositório contém scripts em Python para verificação de propriedades em grafos, baseados nas implementações originais em Fortran. 
Os scripts solicitam a matriz de adjacência dinamicamente via terminal e, ao final, exibem uma visualização do grafo utilizando `networkx` e `matplotlib`.

## Scripts Disponíveis

- `verificar_grafo_euleriano.py`: Verifica se um dado grafo é Euleriano (contém um ciclo de Euler), Semi-Euleriano (contém um caminho de Euler) ou nenhum dos dois.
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