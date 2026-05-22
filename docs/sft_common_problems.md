# Common SFT Problems

## 1. Catastrophic forgetting

Symptoms:

- General capabilities get worse
- The model becomes too narrow or repetitive outside the training domain

Mitigations:

- Mix in a portion of general data
- Lower the learning rate
- Reduce the number of epochs
- Prefer LoRA over full-parameter fine-tuning

## 2. Overfitting

Symptoms:

- `train_loss` keeps going down
- `eval_loss` starts going up
- The model memorizes local phrasing too aggressively

Mitigations:

- Add more data
- Deduplicate samples
- Reduce epochs
- Lower LoRA rank
- Increase dropout

## 3. Poor data quality

Symptoms:

- The model learns wrong answers
- The model copies inconsistent formatting
- Role tone becomes unstable

Mitigations:

- Clean the dataset
- Manually inspect samples
- Enforce a consistent schema
- Remove low-quality or contradictory examples

## 4. Out-of-memory during training

Mitigations:

- Reduce batch size
- Reduce max length
- Switch to QLoRA
- Increase gradient accumulation
- Lower LoRA rank

## 5. Weak improvement after training

Checks and mitigations:

- Verify the dataset is actually aligned with the target task
- Check whether the prompt format during evaluation matches training style
- Review the validation set quality
- Compare the base model and fine-tuned model on the same prompts
- Confirm that the serving layer is really using the new adapter or merged model
