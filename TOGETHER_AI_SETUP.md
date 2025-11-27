# Together.ai Configuration for Strix Enhanced

## Quick Setup

The Strix Enhanced dashboard is now configured to use Together.ai for LLM-powered security scanning.

## Environment Variables

Create a `.env` file in the project root with:

```bash
# Together.ai Configuration
STRIX_LLM=together_ai/meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo
LLM_API_KEY=your-together-ai-api-key-here
LLM_API_BASE=https://api.together.xyz/v1

# Optional: Use a different Together.ai model
# STRIX_LLM=together_ai/mistralai/Mixtral-8x7B-Instruct-v0.1
# STRIX_LLM=together_ai/meta-llama/Llama-2-70b-chat-hf
```

## Getting Your Together.ai API Key

1. Sign up at [Together.ai](https://together.ai)
2. Go to your [API Keys page](https://api.together.xyz/settings/api-keys)
3. Create a new API key
4. Copy the key and add it to your `.env` file

## Available Together.ai Models

You can use any model from Together.ai. Popular options:

- `together_ai/meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo` (default, recommended)
- `together_ai/mistralai/Mixtral-8x7B-Instruct-v0.1`
- `together_ai/meta-llama/Llama-2-70b-chat-hf`
- `together_ai/teknium/OpenHermes-2.5-Mistral-7B`

See [Together.ai Models](https://docs.together.ai/docs/models-inference) for the full list.

## Restart Services

After updating your `.env` file:

```bash
docker-compose restart strix-api
```

## Using the Dashboard

1. Open http://localhost:8080
2. Click "New Scan"
3. Enter a target URL (e.g., `https://example.com`)
4. The scan will run using Together.ai and stream results in real-time

## Troubleshooting

### API Key Not Working

- Verify your API key is correct
- Check that you have credits/quota on Together.ai
- Ensure `LLM_API_BASE` is set to `https://api.together.xyz/v1`

### Model Not Found

- Check the model name format: `together_ai/org/model-name`
- Verify the model is available on Together.ai
- Try a different model from the list above

### Scan Not Starting

- Check container logs: `docker-compose logs strix-api`
- Verify environment variables: `docker-compose exec strix-api env | grep LLM`
- Ensure Docker is running and containers are healthy

