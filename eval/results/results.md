### Retrieval (test split, k=4, intfloat/multilingual-e5-small)
| Mode | Questions | Hit rate@k | Hit@1 | MRR |
|---|---|---|---|---|
| dense | 15 | 80% | 80% | 0.80 |
| hybrid | 15 | 93% | 67% | 0.78 |

### Answers (test split, 20 questions, LLM openai/gpt-oss-120b, retrieval hybrid, MIN_SCORE 0.86)
| System | Unanswerable refused | Answerable wrongly refused | Correct | Correct or partial | Citation accuracy | LLM calls saved |
|---|---|---|---|---|---|---|
| rag | 100% | 13% | 60% | 80% | 38% | 7 |
| no_rag | 80% | 0% | 20% | 33% | 0% | 0 |

### Retrieval (test split, k=4, intfloat/multilingual-e5-small)
| Mode | Questions | Hit rate@k | Hit@1 | MRR |
|---|---|---|---|---|
| dense | 15 | 80% | 80% | 0.80 |
| hybrid | 15 | 93% | 67% | 0.78 |

### Answers (test split, 20 questions, LLM openai/gpt-oss-120b, retrieval hybrid, MIN_SCORE 0.86)
| System | Unanswerable refused | Answerable wrongly refused | Correct | Correct or partial | Citation accuracy | LLM calls saved |
|---|---|---|---|---|---|---|
| rag | 100% | 13% | 73% | 87% | 85% | 7 |
| no_rag | 80% | 0% | 20% | 33% | 0% | 0 |

### Answers (test split, 20 questions, LLM openai/gpt-oss-120b, retrieval hybrid, MIN_SCORE 0.86)
| System | Unanswerable refused | Answerable wrongly refused | Correct | Correct or partial | Citation accuracy | LLM calls saved |
|---|---|---|---|---|---|---|
| rag | 100% | 13% | 67% | 73% | 85% | 7 |
| no_rag | 80% | 0% | 20% | 33% | 0% | 0 |

### Retrieval (test split, k=4, intfloat/multilingual-e5-small)
| Mode | Questions | Hit rate@k | Hit@1 | MRR |
|---|---|---|---|---|
| dense | 15 | 80% | 80% | 0.80 |
| hybrid | 15 | 93% | 67% | 0.80 |

### Answers (test split, 20 questions, LLM openai/gpt-oss-120b, retrieval hybrid, MIN_SCORE 0.86)
| System | Unanswerable refused | Answerable wrongly refused | Correct | Correct or partial | Citation accuracy | LLM calls saved |
|---|---|---|---|---|---|---|
| rag | 100% | 13% | 73% | 80% | 85% | 7 |

### Answers (test split, 20 questions, LLM openai/gpt-oss-120b, retrieval hybrid, MIN_SCORE 0.86)
| System | Unanswerable refused | Answerable wrongly refused | Correct | Correct or partial | Citation accuracy | LLM calls saved |
|---|---|---|---|---|---|---|
| rag | 100% | 13% | 67% | 87% | 85% | 7 |

### Answers (test split, 20 questions, LLM openai/gpt-oss-120b, retrieval hybrid, MIN_SCORE 0.86)
| System | Unanswerable refused | Answerable wrongly refused | Correct | Correct or partial | Citation accuracy | LLM calls saved |
|---|---|---|---|---|---|---|
| rag | 100% | 13% | 80% | 87% | 85% | 7 |

### Answers (test split, 20 questions, LLM openai/gpt-oss-120b, retrieval hybrid, MIN_SCORE 0.86)
| System | Unanswerable refused | Answerable wrongly refused | Correct | Correct or partial | Citation accuracy | LLM calls saved |
|---|---|---|---|---|---|---|
| rag | 100% | 13% | 67% | 80% | 85% | 7 |
| no_rag | 60% | 0% | 20% | 33% | 0% | 0 |

### Classifier (held-out test set and hand-written hard set)
| Model | Test accuracy | Test macro-F1 | Hard accuracy | Hard macro-F1 |
|---|---|---|---|---|
| majority class | 37% | 0.14 | n/a | n/a |
| base model (no fine-tuning) | 30% | 0.17 | n/a | n/a |
| zero-shot embeddings (intfloat/multilingual-e5-small) | 23% | 0.14 | n/a | n/a |
| plain prompt (groq/openai/gpt-oss-120b) | 42% | 0.32 | n/a | n/a |
| fine-tuned DistilBERT | 42% | 0.33 | n/a | n/a |

| Training examples | Test accuracy | Hard accuracy |
|---|---|---|
| 50 | 44% | nan% |
| 150 | 37% | nan% |
| 212 | 33% | nan% |

