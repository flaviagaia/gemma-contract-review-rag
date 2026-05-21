# gemma-contract-review-rag

## Português

### Visão geral
`gemma-contract-review-rag` é um assistente de **contract review com RAG e geração Gemma-ready**, desenhado para transformar contratos comerciais em um **memo curto de revisão jurídica pronto para validação humana**.

O projeto combina:

1. **recuperação de cláusulas e notas de revisão**
   - exemplos de cláusulas em estilo `CUAD`;
   - notas de revisão por tipo de cláusula;
   - ranking por similaridade textual;

2. **camada determinística de risco**
   - identificação de tipos de cláusula;
   - flags objetivas como `change_of_control`, `auto_renewal` e `termination_for_convenience`;
   - classificação de risco `low`, `medium` ou `high`;

3. **camada de geração pronta para Gemma**
   - prompt estruturado para `Gemma 4`;
   - uso opcional via `transformers` quando pesos/configuração estiverem disponíveis;
   - fallback local reproduzível quando o modelo não estiver carregado.

O objetivo não é substituir advogado. O objetivo é:
- reduzir tempo de primeira leitura;
- padronizar a triagem inicial;
- tornar a revisão mais consistente;
- mostrar uma arquitetura segura de IA assistiva para contratos.

---

### Por que usar Gemma neste projeto
A página oficial do Gemma posiciona o **Gemma 4** como a linha aberta mais recente do Google DeepMind para **advanced reasoning and agentic workflows**, além de destacar uso em cloud, PCs e dispositivos pessoais. Isso torna o Gemma uma escolha muito boa para um fluxo de revisão contratual que precisa de:

- raciocínio sobre múltiplas cláusulas;
- síntese estruturada;
- execução opcional em ambiente local;
- custo e governança melhores do que um fluxo exclusivamente fechado.

Referência oficial:
- [Gemma model page](https://deepmind.google/models/gemma/)

---

### Base pública recomendada
A base pública escolhida para orientar o desenho do projeto é a **Contract Understanding Atticus Dataset (CUAD)**.

#### Por que CUAD
Segundo a página oficial da Atticus Project, o CUAD contém:
- **510 contratos**
- **13,000+ labels**
- **41 clause types**

e foi construído exatamente para apoiar **legal NLP** e **contract review**.

Referências:
- [CUAD official page](https://www.atticusprojectai.org/cuad/)
- [CUAD datasheet](https://huggingface.co/datasets/theatticusproject/cuad/resolve/main/CUAD_v1/CUAD%20v1%20ReadMe%20_%20Datasheet/Datasheet_for_Contract_Understanding_Atticus_Dataset_%28CUAD%29_v1.pdf)

#### Observação importante de uso
O datasheet do CUAD deixa claro que a base foi feita para apoiar desenvolvimento de ferramentas e **não deve ser a única base para drafting, contract management, dispute resolution ou legal advice**. Esse projeto segue exatamente essa postura:

- saída sempre marcada como **AI-assisted**
- **revisão humana obrigatória**
- nenhum texto é apresentado como parecer jurídico final

#### Como o repositório usa essa base
Este repositório **não redistribui o CUAD completo**. Em vez disso, usa uma **amostra local em estilo CUAD**, composta por:
- cláusulas comerciais sintéticas curtas;
- notas de revisão inspiradas nos tipos de cláusula do CUAD;
- contratos de demonstração leves o suficiente para rodar imediatamente.

O mapeamento para a base pública recomendada está em:
- [data/raw/public_dataset_reference.json](data/raw/public_dataset_reference.json)

---

### Arquitetura do projeto

#### 1. Corpus local
Arquivo principal:
- [src/data_factory.py](src/data_factory.py)

Essa camada materializa:

**A. clause library**
- cláusulas individuais com `clause_type`, `risk_level` e `risk_reason`

**B. knowledge documents**
- notas curtas de revisão para:
  - `change_of_control`
  - `auto_renewal`
  - `limitation_of_liability`
  - `termination_for_convenience`
  - `assignment`

**C. sample contracts**
- contratos de demonstração compostos por múltiplas cláusulas

**D. evaluation cases**
- queries curadas para medir se o retriever recupera o tipo de cláusula correto

---

#### 2. Retrieval
Arquivo principal:
- [src/retrieval.py](src/retrieval.py)

O projeto usa:
- `TfidfVectorizer(stop_words="english", ngram_range=(1, 2))`
- `cosine_similarity`

O índice combina dois tipos de documento:
- `clause_example`
- `knowledge_note`

Isso permite um fluxo híbrido de recuperação:
- **case-based retrieval** para recuperar cláusulas semelhantes;
- **knowledge-based retrieval** para recuperar orientação de revisão.

---

#### 3. Lógica de risco
Arquivo principal:
- [src/risk_logic.py](src/risk_logic.py)

Essa camada faz:
- inferência de tipo de cláusula via dicionários de palavras-chave;
- avaliação de risco por regras explícitas;
- geração de um objeto estruturado com:
  - `clause_type`
  - `risk_level`
  - `issue`
  - `rationale`

Tipos suportados no MVP:
- `change_of_control`
- `auto_renewal`
- `limitation_of_liability`
- `termination_for_convenience`
- `confidentiality`
- `assignment`
- `indemnity`
- `governing_law`

O desenho foi feito para ser:
- auditável;
- fácil de testar;
- simples de estender com mais taxonomia do CUAD.

---

#### 4. Camada Gemma-ready
Arquivo principal:
- [src/gemma_adapter.py](src/gemma_adapter.py)

Essa camada tenta inicializar uma pipeline local do `transformers` quando:
- `GEMMA_MODEL_ID` está definido
- e os pesos/tokenizer estão disponíveis no ambiente

Se isso não estiver disponível, o sistema não quebra. Ele cai para:
- `fallback_rule_guided_drafting`

Esse design foi intencional:
- o projeto continua validável no GitHub sem baixar modelo pesado;
- a integração com Gemma fica clara e pronta;
- a experiência de portfólio não depende de segredos nem de acesso a API privada.

---

#### 5. Geração do memo
Arquivo principal:
- [src/generation.py](src/generation.py)

A geração usa:
- prompt estruturado com sinais das cláusulas;
- trechos recuperados;
- issues/rationales;
- fallback local determinístico quando Gemma não está carregado.

O memo final sempre:
- resume risco global;
- lista os principais pontos;
- recomenda follow-up humano.

---

#### 6. Orquestração
Arquivo principal:
- [src/pipeline.py](src/pipeline.py)

Fluxo:
1. segmenta o contrato;
2. infere tipo e risco por cláusula;
3. recupera evidência textual;
4. monta o prompt Gemma-ready;
5. gera o memo;
6. calcula avaliação de retrieval;
7. persiste relatório final.

Saída principal:
- [data/processed/contract_review_report.json](data/processed/contract_review_report.json)

---

### Contrato técnico da saída
O pipeline retorna uma estrutura como:

```json
{
  "dataset_source": "cuad_style_local_sample",
  "overall_risk": "high",
  "runtime_mode": "fallback_rule_guided_drafting",
  "review_memo": "...",
  "clause_reviews": [...],
  "evidence": [...],
  "review_required": true,
  "disclaimer": "AI-assisted output for lawyer review only. Not legal advice."
}
```

Semântica importante:
- `overall_risk`
  risco agregado do contrato no contexto do MVP
- `runtime_mode`
  informa se a geração rodou com Gemma real ou fallback local
- `clause_reviews`
  rastreabilidade por cláusula
- `evidence`
  trilha de recuperação
- `review_required`
  reforça human-in-the-loop

---

### Avaliação e resultados atuais
O projeto inclui uma avaliação curada de retrieval:
- `evaluation_case_count = 4`
- `top1_clause_type_accuracy = 1.0`

Resultado atual do contrato de exemplo:
- `dataset_source = cuad_style_local_sample`
- `segment_count = 5`
- `clause_library_size = 8`
- `knowledge_doc_count = 5`
- `overall_risk = high`
- `runtime_mode = fallback_rule_guided_drafting`

O risco agregado fica em `high` porque o contrato de exemplo contém:
- `termination_for_convenience` unilateral;
- `assignment` relativamente amplo;
- `auto_renewal` com deadline operacional.

---

### Interfaces

#### CLI
- [main.py](main.py)

Gera o relatório final e salva:
- [data/processed/contract_review_report.json](data/processed/contract_review_report.json)

#### API
- [app.py](app.py)

Endpoints:
- `GET /health`
- `POST /review-contract`

#### Demo
- [streamlit_app.py](streamlit_app.py)

A interface permite:
- escolher contrato de amostra;
- revisar memo gerado;
- inspecionar findings por cláusula;
- ver evidências recuperadas.

---

### Ferramentas e bibliotecas
- `Python`
- `scikit-learn`
- `FastAPI`
- `pydantic`
- `Streamlit`
- `uvicorn`
- integração opcional com `transformers`

Bibliotecas usadas diretamente:
- `TfidfVectorizer`
- `cosine_similarity`
- `dataclasses`
- `json`
- `pathlib`
- `re`
- `unittest`

---

### Validação
Validações executadas no projeto:

```bash
python3 main.py
python3 -m unittest discover -s tests -v
python3 -m py_compile main.py app.py streamlit_app.py src/data_factory.py src/retrieval.py src/risk_logic.py src/gemma_adapter.py src/generation.py src/pipeline.py tests/test_project.py
```

Os testes cobrem:
- inferência de tipo de cláusula;
- detecção de alto risco em `termination_for_convenience`;
- geração de memo;
- qualidade mínima do retrieval curado.

---

### Limitações atuais
Este MVP ainda tem limites importantes:
- não roda Gemma por padrão sem pesos locais;
- usa corpus local pequeno e curado;
- não executa extração jurídica profunda por NLI;
- não substitui revisão legal;
- não trata redlines, fallback clauses ou playbooks empresariais reais.

Portanto, o projeto deve ser entendido como:

**um assistente de triagem contratual com RAG e geração Gemma-ready, não como sistema autônomo de revisão jurídica.**

---

### Próximos passos técnicos recomendados
1. Substituir o corpus local por ingestão oficial do CUAD, respeitando licenças e distribuição.
2. Adicionar embeddings densos com `EmbeddingGemma` para retrieval híbrido.
3. Incluir extração de obrigações, notice periods e consent mechanics.
4. Adicionar schema JSON para saída estruturada.
5. Conectar Gemma local via `transformers` ou runtime quantizado.
6. Criar UI com workflow de aprovação/redline.

---

## English

### Overview
`gemma-contract-review-rag` is an **AI-assisted contract review RAG system with a Gemma-ready generation layer**, designed to convert commercial contract text into a **short legal review memo ready for human validation**.

The project combines:

1. **retrieval over clauses and review notes**
   - CUAD-style clause exemplars;
   - clause-specific legal review notes;
   - textual similarity ranking;

2. **deterministic risk logic**
   - clause-type inference;
   - objective flags such as `change_of_control`, `auto_renewal`, and `termination_for_convenience`;
   - `low`, `medium`, or `high` risk assignment;

3. **Gemma-ready generation**
   - structured prompt design for `Gemma 4`;
   - optional `transformers` runtime when weights/config are available;
   - reproducible local fallback when a large model is not loaded.

The goal is not to replace a lawyer. The goal is to:
- reduce first-pass review time;
- standardize issue triage;
- improve consistency;
- demonstrate a safe contract AI architecture for public portfolio use.

---

### Why Gemma is a strong fit here
The official Gemma page positions **Gemma 4** as Google DeepMind's latest open model family for **advanced reasoning and agentic workflows**, while also emphasizing use across cloud, personal computers, and devices.

That makes Gemma a strong fit for contract review workflows that need:
- multi-clause reasoning;
- structured synthesis;
- optional local execution;
- better governance and cost control than a fully closed model path.

Reference:
- [Gemma model page](https://deepmind.google/models/gemma/)

---

### Recommended public dataset
The recommended public dataset for this project is the **Contract Understanding Atticus Dataset (CUAD)**.

#### Why CUAD
According to the official Atticus Project page, CUAD contains:
- **510 contracts**
- **13,000+ labels**
- **41 clause types**

and was created specifically to support **legal NLP** and **contract review** research.

References:
- [CUAD official page](https://www.atticusprojectai.org/cuad/)
- [CUAD datasheet](https://huggingface.co/datasets/theatticusproject/cuad/resolve/main/CUAD_v1/CUAD%20v1%20ReadMe%20_%20Datasheet/Datasheet_for_Contract_Understanding_Atticus_Dataset_%28CUAD%29_v1.pdf)

#### Important usage note
The CUAD datasheet explicitly states that the dataset is intended to support tool development and should not be the sole basis for drafting, contract management, dispute resolution, or legal advice. This repository follows that posture:

- every output is marked as **AI-assisted**
- **human legal review remains mandatory**
- nothing is presented as final legal advice

#### How this repository uses it
This repository does **not** redistribute the full CUAD corpus. Instead, it uses a **local CUAD-style sample** made of:
- short synthetic commercial clauses;
- review notes inspired by CUAD clause taxonomy;
- lightweight demo contracts that run immediately.

The mapping to the recommended public dataset is stored in:
- [data/raw/public_dataset_reference.json](data/raw/public_dataset_reference.json)

---

### Project architecture

#### 1. Local corpus layer
Primary file:
- [src/data_factory.py](src/data_factory.py)

This layer materializes:

**A. clause library**
- clause-level examples with `clause_type`, `risk_level`, and `risk_reason`

**B. knowledge documents**
- short review notes for:
  - `change_of_control`
  - `auto_renewal`
  - `limitation_of_liability`
  - `termination_for_convenience`
  - `assignment`

**C. sample contracts**
- demo contracts composed of multiple clauses

**D. evaluation cases**
- curated retrieval queries with known expected clause types

---

#### 2. Retrieval layer
Primary file:
- [src/retrieval.py](src/retrieval.py)

The retriever uses:
- `TfidfVectorizer(stop_words="english", ngram_range=(1, 2))`
- `cosine_similarity`

The index mixes two document types:
- `clause_example`
- `knowledge_note`

This enables:
- **case-based retrieval** for similar clauses;
- **knowledge-based retrieval** for review guidance.

---

#### 3. Risk logic layer
Primary file:
- [src/risk_logic.py](src/risk_logic.py)

This layer performs:
- clause-type inference using explicit keyword dictionaries;
- rule-based risk assessment;
- structured output with:
  - `clause_type`
  - `risk_level`
  - `issue`
  - `rationale`

Supported clause types in the MVP:
- `change_of_control`
- `auto_renewal`
- `limitation_of_liability`
- `termination_for_convenience`
- `confidentiality`
- `assignment`
- `indemnity`
- `governing_law`

The design is:
- auditable;
- easy to test;
- straightforward to extend toward richer CUAD taxonomy coverage.

---

#### 4. Gemma-ready generation layer
Primary file:
- [src/gemma_adapter.py](src/gemma_adapter.py)

This layer tries to initialize a local `transformers` text-generation pipeline when:
- `GEMMA_MODEL_ID` is defined
- and the corresponding model assets are available

If that is not true, the system does not fail. It falls back to:
- `fallback_rule_guided_drafting`

This is intentional:
- the repository stays fully runnable on GitHub without heavy model downloads;
- Gemma integration is still explicit and ready;
- the portfolio demo does not depend on secrets or proprietary API access.

---

#### 5. Memo generation layer
Primary file:
- [src/generation.py](src/generation.py)

Generation uses:
- a structured Gemma-ready prompt;
- clause review signals;
- retrieved evidence;
- a deterministic fallback summarizer when Gemma is unavailable.

The resulting memo always:
- summarizes overall risk;
- highlights the main issues;
- recommends human follow-up.

---

#### 6. Orchestration layer
Primary file:
- [src/pipeline.py](src/pipeline.py)

Flow:
1. segment the contract;
2. infer clause type and risk;
3. retrieve textual evidence;
4. build the Gemma-ready prompt;
5. generate the memo;
6. compute retrieval evaluation;
7. persist the final report.

Primary artifact:
- [data/processed/contract_review_report.json](data/processed/contract_review_report.json)

---

### Technical output contract
The pipeline returns a structure such as:

```json
{
  "dataset_source": "cuad_style_local_sample",
  "overall_risk": "high",
  "runtime_mode": "fallback_rule_guided_drafting",
  "review_memo": "...",
  "clause_reviews": [...],
  "evidence": [...],
  "review_required": true,
  "disclaimer": "AI-assisted output for lawyer review only. Not legal advice."
}
```

Key fields:
- `overall_risk`
  aggregate risk level for the contract in this MVP
- `runtime_mode`
  tells whether real Gemma generation or fallback drafting was used
- `clause_reviews`
  clause-level audit trail
- `evidence`
  retrieval trace
- `review_required`
  explicit human-in-the-loop control

---

### Evaluation and current results
The repository includes curated retrieval evaluation:
- `evaluation_case_count = 4`
- `top1_clause_type_accuracy = 1.0`

Current example-contract result:
- `dataset_source = cuad_style_local_sample`
- `segment_count = 5`
- `clause_library_size = 8`
- `knowledge_doc_count = 5`
- `overall_risk = high`
- `runtime_mode = fallback_rule_guided_drafting`

The aggregate risk becomes `high` because the sample contract includes:
- one-sided `termination_for_convenience`;
- relatively broad `assignment` flexibility;
- operational `auto_renewal` deadline exposure.

---

### Interfaces

#### CLI
- [main.py](main.py)

Generates and persists:
- [data/processed/contract_review_report.json](data/processed/contract_review_report.json)

#### API
- [app.py](app.py)

Endpoints:
- `GET /health`
- `POST /review-contract`

#### Demo
- [streamlit_app.py](streamlit_app.py)

The UI allows a user to:
- select a sample contract;
- inspect the generated review memo;
- review clause findings;
- inspect retrieved evidence.

---

### Tools and libraries
- `Python`
- `scikit-learn`
- `FastAPI`
- `pydantic`
- `Streamlit`
- `uvicorn`
- optional integration with `transformers`

Directly used libraries/components:
- `TfidfVectorizer`
- `cosine_similarity`
- `dataclasses`
- `json`
- `pathlib`
- `re`
- `unittest`

---

### Validation
Validated with:

```bash
python3 main.py
python3 -m unittest discover -s tests -v
python3 -m py_compile main.py app.py streamlit_app.py src/data_factory.py src/retrieval.py src/risk_logic.py src/gemma_adapter.py src/generation.py src/pipeline.py tests/test_project.py
```

Tests cover:
- clause-type inference;
- high-risk `termination_for_convenience` detection;
- memo generation;
- minimum retrieval quality on the curated evaluation set.

---

### Current limitations
This MVP still has important limitations:
- Gemma is not executed by default without local weights;
- the local corpus is small and curated;
- it does not perform deep legal NLI over long documents;
- it does not replace legal review;
- it does not yet handle redlines, fallback clauses, or enterprise playbooks.

So this repository should be understood as:

**a contract-triage assistant with RAG and a Gemma-ready generation layer, not an autonomous legal review system.**

---

### Recommended next technical steps
1. Replace the local sample with ingestion from official CUAD-compatible sources, respecting license and distribution boundaries.
2. Add dense retrieval with `EmbeddingGemma`.
3. Extract obligations, notice periods, and consent mechanics explicitly.
4. Add a JSON schema for structured review output.
5. Connect local Gemma inference through `transformers` or quantized runtime.
6. Build a full review and redline approval workflow.
