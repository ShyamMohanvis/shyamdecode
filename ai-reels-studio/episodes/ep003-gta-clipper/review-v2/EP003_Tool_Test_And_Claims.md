# EP003 workflow audit

The existing Python/NumPy RMS ranker and FFmpeg processed an original 18-second driving simulation. The decoded audio yielded candidates at 8.65, 14.05 and 3.45 seconds in descending rank. FFmpeg exported 7.40–10.40 seconds as a 360×640 MP4. V2 uses those stored results and the actual source/export pair. The two-hour duration in the hook is hypothetical.

SharkyClips did not run. Command lookup and the checked standard local install/configuration paths did not show an installed copy. The documented first-run path requires dependencies and model downloads, and no authorized real gameplay recording was supplied. GTA VI compatibility remains unverified.

| Area | Documented finding |
|---|---|
| Platform | 64-bit Windows 10/11. The source path uses Python 3.11–3.13, Git and FFmpeg. Deno or Node is relevant to YouTube downloads. |
| Dependencies | faster-whisper, SciPy/librosa, sherpa-onnx, OpenCV/OCR and optional Ollama/Qwen text generation. NVIDIA support adds runtime packages. |
| Storage and hardware | The README estimates about 3 GB for the app and 2–10 GB for models, plus media. It documents small CPU and int8 options. This host's RTX 3050 Laptop GPU has 4 GB VRAM and approximately 16 GB system RAM. Runtime and memory fit remain unmeasured. |
| License | MIT source. Retain the license and copyright notice if redistributing code. Check separate terms for FFmpeg builds, dependencies, models and footage. |
| Installer | The documented Windows installer is unsigned. Review the pinned source and published checksum before an authorized install. Start with a short owned file and a small CPU/Light configuration, with publishing disabled. |

Sources: [SharkyClips README](https://github.com/utkualsir/sharkyclips), [installer design](https://github.com/utkualsir/sharkyclips/blob/main/docs/installer-design.md), [dependencies](https://github.com/utkualsir/sharkyclips/blob/main/backend/requirements.txt), [license](https://github.com/utkualsir/sharkyclips/blob/main/LICENSE).

Upstream documents signal-assisted ranking, vertical conversion, subtitles and titles. The script distinguishes those documented capabilities from the local fallback shown in the proof. It leaves final selection, crop, captions and rights to the editor and makes no guarantee of virality. The viewer resource is the official repository linked above. The CTA makes no automated-DM promise.

Viraj remains the planned voice. Script and storyboard approvals are pending in the V2 manifest. No installs, synthesis, full animatic, or publication render occurred.
