<h1 align="center">📈 Stock Agents</h1>

<p align="center">
  Agentes de IA que analisam uma ação da bolsa: um agente estuda o preço do último ano, outro lê as notícias do mercado e um terceiro junta tudo numa newsletter com a tendência da ação. Feito em Python com CrewAI, OpenAI e Streamlit.
</p>

<p align="center">
  <img alt="Prévia do app: a barra lateral com o campo do ticket e, ao lado, a newsletter gerada sobre a ação AAPL" src="./readme/banner.jpg" width="100%">
</p>

## 📌 Sobre

Fiz esse projeto acompanhando as duas aulas do evento **IA na Prática**, da [Rocketseat](https://www.rocketseat.com.br/). Na primeira aula os agentes são montados num notebook Jupyter e, na segunda, o mesmo código vira um app web em **Streamlit**, publicado no Streamlit Community Cloud.

| Aula | O que entra no projeto |
|---|---|
| 1 | O que são LLMs e agentes de IA, o CrewAI, as ferramentas do Yahoo Finance e da busca de notícias, os três agentes com suas tarefas e a crew no notebook |
| 2 | Transformar o notebook em app com Streamlit, `requirements.txt`, subir no GitHub e publicar no Streamlit Community Cloud |

Como os agentes trabalham:

| Agente | Ferramenta | O que faz |
|---|---|---|
| Analista de preço | Yahoo Finance | Analisa o preço da ação no último ano e diz se a tendência é de alta, baixa ou lateral |
| Analista de notícias | Busca de notícias (DuckDuckGo) | Resume as notícias da empresa (e do Bitcoin, para comparar com o mercado) e dá uma nota de medo/ganância de 0 a 100 |
| Redator | – | Junta as duas análises numa newsletter em Markdown |

A crew roda no processo **hierárquico**: um agente gerente, criado pelo próprio CrewAI, distribui as tarefas entre os três agentes.

| Arquivo | O que tem |
|---|---|
| [`crewai-stocks.py`](crewai-stocks.py) | App em Streamlit (Aula 2) |
| [`notebook/crewai-stocks.ipynb`](notebook/crewai-stocks.ipynb) | Notebook com os agentes montados passo a passo (Aula 1) |
| [`requirements.txt`](requirements.txt) | Libs do projeto |
| [`.env.example`](.env.example) | Modelo do `.env` com a chave da OpenAI |

## ✨ Funcionalidades

- **Pesquisar qualquer ação** pelo ticker (`AAPL`, `TSLA`, `PETR4.SA`...) na barra lateral
- **Análise do preço** com os fechamentos semanais do último ano, vindos do Yahoo Finance
- **Análise das notícias** com nota de medo/ganância para a ação e para o Bitcoin
- **Newsletter em Markdown** com resumo em tópicos, introdução, análise e previsão da tendência
- **Logs dos agentes** no terminal, mostrando o que cada um está pensando e delegando

> As análises são geradas por IA a partir de notícias e preços públicos. Servem para estudo e não são recomendação de investimento.

## ▶️ Como executar

Precisa ter instalado o **Python 3.10 a 3.13** e ter uma chave da API da [OpenAI](https://platform.openai.com/api-keys) (o uso é cobrado pela OpenAI).

**1. App (Streamlit)**

```bash
# criar e ativar um ambiente virtual
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Linux/Mac

pip install -r requirements.txt

# criar o .env e colocar a sua OPENAI_API_KEY nele
copy .env.example .env          # Windows
cp .env.example .env            # Linux/Mac

streamlit run crewai-stocks.py
```

Depois acesse `http://localhost:8501`, digite o ticker e clique em **Run Research**. A análise leva alguns minutos.

O modelo usado é o `gpt-5.4-mini`. Para usar outro, mude o `OPENAI_MODEL_NAME` no `.env`.

**2. Notebook**

Com o ambiente criado no passo 1, instale o Jupyter (`pip install notebook`) e abra o [`notebook/crewai-stocks.ipynb`](notebook/crewai-stocks.ipynb), ou abra direto no VS Code. Ele lê a chave do `.env` e, se não achar, pede para você colar.

**3. Publicar no Streamlit Community Cloud (opcional)**

Suba o repositório no GitHub, crie um app em [share.streamlit.io](https://share.streamlit.io/) apontando para o `crewai-stocks.py`, escolha o Python 3.12 nas configurações avançadas e coloque a chave em **Secrets**:

```toml
OPENAI_API_KEY = "sua-chave-aqui"
```

## 🔧 O que eu mudei nesta revisão

Revisei o projeto antes de publicar com a ajuda do **Claude**. Ele me ajudou a revisar o código inteiro, encontrar e corrigir os bugs e fazer estas mudanças em relação ao código das aulas, sem mudar a tela do app:

**Libs e modelo**

- **Atualizei o CrewAI da versão 0.28.8 para a 1.x.** As versões da aula (CrewAI 0.28.8 com LangChain 0.1) não instalam no Python 3.13 e, no 3.12, o CrewAI nem chega a importar. Com isso, as ferramentas passaram a usar o `@tool` do próprio CrewAI, o modelo passou a usar o `LLM` do CrewAI e o resultado vem de `results.raw` (o `results['final_output']` não existe mais).
- **Troquei o `gpt-3.5-turbo`**, que a OpenAI desligou em outubro de 2026, pelo `gpt-5.4-mini`, que pode ser trocado pelo `.env`.
- **Atualizei o yfinance e troquei o `duckduckgo-search` pelo `ddgs`**, que é o nome novo do mesmo pacote. As versões da aula são de 2024 e não acompanham as mudanças que o Yahoo e o DuckDuckGo fizeram desde então.
- **Tirei o `pysqlite3-binary`** do `requirements.txt`, que não era usado no código, e fixei as versões que foram testadas.

**Agentes e ferramentas**

- **O preço era sempre de 08/08/2023 a 08/08/2024.** As datas estavam fixas no código; agora a ferramenta busca o último ano a partir de hoje.
- **O agente de preço só enxergava 10 dias do ano.** A tabela do Yahoo era transformada em texto do jeito padrão do pandas, que mostra só as 5 primeiras e as 5 últimas linhas. Agora a ferramenta manda o fechamento de cada semana e um resumo com variação, mínima e máxima.
- **A tarefa de notícias não dizia qual ação pesquisar.** O texto dela era uma f-string sem o `{ticket}`, então o agente tinha que adivinhar a ação pelo objetivo. Agora o ticker vai na tarefa.
- **Erros na busca de notícias ou no Yahoo quebravam a análise.** Agora a ferramenta devolve uma mensagem de erro para o agente, que segue com o que tiver.
- **A busca de notícias devolvia tudo num texto só**; agora cada notícia vem com título, data, fonte, resumo e link.
- **Tirei o `memory=True` dos agentes.** Na versão nova do CrewAI essa memória fica salva no disco entre uma pesquisa e outra, então análises antigas (com preços velhos ou de outra ação) podiam se misturar com a nova.
- **Removi as opções `full_output` e `max_iter` da crew** e troquei `verbose=2` por `verbose=True`, porque a versão nova não aceita mais esses valores.
- **Corrigi três textos dos prompts que começavam com uma aspa sobrando** (`""""`) e o exemplo `APPL`, que era para ser `AAPL`.

**App e notebook**

- **A chave da OpenAI estava escrita direto no código** do notebook. Agora ela fica no `.env` (no computador) ou nos Secrets (no Streamlit Cloud), e o app avisa se ela não estiver configurada.
- **Erros durante a análise mostravam o traceback do Python na tela.** Agora aparece uma mensagem de erro.
- **O ticker é limpo antes da pesquisa**: `" aapl "` vira `AAPL`, e um campo só com espaços conta como vazio.
- **Organizei o notebook** em seções com títulos e explicações, e sem a chave no código.

## 🛠️ Tecnologias

- Python
- [CrewAI](https://www.crewai.com/) (agentes, tarefas e crew)
- OpenAI (GPT)
- [yfinance](https://github.com/ranaroussi/yfinance) (preços do Yahoo Finance)
- [ddgs](https://github.com/deedy5/ddgs) (busca de notícias no DuckDuckGo)
- [Streamlit](https://streamlit.io/) e Streamlit Community Cloud
- Jupyter Notebook

## 🧠 O que eu aprendi

- O que são **LLMs** (GPT, LLaMA, Gemini) e a diferença entre perguntar direto para o modelo e usar um **agente de IA**
- Como um agente funciona: ele percebe o pedido, raciocina, age usando **ferramentas** e guarda o que já fez na **memória**
- Montar agentes com o **CrewAI** definindo `role`, `goal` e `backstory` para cada um
- Criar **tarefas** com `description` e `expected_output` e passar o resultado de uma tarefa para outra com `context`
- Usar **variáveis nos prompts** (`{ticket}`) e preencher com `crew.kickoff(inputs=...)`
- A diferença entre o processo **sequencial** e o **hierárquico**, em que um agente gerente (`manager_llm`) delega o trabalho, e quando liberar a **delegação** (`allow_delegation`)
- Criar **ferramentas** para os agentes: preços com o **yfinance** e notícias com o **DuckDuckGo**
- Limitar quantas vezes cada agente tenta responder com `max_iter` e acompanhar o raciocínio com `verbose`
- Transformar um notebook em app com o **Streamlit**: `st.sidebar`, `st.form`, `st.text_input`, `st.form_submit_button` e `st.write` mostrando Markdown
- Listar as libs no `requirements.txt` e publicar o app no **Streamlit Community Cloud**, guardando a chave da API nos **Secrets**

## 🙏 Créditos

Esse é um projeto de estudo feito acompanhando as aulas do evento **IA na Prática**, da [**Rocketseat**](https://www.rocketseat.com.br/), com o Daniel Sória. A ideia, os prompts dos agentes e o código base são do material das aulas. A imagem do topo é o app rodando na Aula 2.
