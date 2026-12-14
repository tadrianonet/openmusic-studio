# Instalação
Pré-requisitos detectados: macOS ARM64, Python 3.11 em `/opt/homebrew/bin/python3.11`, FFmpeg/FFprobe.
`make setup`, `make doctor` e `make test` funcionam sem baixar dependências.

## Estado em 13/12/2026
A rede voltou. `git ls-remote` devolveu `ca1e85fe9430179831e6bc6be790c332190a3866`.
`uv` 0.13.15 está em `~/.local/bin` e o binário é ARM64.
O upstream está em `engines/acestep/upstream`, ignorado pelo Git, com ambiente próprio em Python 3.11.16 ARM64.
`make ui` sobe a Gradio em `127.0.0.1:7860`, idioma `pt`, sem `--share` e sem atualizar a revisão.
MPS respondeu `True` e o MLX usou `Device(gpu, 0)`. O ACE-Step mediu 17,8 GB de memória unificada e classificou `tier6a`.
O pacote oficial `ACE-Step/Ace-Step1.5` declara licença MIT e foi baixado em `data/acestep/checkpoints`. Ele inclui turbo, VAE, Qwen3-Embedding-0.6B e o LM 1.7B. A geração de teste carregou só turbo, VAE e o codificador de texto.

## Retomada com rede disponível
1. Reexecutar `git ls-remote https://github.com/ACE-Music/ACE-Step-1.5.git HEAD` e registrar o commit.
2. Instalar uv no ambiente do projeto, conforme instruções oficiais, e verificar arquitetura ARM64.
3. Clonar upstream em `engines/acestep/upstream` e fixar a revisão realmente validada.
4. Ler pyproject e guia macOS dessa revisão; instalar em ambiente separado com Python 3.11/3.12.
5. Baixar apenas o modelo mínimo necessário; confirmar licença e arquivos compartilhados.
6. Validar MPS/MLX em runtime. Começar com turbo, uma geração, 30 s, sem LM se possível.
7. Validar áudio com FFprobe e sinal real; medir memória/tempo e repetir sem rede.

Referência consultada: https://github.com/ACE-Music/ACE-Step-1.5
Comandos upstream documentados: `uv sync`, `uv run acestep-download`, `uv run acestep-api`.
Não executar servidor upstream antes de conferir bind local e política de downloads automáticos.
