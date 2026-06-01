# DeepSeek V4 Flash Pricing & Cost Computation

## Official Pricing (as of May 2026)

| Source | Input ($/1M tokens) | Output ($/1M tokens) |
|--------|:-------------------:|:--------------------:|
| OpenRouter | $0.10 | $0.20 |
| DeepSeek API Docs (direct) | $0.14 | — |

## Cost Formula

```
Cost = (input_tokens / 1_000_000) × input_price + (output_tokens / 1_000_000) × output_price
```

## Example: 7 days of Hermes usage

Using DeepSeek V4 Flash at OpenRouter pricing:

```
Input:  870,162 tokens × $0.10 / 1M = $0.087
Output: 142,028 tokens × $0.20 / 1M = $0.028
Total: ~$0.12 (12 cents)
```

## Comparison with Other Models

Same token volume at different pricing:

| Model | Input ($/1M) | Output ($/1M) | Estimated 7-day cost |
|-------|:-----------:|:------------:|:--------------------:|
| DeepSeek V4 Flash | $0.10 | $0.20 | **$0.12** |
| DeepSeek V4 Pro | $1.74 | $4.00 | **$2.08** |
| Claude Haiku 3.5 | $0.80 | $4.00 | **$1.26** |
| Claude Sonnet 4 | $3.00 | $15.00 | **$4.74** |
| Claude Opus 4 | $15.00 | $75.00 | **$23.70** |

## Python Quick Compute

```python
def deepseek_v4_flash_cost(input_tokens: int, output_tokens: int) -> float:
    """Return cost in USD for DeepSeek V4 Flash at OpenRouter pricing."""
    return (input_tokens / 1_000_000 * 0.10) + (output_tokens / 1_000_000 * 0.20)

# From hermes insights output
print(f"${deepseek_v4_flash_cost(870162, 142028):.4f}")  # ~$0.1150
```

## Updating cc-switch model_pricing table

If `cc-switch.db`'s `model_pricing` table is missing DeepSeek models:

```bash
cd ~/.cc-switch && python3 -c "
import sqlite3
conn = sqlite3.connect('cc-switch.db')
cur = conn.cursor()
cur.execute('''
    INSERT OR REPLACE INTO model_pricing
    (model_id, display_name, input_cost_per_million, output_cost_per_million)
    VALUES (?, ?, ?, ?)
''', ('deepseek-v4-flash', 'DeepSeek V4 Flash', '0.10', '0.20'))
conn.commit()
print('Added deepseek-v4-flash pricing')
"
```
