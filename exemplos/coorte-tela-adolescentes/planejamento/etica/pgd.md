# Plano de Gestão de Dados (PGD)

**Projeto:** Tempo de tela e sintomas depressivos em adolescentes escolares
**Versão / data:** 1 — 2026-11-25

## 1. Dados

| Conjunto | Origem | Tipo e formato | Volume estimado |
|---|---|---|---|
| Questionários (3 ondas) | primário | digitados em REDCap, exportados em CSV | ~1.400 participantes × 3 ondas |

## 2. Documentação e metadados

Dicionário de dados em `dados/dicionario.csv`; scripts R versionados em `analise/`.

## 3. Ética e LGPD

Dados sensíveis de saúde de adolescentes (LGPD art. 11, II, c). Pseudonimização
na digitação; a chave código–nome fica em arquivo criptografado, separada da base.

## 4. Armazenamento

Servidor institucional com acesso restrito à equipe; cópia criptografada semanal.
`dados/brutos/` é somente leitura.

## 5. Compartilhamento e preservação

Base anonimizada no Dataverse institucional após a publicação, licença CC BY 4.0;
guarda por 5 anos após o término.

## 6. Responsabilidades

Pesquisador responsável: guarda da chave e das cópias. Orientador: revisão anual do plano.
