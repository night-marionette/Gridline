# Gridline

**Send the right crew where it matters most.**

Gridline is a municipal dispatch simulator. It compares first-come, first-served (FIFO) with urgency-aware dispatch and shows when a qualified crew can be redirected to a higher-priority incident.

[Run the demo](#try-the-demo) · [Compare results](#benchmark) · [Setup and integrations](#setup-and-integrations) · [Deployment notes](#demo-and-deployment-notes)

## Try the demo

1. Open `index.html` in a current browser and select **Run dispatch demo**.
2. A crew is travelling to a pothole when an urgent water leak is reported at minute 3.
3. Open **Crew view**. Gridline redirects the crew, so repair starts at **minute 4**. Under FIFO it starts at **minute 28** in the same scenario.

## Benchmark

```text
Urgent repair wait · scale 0–30 min
FIFO     │░░░░░░░░░░░░░░░░░░░░░░░░    │ 25.4 min
Gridline │████████████                │ 12.5 min

Urgent repairs unstarted · scale 0–2 per shift
FIFO     │░░░░░░░░░░░░░░░░░░░░░░░░    │ 1.73 per shift
Gridline │████████████████            │ 1.17 per shift

Crew travel · scale 0–140 km per shift
FIFO     │░░░░░░░░░░░░░░░░░░░░░░░░    │ 122.0 km
Gridline │███████████████████████     │ 115.5 km
```

| Metric across 30 simulated shifts | FIFO | Gridline |
| --- | ---: | ---: |
| Average wait for urgent repairs that started | 25.4 min | **12.5 min** |
| Urgent repairs unstarted at shift end | 1.73 per shift | **1.17 per shift** |
| Crew travel | 122.0 km per shift | **115.5 km per shift** |

<details>
<summary>How the benchmark works</summary>

Both policies receive the same incidents and crews in each generated shift. Wait time is measured from report to repair start, and the unstarted count records urgent incidents still waiting at shift end. Open **Open benchmark** in Gridline and select **Run benchmark** to recompute the results.

</details>

## Setup and Integrations

<details>
<summary>Run the standalone dashboard</summary>

The bundled HTML includes the map, Python simulator, and browser runtime. Dispatch, imports, and the benchmark work offline in a current browser.

- **Run dispatch demo**restores the water leak scenario. The busy shift lets you try four crews and 35 incidents.
- **Civic classifier** accepts category and urgency JSON or a Colab result. For example, paste `{"category":"water_leak","urgency":4}`.
- **Crew view** opens the dispatch log. The map depicts simulated straight-line assignments over fictional geography.
- **Open benchmark** immediately shows the saved comparison. Use **Run benchmark** to recompute the 30 simulated shifts.

</details>

<details>
<summary>Use Prune or import a saved result</summary>

In the dashboard, open **Civic classifier → Classify with Prune**. When the AI server is configured, this selects Prune and opens the resident report field. Use **Send report to Prune**, review the returned category and urgency, then apply the suggestion and press **Dispatch**.

With the standalone HTML, the same button opens saved-result import. Upload `gridline-prune-result.json` from the notebook or paste its contents.

</details>

<details>
<summary>Start the AI server and configure partner tools</summary>

From the project directory, use Python 3.10–3.13. Create a virtual environment with the following command.

```bash
python -m venv .venv
```

Activate it with `source .venv/bin/activate` on macOS/Linux or `.\.venv\Scripts\Activate.ps1` in PowerShell. Then install the dependencies and start the server.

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

</details>

## Demo and Deployment Notes

**Demo version note.** The video walks through Gridline’s dispatch workflow. The interface may look slightly different in the live demo.

**Deployment note.** The hosted demo runs on Render’s free tier. After a period of inactivity, the first visit may take longer while the service starts. Please let the page finish loading before testing.
