---
name: weights-and-biases
description: "W&B: log ML experiments, sweeps, model registry, dashboards. 触发词：wandb, weights and biases, experiment tracking, mlflow alternative"
---

# Weights & Biases: ML Experiment Tracking & MLOps

> **v1.1.0 · 2026-06-03** — 优化版本：添加🔴检查点、🔴失败模式、🚫黑名单、验证清单

---

## 🔴 检查点

| 检查点 | 触发条件 |
|--------|----------|
| **CHECKPOINT-1** | 初始化前 | 确认 `wandb` 已安装且已登录 |
| **CHECKPOINT-2** | 记录指标前 | 确认 `run` 已初始化 |
| **CHECKPOINT-3** | 上传前 | 确认文件路径有效 |
| **STOP** | 未登录 | 运行 `wandb login` |

---

## 何时使用

- **Track ML experiments** with automatic metric logging
- **Visualize training** in real-time dashboards
- **Compare runs** across hyperparameters
- **Optimize hyperparameters** with automated sweeps
- **Manage model registry** with versioning
- **Collaborate on ML projects** with team workspaces

---

## Prerequisites

### 安装

```bash
pip install wandb
wandb login
```

### 验证登录状态

```bash
wandb whoami
```

---

## 快速开始

### Basic Experiment Tracking

```python
import wandb

# Initialize a run
run = wandb.init(
    project="my-project",
    config={
        "learning_rate": 0.001,
        "epochs": 10,
        "batch_size": 32
    }
)

# Training loop
for epoch in range(run.config.epochs):
    train_loss = train_epoch()
    val_loss = validate()
    
    # Log metrics
    wandb.log({
        "epoch": epoch,
        "train/loss": train_loss,
        "val/loss": val_loss
    })

wandb.finish()
```

### 与 PyTorch 集成

```python
import torch
import wandb

wandb.init(project="pytorch-demo", config={"lr": 0.001, "epochs": 10})

for epoch in range(wandb.config.epochs):
    for batch_idx, (data, target) in enumerate(train_loader):
        output = model(data)
        loss = criterion(output, target)
        
        loss.backward()
        optimizer.step()
        
        if batch_idx % 100 == 0:
            wandb.log({"loss": loss.item(), "epoch": epoch})

# Save model
torch.save(model.state_dict(), "model.pth")
wandb.save("model.pth")
wandb.finish()
```

---

## 核心概念

### 1. Projects and Runs

```python
run = wandb.init(
    project="image-classification",
    name="resnet50-experiment-1",
    tags=["baseline", "resnet"],
    notes="First baseline run"
)
```

### 2. Configuration Tracking

```python
config = {
    "model": "ResNet50",
    "learning_rate": 0.001,
    "batch_size": 32,
    "epochs": 50
}

wandb.init(project="my-project", config=config)
lr = wandb.config.learning_rate  # 访问配置
```

### 3. Metric Logging

```python
# Log scalars
wandb.log({"loss": 0.5, "accuracy": 0.92})

# Log multiple metrics
wandb.log({
    "train/loss": train_loss,
    "val/loss": val_loss,
    "epoch": epoch
})

# Log media
wandb.log({"examples": [wandb.Image(img) for img in images]})
```

### 4. Model Checkpointing

```python
# Upload to W&B
wandb.save("checkpoint.pth")

# Or use Artifacts (recommended)
artifact = wandb.Artifact('model', type='model')
artifact.add_file('checkpoint.pth')
wandb.log_artifact(artifact)
```

---

## Hyperparameter Sweeps

### Define Sweep Configuration

```python
sweep_config = {
    'method': 'bayes',
    'metric': {'name': 'val/accuracy', 'goal': 'maximize'},
    'parameters': {
        'learning_rate': {'distribution': 'log_uniform', 'min': 1e-5, 'max': 1e-1},
        'batch_size': {'values': [16, 32, 64, 128]},
        'optimizer': {'values': ['adam', 'sgd', 'rmsprop']}
    }
}

sweep_id = wandb.sweep(sweep_config, project="my-project")
```

### Run Sweep

```python
def train():
    run = wandb.init()
    lr = wandb.config.learning_rate
    # ... training code ...
    wandb.log({"val/accuracy": val_acc})

wandb.agent(sweep_id, function=train, count=50)
```

### Sweep Strategies

| 方法 | 说明 |
|------|------|
| `grid` | 穷举搜索 |
| `random` | 随机搜索 |
| `bayes` | 贝叶斯优化（推荐） |

---

## Artifacts

### Log Artifacts

```python
artifact = wandb.Artifact(
    name='training-dataset',
    type='dataset',
    description='ImageNet training split'
)
artifact.add_file('data/train.csv')
wandb.log_artifact(artifact)
```

### Use Artifacts

```python
run = wandb.init(project="my-project")
artifact = run.use_artifact('training-dataset:latest')
artifact_dir = artifact.download()
data = load_data(f"{artifact_dir}/train.csv")
```

---

## Integration Examples

### HuggingFace Transformers

```python
from transformers import Trainer, TrainingArguments

training_args = TrainingArguments(
    output_dir="./results",
    report_to="wandb",
    run_name="bert-finetuning"
)

trainer = Trainer(model=model, args=training_args, ...)
trainer.train()  # 自动日志到W&B
```

### PyTorch Lightning

```python
from pytorch_lightning import Trainer
from pytorch_lightning.loggers import WandbLogger

wandb_logger = WandbLogger(project="lightning-demo", log_model=True)
trainer = Trainer(logger=wandb_logger, max_epochs=10)
trainer.fit(model, datamodule=dm)
```

### Keras/TensorFlow

```python
from wandb.keras import WandbCallback

model.fit(
    x_train, y_train,
    validation_data=(x_val, y_val),
    epochs=10,
    callbacks=[WandbCallback()]
)
```

---

## Best Practices

### 1. Organize with Tags and Groups

```python
wandb.init(
    project="my-project",
    tags=["baseline", "resnet50"],
    group="resnet-experiments",
    job_type="train"
)
```

### 2. Log Everything Relevant

```python
wandb.log({
    "gpu/util": gpu_utilization,
    "git_commit": git_commit_hash,
    "data/train_size": len(train_dataset)
})
```

### 3. Use Descriptive Names

```python
# ✅ Good
wandb.init(project="nlp-classification", name="bert-base-lr0.001-bs32")

# ❌ Bad
wandb.init(project="nlp", name="run1")
```

### 4. Offline Mode for Unstable Connections

```python
import os
os.environ["WANDB_MODE"] = "offline"
# ... run training ...
# Later: wandb sync <run_directory>
```

---

## 🔴 失败模式编码

| 失败场景 | 触发信号 | 应对策略 |
|---------|----------|----------|
| **未登录W&B** | 401 Unauthorized | 运行 `wandb login` |
| **Run未初始化** | AttributeError | 先调用 `wandb.init()` |
| **网络超时** | 上传失败 | 使用离线模式，稍后同步 |
| **API限流** | 429 Too Many Requests | 减少日志频率，使用batch |
| **Artifacts冲突** | 版本冲突 | 使用唯一artifact名称 |

---

## 🚫 反例与黑名单

### 禁止的操作

| 操作 | 问题 | 正确做法 |
|------|------|---------|
| **不验证登录状态** | 401错误 | 先运行 `wandb whoami` |
| **频繁log小数值** | API限流 | 使用 `log_frequency` 参数 |
| **不设置project** | 数据混乱 | 始终指定project名称 |
| **不finish run** | 数据不完整 | 训练结束调用 `wandb.finish()` |

### 禁止的模式

- ❌ 不登录直接调用wandb.log()
- ❌ 在循环中每次迭代都log（应batch）
- ❌ 不设置run name导致难以追踪

---

## 验证清单

- [ ] `wandb --version` 显示版本
- [ ] `wandb whoami` 显示用户
- [ ] Project已创建
- [ ] Run已初始化
- [ ] 指标已正确记录
- [ ] Run已正常finish

---

## 参考资源

- **Documentation:** https://docs.wandb.ai
- **GitHub:** https://github.com/wandb/wandb
- **Examples:** https://github.com/wandb/examples

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 1.1.0 | 2026-06-03 | 添加🔴检查点+失败模式+黑名单+验证清单 |
| 1.0.0 | - | 初始版本 |