# Hardware

Your machine's specification is unknown to this project. Fill this in first.

| Item | How to check | Yours |
| --- | --- | --- |
| Operating system | `uname -a`, or Settings > About | |
| CPU | `lscpu`, Task Manager | |
| RAM | `free -h`, Task Manager | |
| GPU and VRAM | `nvidia-smi`, `rocm-smi`, About This Mac | |
| Free storage | `df -h` | |
| Current runtime | `ollama --version` | |
| Existing models | `ollama list` | |
| Offline operation required? | | |
| Python 3.11 or newer | `python3 --version` | |

## Starting points (rough estimates, not tested)

| Available memory | Try |
| --- | --- |
| Under 16 GB | A model of 8B or smaller; expect weak analysis |
| 16 GB | gpt-oss-20b, or Qwen3.8-27B at low quantisation with a small context |
| 24 to 48 GB VRAM or unified memory | Qwen3.8-27B with a larger context |
| 80 GB class GPU | gpt-oss-120b |
| Several hundred GB | DeepSeek-V4.1-Flash quantisations |
| Multi-GPU server | GLM-5.3 |

Memory needed is weights plus KV cache plus overhead. The software in this repository itself needs very little.
