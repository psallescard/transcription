# transcription

Ferramenta de linha de comando para transcrever áudios e vídeos em português usando o [Whisper](https://github.com/openai/whisper) da OpenAI, através da biblioteca [faster-whisper](https://github.com/SYSTRAN/faster-whisper).

A transcrição roda localmente, na sua máquina, sem custo por uso e sem enviar o áudio para nenhum servidor. O resultado é um arquivo de texto com timestamps, pronto para leitura ou para ser resumido por uma IA, e opcionalmente um JSON com os segmentos estruturados.

## Por que

Transcrever reuniões à mão é inviável, e serviços de transcrição em nuvem cobram por minuto ou entregam qualidade inferior em português. O Whisper em sua versão `large-v3-turbo` transcreve português com alta fidelidade, incluindo nomes próprios e termos técnicos quando ajudado por um glossário, e roda em CPU comum em cerca de metade do tempo do áudio.

## Instalação

Requer Python 3.10 ou superior. A forma recomendada usa o [uv](https://docs.astral.sh/uv/):

```powershell
uv tool install git+https://github.com/psallescard/transcription
```

Isso instala o comando `transcribe` no seu PATH, utilizável de qualquer pasta.

Alternativa com pip, para quem já tem um ambiente montado:

```powershell
pip install git+https://github.com/psallescard/transcription
```

Na primeira execução, o modelo escolhido é baixado automaticamente e fica em cache. O `large-v3-turbo` tem cerca de 1,6 GB; os demais modelos são menores. Depois do primeiro download, a ferramenta funciona offline.

## Uso

```powershell
transcribe reuniao.mp4
```

Isso transcreve o arquivo com as configurações padrão e salva `reuniao_transcription.txt` na mesma pasta do áudio, com uma linha por trecho e timestamp no formato `[mm:ss]`.

Exemplo completo, com as opções mais usadas:

```powershell
transcribe reuniao.mp4 --model large-v3-turbo --n-threads 4 --json --notify --output-dir .\transcricoes
```

### Opções

| Opção | Padrão | Descrição |
| --- | --- | --- |
| `audio_file` | obrigatório | Caminho do arquivo de áudio ou vídeo a transcrever |
| `--model` | `large-v3-turbo` | Modelo do Whisper: `tiny`, `base`, `small`, `medium`, `large-v3` ou `large-v3-turbo` |
| `--language` | `pt` | Idioma do áudio |
| `--device` | `cpu` | `cpu` ou `cuda` (GPU NVIDIA) |
| `--n-threads` | `8` | Threads de CPU usadas na inferência |
| `--initial-prompt` | nenhum | Texto de contexto para guiar a transcrição |
| `--hotwords` | nenhum | Termos a favorecer, separados por vírgula: nomes, siglas, jargão |
| `--json` | desligado | Salva também um JSON com segmentos, timestamps e metadados |
| `--output-dir` | pasta do áudio | Pasta onde salvar os resultados |
| `--log-progress` | desligado | Mostra barra de progresso durante a transcrição |
| `--print` | desligado | Imprime a transcrição completa no terminal |
| `--notify` | desligado | Envia notificação do Windows ao iniciar, concluir ou falhar |

### Glossário: a maior alavanca de qualidade

Os erros mais comuns do Whisper são nomes próprios raros e termos técnicos. A opção `--hotwords` resolve a maior parte deles, sem custo de tempo:

```powershell
transcribe reuniao.mp4 --hotwords "Triedro, Poliglota, Copiadora, Empresa Amiga"
```

Se você transcreve reuniões de um mesmo contexto com frequência, vale manter um arquivo de glossário com os nomes e siglas recorrentes e passá-lo sempre.

## Modelos e desempenho

A qualidade vem do modelo; a velocidade, da implementação e da quantização. Em CPU, a ferramenta usa quantização `int8`, que mantém a qualidade com memória e tempo muito menores. Em GPU NVIDIA, usa `int8_float16`.

Referência medida num Intel Core i7-1255U com 16 GB de RAM, 8 threads:

| Modelo | Taxa aproximada | Uso recomendado |
| --- | --- | --- |
| `large-v3-turbo` | 2,0x a 2,2x | Padrão. Qualidade quase máxima, tempo viável em CPU |
| `large-v3` | 0,65x a 0,7x | Áudio muito difícil e importante, de preferência em GPU |
| `small` | várias vezes o tempo real | Rascunho rápido ou varredura de áudio longo |

A taxa é minutos de áudio por minuto de processamento: 2,0x significa que uma reunião de 1h leva cerca de 30 minutos. Ela varia com a densidade de fala, o ruído do áudio e a temperatura da máquina. Reduzir `--n-threads` para 4 deixa o notebook frio e utilizável durante a transcrição, ao custo de uma taxa perto de 1x, o que é ideal para rodar em segundo plano.

O `large-v3-turbo` é o `large-v3` com o decodificador reduzido de 32 para 4 camadas. Em áudio limpo, os dois são praticamente equivalentes; a diferença aparece em áudio difícil, com ruído, fala distante ou sobreposta, e mesmo assim é modesta. Por isso o turbo é o padrão.

## Saídas

Arquivo de texto, uma linha por segmento:

```text
[00:00] Então a gente fecha a proposta até sexta.
[00:07] Combinado, eu mando o documento amanhã.
```

Arquivo JSON opcional, com a transcrição corrida, idioma detectado, duração e a lista de segmentos com início, fim e texto de cada trecho.

Os timestamps servem como âncora de verificação: quando um resumo afirmar uma decisão ou prazo, o timestamp diz onde no áudio conferir.

## Limitações conhecidas

- **Sem identificação de falantes.** A transcrição não marca quem falou. Em resumos de reunião gerados por IA, instrua o modelo a marcar incerteza de atribuição em vez de adivinhar, e forneça a lista de participantes.
- **Fala sobreposta degrada o resultado.** Pessoas falando ao mesmo tempo geram trechos perdidos ou frases plausíveis mas erradas. Microfone perto de quem fala vale mais que qualquer parâmetro.
- **Nomes raros sem glossário podem sair errados.** Use `--hotwords`.
- **Segmentação imperfeita.** Os cortes de timestamp às vezes partem frases no meio. Para leitura por IA, isso é irrelevante; para leitura humana, é apenas incômodo.

## Estrutura do projeto

```text
transcription/
├── pyproject.toml
├── README.md
└── src/
    └── transcription/
        ├── __init__.py
        ├── cli.py       # argumentos e interface de terminal
        ├── core.py      # a transcrição em si, sem saber de terminal
        ├── enums.py     # modelos, dispositivos e status
        ├── utils.py     # salvamento e notificações
        └── assets/      # ícone das notificações
```

O `core.py` expõe uma única função, `transcribe_audio`, que recebe parâmetros resolvidos e devolve os segmentos e metadados. Ela não lê argumentos, não imprime e não decide nome de arquivo, o que a torna reutilizável por outros programas, notebooks e automações. O `cli.py` é uma camada fina sobre ela.

## Desenvolvimento

```powershell
uv sync
uv run transcribe --help
uv run transcribe teste.mp3 --print --log-progress
```

Nota de compatibilidade: o projeto fixa `av<19`. O PyAV 19 removeu o parâmetro `metadata_errors`, que a versão atual do faster-whisper ainda passa ao abrir arquivos de áudio, o que quebra instalações novas. Quando o faster-whisper publicar a correção, a restrição pode ser removida.

## Créditos

- [Whisper](https://github.com/openai/whisper), da OpenAI, modelo de transcrição.
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper), implementação rápida com CTranslate2.
- Ícone das notificações: [Speech to text](https://www.flaticon.com/free-icon/speech-to-text_17692363), do Flaticon. Uso gratuito com atribuição; credite o autor indicado na página do ícone ao redistribuir o projeto.

## Licença

MIT. Veja o arquivo `LICENSE`.
