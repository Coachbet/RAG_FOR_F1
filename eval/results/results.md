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

### Classifier (held-out test set, 43 examples)
| Model | Test accuracy | Test macro-F1 |
|---|---|---|
| majority class | 37% | 0.14 |
| base model (no fine-tuning) | 30% | 0.17 |
| zero-shot embeddings (intfloat/multilingual-e5-small) | 23% | 0.14 |
| plain prompt (groq/openai/gpt-oss-120b) | 42% | 0.32 |
| fine-tuned DistilBERT | 42% | 0.33 |

Learning curve (fine-tuned DistilBERT, test accuracy):
| Training examples | Test accuracy |
|---|---|
| 50 | 44% |
| 150 | 37% |
| 212 | 33% |

Notes:
- The training is not fully deterministic. The seed (42) is set inside the training function, but the classification head is created before it, so its random initialisation is not fixed. The 212-example point of the curve (33%) and the headline run (42%) use the same data and recipe, and differ only because of this.
- The hand-written hard set has 0 examples, so there are no hard-set results.
- With 43 test examples, one example is worth 2.3 points. The fine-tuned model (42%, F1 0.33) and the plain prompt (42%, F1 0.32) are not significantly different.
