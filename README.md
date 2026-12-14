# OpenMusic Studio
Estúdio de música local para Apple Silicon. A geração usa o ACE-Step 1.5 na própria máquina, sem conta, sem GPU na nuvem e sem enviar letra ou áudio para um serviço remoto.

O modelo fica no disco depois de um download inicial. A inferência seguinte lê esses pesos localmente. A interface sobe só em `127.0.0.1` e não abre link público. Pesos, ambiente Python, código upstream e músicas geradas ficam de fora do Git.

## O que já roda offline
Uma geração real de 30 segundos com o turbo foi medida neste Mac. O DiT e o VAE usaram MLX. O arquivo do modelo de linguagem de 1,7B está no disco e não foi carregado nessa geração. Ainda não repetimos a mesma geração com a rede desligada.

A interface própria do estúdio (API e páginas) ainda não existe. O que abre no navegador é a Gradio do ACE-Step.

## Executar
`make doctor` mostra hardware e ferramentas, sem instalar nada.
`make test` roda os testes de fila e de exportação MP3/WAV. O FFmpeg precisa estar instalado.
`make setup` cria o ambiente da API e não baixa o modelo.
`make ui` abre http://127.0.0.1:7860.
`make peace-rap` gera de novo o rap de 30 segundos com o turbo.

Os pesos já baixados estão em `data/acestep/checkpoints`. O áudio de teste está em `data/generations/`.

Consulte [progresso](docs/IMPLEMENTATION_STATUS.md), [arquitetura](docs/ARCHITECTURE.md),
[instalação](docs/INSTALLATION.md) e [roadmap](ROADMAP.md).
