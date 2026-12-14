# Benchmark
Uma geração real em 13/12/2026, turbo `acestep-v15-turbo`, MLX no DiT e no VAE, sem carregar o LM.
Carga do modelo: 62,1 s. Geração de 30,000 s: 86,9 s, dos quais 34,2 s na difusão (8 passos).
Áudio: WAV estéreo 48 kHz, pico normalizado 0,891. Arquivo em `data/generations/peace-rap/`, fora do Git.
O ACE-Step mediu 17,8 GB de memória unificada nessa sessão.
Hardware observado: Apple M5, 24 GB de memória, ARM64, macOS 26.6.2.
Armazenamento disponível observado: aproximadamente 535 GiB.
Não extrapolar benchmarks de CUDA para este Mac.
