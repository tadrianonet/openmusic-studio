# Arquitetura
Arquitetura alvo: Next.js/TypeScript → FastAPI → SQLite WAL/fila persistente → workers locais.
Providers: ACE-Step (música), Ollama (letras), Demucs (stems), Whisper (transcrição).
Processamento/exportação via FFmpeg; ativos no disco e metadados no SQLite.
Ambientes Python de IA devem ficar isolados da API. Não utilizar CUDA ou Docker para os modelos.

## Implementado
`apps/api/openmusic/storage.py`: fila transacional SQLite com somente uma tarefa RUNNING.
Eventos e estados são gravados atomicamente. Jobs interrompidos falham explicitamente na recuperação.
`apps/api/openmusic/audio.py`: inspeção e conversão MP3/WAV com subprocess sem shell.
Nenhuma porta é aberta. As funções de filesystem são internas, não rotas HTTP.
Antes de expô-las, implementar armazenamento restrito, IDs de ativos e validação de uploads.

## Próxima etapa
A Gradio do ACE-Step escuta em `127.0.0.1:7860`. A primeira inferência turbo de 30 s foi medida.
Implementar contratos, migrations formais e estados detalhados da especificação antes da camada HTTP própria.
Não há progresso percentual, modelos simulados ou áudio sintetizado vendido como geração real.
