# 🤖 Assistente de Lances - Analise de Algoritmos

**Trabalho Acadêmico - Ciência da Computação**
Este projeto implementa um Assistente de Lances automatizado cujo objetivo principal é monitorar variações de preços em sites de leilão de estrutura desconhecida e, ao detectar uma mudança, interagir automaticamente com uma segunda página web pública (como Google Forms ou Gmail) para registrar o valor antigo e o valor novo.

## 👥 Membros do Grupo

1. Ana Beatriz Koressawa Kanashiro - 2312130009
2. Arthur Lignelli- 2312130192
---

## 🎯 Atendimento aos Critérios de Avaliação

Este sistema foi arquitetado visando robustez e tolerância a falhas, garantindo a execução contínua sem travamentos. 

* **Validação Rigorosa (Anti-Crash):** O sistema não trava. Possui tratamento de exceções (Fail-Fast) para timeouts de rede, validação de URLs informadas e verificação de tipagem de dados.
* **Controle de Acesso (Log de Ações):** O sistema exige a identificação do usuário antes da execução. A entrada é validada para aceitar *apenas* caracteres alfabéticos e possuir no mínimo 3 letras.
* **Busca Dinâmica (Tracking):** O sistema não depende de seletores estáticos frágeis. Ele mapeia e loga no console a posição exata do elemento na página utilizando geração de **XPath Absoluto**.
* **Monitoramento Ativo:** Todas as alterações de valor detectadas no fluxo do leilão são imediatamente identificadas e registradas no console e em arquivo de log (`sistema.log`).
* **Reação em Cadeia:** Ao detectar a mudança, o bot abre a URL de destino e injeta o texto parametrizado (ex: "O valor antigo era X e o novo valor é Y"), acionando o botão de envio configurado.
* **Interface Intuitiva:** Interface gráfica amigável desenvolvida em Streamlit, rodando em ambiente Web/Desktop.

---

## 🧮 Análise de Algoritmos (Big O)
Conforme requisito da disciplina, abaixo está a análise de complexidade das funções centrais do assistente:

1. **Geração de XPath Absoluto (Wrapper Piercing): O(D)**
   * *Onde D é a profundidade do nó (node) selecionado em relação à raiz do DOM.* O algoritmo sobe a árvore (Bottom-Up) em tempo proporcional à profundidade do elemento na hierarquia HTML.
2. **Execução de Sequência de Reação: O(P * S)**
   * *Onde P é o número de passos/ações configuradas (cliques, preenchimentos) e S é o tempo de busca da engine do navegador pelo seletor.* 3. **Mecanismo Fail-Fast e Validações de UI: O(1)**
   * Verificações de inputs vazios, tipagem de variáveis e validação de nome de usuário ocorrem em tempo constante, impedindo travamentos computacionais antes do disparo do I/O de rede.
4. **Sistema de Logs (I/O Buffer): O(1) amortizado**
   * A escrita no arquivo `sistema.log` utiliza a biblioteca assíncrona/thread-safe nativa do Python, garantindo que o registro de ações não crie gargalos no loop principal.

---

## 🛠️ Arquitetura e Tecnologias
A linguagem base escolhida foi **Python**, devido ao seu vasto ecossistema de bibliotecas de automação.

* **Frontend:** `Streamlit` (Geração de UI interativa e controle de estado).
* **Automação:** `Playwright` (Controle Chromium Headed/Headless com injeção de JS).
* **Testes:** `Pytest` + `unittest.mock` (Testes unitários isolados).

**Estrutura de Diretórios:**
```text
/aa-auction-assis
├── logs/                   # Diretório gerado automaticamente para o sistema.log
├── src/
│   ├── app.py              # Interface Gráfica e Loop Principal de Monitoramento
│   ├── core_automacao.py   # Lógica de manipulação de DOM e injeção JS
│   └── logger.py           # Configuração global de Idempotência e Log
├── tests/                  # Suíte de Testes Unitários Automatizados
└── README.md
```

---

## 🚀 Como Executar o Projeto

1. Instalação de Dependências:

```
pip install streamlit playwright pytest
playwright install chromium
```

2. Iniciando a Aplicação:
Acesse o diretório raiz do projeto e execute:
```
streamlit run src/app.py
```

3. Fluxo de Uso:

    1. Insira seu nome (Mínimo 3 letras) para iniciar a sessão de logs.

    2. Insira a URL do Leilão e use a ferramenta de captura pelo mouse para "pinçar" o preço na tela.

    3. Insira a URL do site de destino (ex: Google Forms) e mapeie o campo de texto e o botão de Enviar.

    4. Ative o "Assistente de Lances". O robô assumirá o controle.

---

## 🧪 Testes Unitários Automatizados
O projeto conta com uma suíte de testes unitários para garantir a estabilidade do código e evitar regressões. O Playwright foi mockado (simulado) para que os testes validem a lógica algorítmica de forma determinística, sem depender de conexão com a internet (O(1)).

Para rodar a suíte de testes, execute na raiz do projeto:
```
PYTHONPATH=. pytest tests/ -v
```

---

## 📚 Documentação do Código (Pydoc)
Para atender ao critério de geração de documentação padrão, o código foi amplamente documentado via Docstrings (PEP 257).

Para gerar a documentação técnica em formato HTML automaticamente pelo Pydoc, execute:

```
python -m pydoc -w src.core_automacao src.logger src.app
```
---