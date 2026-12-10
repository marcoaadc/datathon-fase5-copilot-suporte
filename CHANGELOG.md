# Changelog

Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/); versões seguem [SemVer](https://semver.org/lang/pt-BR/).

## [1.2.0] - 2026-12-10

Resultado de uma revisão feita como o avaliador faria: clone limpo, roteiro do README executado ao pé da letra e leitura critério a critério.

### Corrigido

- **Roteiro do README falhava no Windows.** O `curl` de um terminal Windows envia texto acentuado fora de UTF-8 e a API respondia 400 a toda pergunta em português. O corpo agora é reinterpretado como Windows-1252 (cabeçalho `X-Body-Transcoded` na resposta); um corpo indecifrável recebe um 400 que explica o problema.
- **Perguntas em maiúsculas falhavam na busca.** O modelo de embeddings diferencia maiúsculas de minúsculas: só 57% das perguntas em maiúsculas passavam no portão de relevância. Uma pergunta quase toda em maiúsculas vai para o embedding em minúsculas (96,7% passam; top-4 de volta a 98,3%).
- **Compose.** Chaves passadas por variável de ambiente em vez de `env_file` com sintaxe que exige Compose 2.24 ou mais novo.

### Adicionado

- **Roteiro de demonstração multiplataforma** (`scripts/demo.py`, `make demo`): doze passos com a biblioteca padrão do Python, sem depender de `curl`.
- **Conferência do LLM na subida.** Uma chamada mínima valida chave e nome do modelo; o resultado aparece em `GET /info` (`llm.status`) e no log.
- **Verificação da receita da imagem em Linux** (`scripts/verify_image_recipe.sh`): executa os passos do Dockerfile sem Docker, com tudo somente leitura e usuário não-root, e roda o teste de fumaça.
- **Robustez à forma de digitar** na avaliação da busca (sem acentos, minúsculas, maiúsculas).
- **Capturas de tela** do MLflow (run de treino, Model Registry), do Swagger e dos relatórios do Evidently em `docs/img/`.
- **LGPD.** Distinção entre mascaramento e anonimização (art. 12), encarregado e governança (arts. 41 e 50).
- Mensagem acionável quando o servidor MLflow não responde; página raiz no GitHub Pages.

### Alterado

- O README diz, já na seção de execução com Docker, que a imagem ainda não foi construída e o que foi verificado; o exemplo de resposta com LLM é rotulado como ilustrativo.

## [1.1.0] - 2026-11-23

### Adicionado

- **Atribuição causal da degradação.** Os quatro mecanismos de drift são ligados e desligados em todas as 16 combinações (3 seeds cada) e a queda do modelo é repartida por valores de Shapley (`drift/attribution.py`, `reports/drift/attribution.json`, run `drift-atribuicao` no MLflow). Resultado: o idioma responde por 85% da queda de acurácia; a mudança na mistura de filas dispara drift mas melhora a acurácia; os mecanismos são quase aditivos.
- **LGPD.** Teste de balanceamento do legítimo interesse na estrutura do guia da ANPD; transferência internacional pelas cláusulas-padrão da Resolução CD/ANPD nº 19/2024; artigos 10, 11, 18, 37, 38, 39, 46 e 48 mapeados para controles concretos.
- **Relatórios no GitHub Pages.** Página de índice em `reports/index.html` com os relatórios do Evidently, a avaliação da busca e o resumo do MLflow.
- **README.** Guia rápido por critério de avaliação, com peso e link para cada seção.

### Alterado

- O resumo do MLflow passa a listar o run de atribuição com os valores de Shapley por métrica.

## [1.0.0] - 2026-11-20

Primeira entrega: copilot de suporte de ponta a ponta para o Datathon da Fase 5.

### Adicionado

- **Triagem.** Ingestão do dataset público com revisão e hash fixos, limpeza compartilhada entre treino e API, partição por grupos de paráfrases, seleção entre oito candidatos lineares por F1 macro, registro do modelo com conferência de integridade.
- **Rastreamento.** Experimentos no MLflow com runs aninhados por candidato, métricas de teste, matriz de confusão, perfil de referência e modelo no Model Registry; resumo versionado em `reports/mlflow/summary.md`.
- **API FastAPI.** `POST /triage`, `POST /chat`, `POST /tickets` (fluxo completo), `GET /drift`, `/info`, `/health`, `/ready` e `/metrics`; contrato Pydantic (texto de 1 a 1000 caracteres, campos desconhecidos rejeitados), envelope único de erro, chave de API opcional e limite de requisições.
- **RAG.** Leitura de PDF com LangChain, chunking por seção, embeddings multilíngues locais, busca híbrida FAISS + BM25 com RRF, portão de relevância, LLM da OpenAI ou do Gemini e modo extrativo quando não há LLM.
- **Guardrails.** Nove regras de entrada com normalização anti-evasão, quarentena de trechos do PDF com instruções embutidas, quatro regras de saída (vazamento de prompt, citação obrigatória, valores fora do manual, troca de papel).
- **Privacidade.** Mascaramento de CPF, CNPJ, RG, cartão, e-mail, telefone, CEP, data de nascimento, MAC, IP público, senha e nome antes do envio ao LLM; nenhum conteúdo em logs ou erros.
- **Drift.** Dez features monitoradas, simulador com quatro mecanismos (idioma, mistura de filas, ruído, truncamento), relatórios do Evidently para três cenários e monitor por PSI em janela deslizante na API.
- **Avaliação.** Suíte de ataques e perguntas legítimas, conjunto cego escrito por revisor independente, avaliação da busca com ablação (densa, lexical, híbrida) e varredura do limiar de relevância.
- **Engenharia.** Imagem Docker multi-stage não-root com o modelo de embeddings embarcado, `docker-compose` com MLflow, `requirements.txt` com hashes gerado do lock, workflow de CI com lint, testes em Python 3.10 a 3.12 e teste de fumaça do container sem rede (ainda não executado: o Actions da conta está bloqueado; a receita da imagem foi reproduzida em Linux com Python 3.12).
- **Documentação.** README com arquitetura de nuvem e LGPD, seis ADRs, referência de guardrails, guia de drift, model card e runbook.

### Decisões registradas durante o desenvolvimento

- A partição aleatória inicial inflava a acurácia (perto de 0,70) por memorização de paráfrases; a partição por grupos trouxe o número honesto (0,634).
- A primeira versão das regras de guardrail bloqueou 38 de 51 ataques do conjunto cego; as falhas viraram generalizações das regras, e a primeira medição ficou registrada como a estimativa de eficácia.
- A detecção de vazamento do prompt só reconhecia o canário e duas frases fixas; um teste mostrou que copiar o início do prompt passava. Passou a comparar sequências de palavras da resposta com o prompt inteiro.
- O PSI próprio era cego a features concentradas em zero (`non_ascii_ratio`); o perfil de referência ganhou um limite logo acima do valor típico.
- Uma revisão independente do código, feita antes da entrega, encontrou e levou à correção de: máscara de senha que mutilava perguntas comuns ("esqueci a senha e preciso..."); checagem de valores da saída por trecho de texto em vez de valor inteiro; detecção de vazamento que bloquearia a abertura "com base nos trechos do manual"; oito falsos positivos e dois bypasses nas regras de entrada; preflight de CORS barrado pela autenticação; limite de corpo contornável por envio em blocos; chave de API vazia aceita como válida; piso do monitor de drift baixo demais (alarme falso por ruído amostral); e o servidor MLflow do compose recusando o nome do serviço como host.
