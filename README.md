# Gridline command centre

Open `index.html` directly or use it as the main page on your static host. The single HTML file bundles the map, Python simulator, and the Pyodide runtime, so dispatch, imports, and the benchmark run offline in a current browser. Open the downloaded file in Chrome, Edge, Firefox, or Safari.

- **Run dispatch demo** restores the water leak scenario. The busy shift lets you try four crews and 35 incidents.
- **Civic classifier** accepts category and urgency JSON or a Colab result. For example, paste `{"category":"water_leak","urgency":4}`.
- **Crew view** opens the dispatch log. The map depicts simulated straight-line assignments over fictional geography.
- **Open benchmark** immediately shows the saved comparison. Use **Run benchmark** to recompute the 30 simulated shifts.

## Demo and Deployment Notes

**Demo version note.** The video walks through Gridline’s dispatch workflow. The interface may look slightly different in the live demo.

**Deployment note.** The hosted demo runs on Render’s free tier. After a period of inactivity, the first visit may take longer while the service starts. Please let the page finish loading before testing.

## Use Prune

In the dashboard, open **Civic classifier → Classify with Prune**. When the AI server is configured, this selects Prune and opens the resident report field. Use **Send report to Prune**, review the returned category and urgency, then apply the suggestion and press **Dispatch**.

With the standalone HTML, the same button opens saved-result import. Upload `gridline-prune-result.json` from the notebook or paste its contents.

## Run with AI services

Extract this archive. From its directory, use Python 3.10–3.13 and run:

```bash
python -m venv .venv
```

Activate it with `source .venv/bin/activate` on macOS/Linux or `.\.venv\Scripts\Activate.ps1` in PowerShell. Then run:

```bash
python -m pip install -r requirements.txt
python gridline_site.py
```

Open http://127.0.0.1:8000. This starts a local demo server and enables the trained Gridline classifier. The model predicts broad municipal categories. Gridline maps confident lighting reports to the streetlight dispatch category. Ambiguous results require an operator or Adaption.

Set the applicable environment variables before starting the server to enable a partner. In PowerShell, the form is `$env:VARIABLE = "value"`. In macOS/Linux shells, use `export VARIABLE="value"`.

| Partner | Server variables | Website feature |
| --- | --- | --- |
| Adaption | `ADAPTION_API_KEY`, `ADAPTION_MODEL` | Second opinion for reports the local classifier cannot map to a dispatch category |
| Prune | `PRUNE_API_KEY`, `PRUNE_MODEL` | Choose Prune to classify text into a dispatch category and urgency |
| Gnani.ai | `GNANI_API_KEY` | Transcribe a sample audio report up to 30 seconds, then review the text and classify it |

Keys belong in the server environment. With a partner enabled, the applicable request sends report text or audio to that provider. Use synthetic reports for the demo. Review any suggestion and apply it to the form before dispatching. The server is for local demos. A public AI deployment needs a separately hosted backend with access controls and rate limiting.
