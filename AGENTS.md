# AGENTS.md

## Project identity

This repository is a multi-role dialogue system built with:

- FastAPI
- RAG
- Redis memory
- Milvus retrieval

The online serving path is an application system, not a model training project.

## SFT boundary

SFT fine-tunes the underlying base model.

SFT does **not** mean training the FastAPI application, the RAG pipeline, or the project source code itself.

When working on SFT-related tasks:

- treat model fine-tuning as an offline experiment workflow
- keep the web service and RAG serving pipeline separate
- only swap the model used by the LLM calling layer after fine-tuning

## Protected core chain

Do not casually modify the main serving chain or its behavior.

Protected areas include:

- `/chat`
- `/health`
- `debug_trace`
- Redis memory flow
- Milvus retriever flow
- `prompt_builder`
- `llm_service`

If a task requires touching one of these areas, keep the change minimal, explain why it is necessary, and avoid unrelated refactors.

## training directory rules

The `training/` directory is reserved for SFT experiment management only.

Allowed contents:

- fine-tuning experiment scripts
- dataset samples
- dataset validation or split tools
- configuration templates
- training report templates
- experiment outputs placeholders

Do not move FastAPI, Redis, Milvus, or RAG serving logic into `training/`.

## docs directory rules

The `docs/` directory should contain documentation such as:

- SFT and RAG boundary explanations
- SFT common problems and troubleshooting notes
- integration guidance for replacing the serving model after fine-tuning

## Testing requirement

After each code or project-file modification, run the existing project test command:

```powershell
python dev.py fast
```

If the project later changes its standard test command, use the project-approved command instead.

## Dependency restraint

If there is no real local training environment, do not force-install large training dependencies.

In that situation:

- keep configuration templates
- keep helper scripts lightweight
- keep documentation complete
- avoid adding heavyweight training frameworks as mandatory runtime dependencies

## Safety and data handling

Do not commit:

- real API keys
- real model weights
- private datasets
- secrets from a local training environment
