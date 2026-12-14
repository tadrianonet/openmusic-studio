# Progresso — 13/12/2026
## Ponto de partida
Workspace vazio, sem Git, documentos ou testes. Especificação de 1.589 linhas lida integralmente.
Nenhuma fase previamente concluída. Fase 0 parcial; Fase 1 iniciada. Nenhuma fase completa declarada.

## Implementado
- Instruções de continuidade, README, roadmap e arquitetura.
- Diagnóstico reproduzível sem persistir identificadores pessoais.
- Fila SQLite WAL com claim transacional, limite de um job, eventos e recuperação explícita.
- Processamento real FFprobe/FFmpeg para exportar MP3/WAV sem sobrescrever originais.
- Setup isolado e testes sem dependências de terceiros.
- ACE-Step 1.5 fixado em `ca1e85fe9430179831e6bc6be790c332190a3866`, ambiente separado e `make ui` em `127.0.0.1:7860`.

## Diagnóstico
Apple M5 ARM64, 24 GB, macOS 26.6.2, ~535 GiB livres.
Python padrão 3.9.6; usar Python Homebrew 3.11. Node 20.20.2, FFmpeg 9.0.2.
Git/Homebrew/Ollama presentes; Ollama sem servidor ativo. pnpm ausente no PATH.
`uv` 0.13.15 ARM64 fica em `~/.local/bin`, fora do PATH padrão do shell.
FastAPI, SQLAlchemy e pytest continuam ausentes no Python da API.
torch e MLX estão só no ambiente do ACE-Step. MPS e MLX responderam em runtime nesse ambiente.

## Bloqueios observados
O bloqueio de DNS de GitHub e PyPI não se repetiu nesta sessão.
`uv` 0.13.15 ARM64 instalado em `~/.local/bin`.
Dependências do ACE-Step instaladas no ambiente de `engines/acestep/upstream`.
Pesos do pacote principal em `data/acestep/checkpoints` (9,4 GB): turbo 4,5 GB, VAE 322 MB, Qwen3-Embedding 1,1 GB e o arquivo do LM 1,7B com 3,5 GB. O LM não foi carregado na geração.
O runtime mediu 17,8 GB de memória unificada, não os 24 GB físicos do diagnóstico.

## Testes
Antes desta etapa: `make test` passou, 7 testes, 0 falhas, 0 skips.
`uv sync --python /opt/homebrew/bin/python3.11` concluiu; o Python do ambiente é ARM64 3.11.16.
Sonda de runtime: `torch.backends.mps.is_available()` retornou `True`; `mlx.core` usou `Device(gpu, 0)`.
`make ui` escuta em `127.0.0.1:7860`. `curl` recebeu HTTP 200.
A página Gradio carregou em português no navegador. O checkbox "Inicializar LM 5Hz" veio marcado pelo padrão `tier6a`, porque o serviço não foi inicializado na subida.
Depois das alterações de inicialização e documentação, `make test` passou de novo: 7 testes, 0 falhas, 0 skips.
Antes e depois de ampliar o `.gitignore` e reescrever o README, `make test` passou: 7 testes, 0 falhas, 0 skips.
`make peace-rap` gerou um WAV real de 30,000 s. FFprobe confirmou PCM 16-bit, 48 kHz, estéreo. O pico depois da normalização foi 0,891.
Separação e transcrição não foram executadas.

## Próxima tarefa
A geração de 30 s com o turbo e sem o LM já foi medida. Repetir uma vez sem rede para confirmar o uso offline.
Não assumir que a Gradio do upstream satisfaz a Fase 1 ou a Fase 3.
Depois implementar API/FastAPI, frontend/Next.js, contratos, migrations e workers.
Não publicar em remoto.

## Modelos instalados pelo projeto
Pacote `ACE-Step/Ace-Step1.5` baixado do Hugging Face. A ficha declara licença MIT.
Inferência turbo medida em docs/BENCHMARK.md. O áudio gerado não entra no Git.
