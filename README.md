# Gridline

**Send the right crew where it matters most.**

An urgent leak can arrive while every crew is already assigned. Gridline classifies resident reports and simulates how dispatchers can assign or redirect crews based on skills, availability, travel time, and repair deadlines.

[See the dispatch demo](#watch-the-crew-redirect) · [Explore the complaint classifier](01_civicmodel.ipynb) · [Developer setup](#developer-setup)

## Watch the crew redirect

A crew is travelling to a pothole when a water leak is reported at minute 3. The response deadline is minute 5. **Gridline redirects the crew and starts the repair 1 minute after the report. First-come, first-served (FIFO) dispatch takes 25 minutes.**

```mermaid
flowchart TD
    Report("Minute 3 · Water leak reported")
    Report --> Gridline("Gridline redirects the crew")
    Report --> FIFO("FIFO keeps the crew on the pothole")
    Gridline --> Early("Minute 4 · Leak repair starts")
    FIFO --> Late("Minute 28 · Leak repair starts")
```

## What changed across 30 simulated shifts

Both policies received the same incidents and crew availability in every shift. The upper curve is Gridline. Each point shows the share of all 294 urgent incidents whose repairs had started within that many minutes of being reported. At 20 minutes, Gridline had started **76.2%** versus **44.9%** for FIFO.

```mermaid
xychart-beta
    title "How quickly urgent repairs got started"
    x-axis "Minutes after the report" 0 --> 60
    y-axis "Urgent incidents started (%)" 0 --> 100
    line [0.0, 15.3, 44.2, 66.0, 76.2, 82.3, 85.4, 86.1, 86.4, 86.4, 86.4, 87.4, 87.8]
    line [0.0, 7.8, 23.5, 36.4, 44.9, 51.0, 57.1, 63.3, 66.3, 70.1, 72.1, 73.8, 75.5]
```

| Metric | FIFO | Gridline |
| --- | ---: | ---: |
| Average wait for urgent repairs that started | 25.4 min | **12.5 min** |
| Urgent repairs unstarted at shift end | 1.73 per shift | **1.17 per shift** |
| Crew travel | 122.0 km per shift | **115.5 km per shift** |

Response time is measured from report to repair start. The unstarted count shows how many urgent incidents were still waiting at shift end. These are simulation results.

## How Gridline reads a report

The classifier uses the words and phrases in a report to predict one of **seven service categories**. It recorded **90.66% category accuracy** on **24,830 held-out reports** from San Diego's Get It Done dataset. The model uses TF-IDF and logistic regression. The local classifier uses keyword rules to estimate attention level. Dispatchers can review a suggestion before applying it.

```mermaid
pie showData
    title Category predictions on 24,830 held-out reports
    "Correct category" : 22511
    "Incorrect category" : 2319
```

F1 combines how often a category prediction is correct with how many examples of that category the classifier finds. Macro F1 was **0.86**, with each category weighted equally. **Drainage** was the hardest category. These scores measure category prediction.

<details>
<summary>F1 score by service category</summary>

| Category | F1 |
| --- | ---: |
| Waste & Sanitation | 0.96 |
| Traffic Systems | 0.90 |
| Graffiti | 0.89 |
| Roads & Street Infrastructure | 0.88 |
| Lighting | 0.87 |
| Parks & Public Spaces | 0.85 |
| Drainage | 0.67 |

</details>

## Try it

- **Website.** Open `index.html` and select **Run dispatch demo**, then **Crew view** to follow the redirect. Choose **Busy shift** to test four crews and 35 incidents. **Open benchmark** and **Run benchmark** let you inspect and recompute the comparison.
- **Colab demo.** Open `Gridline-Colab.ipynb` and select **Runtime → Run all**. The default demo uses a captured classification. Optional live integrations require credentials.
- **Classifier notebook.** Open [01_civicmodel.ipynb](01_civicmodel.ipynb) to inspect training, evaluation, and model export.

## Developer setup

<details>
<summary>Project files and standalone dashboard</summary>

| File | Purpose |
| --- | --- |
| `index.html` | Bundled simulator, map, crew log, benchmark, and classification import |
| `Gridline-Colab.ipynb` | Reproducible dispatch demo and optional partner workflows |
| `01_civicmodel.ipynb` | Classifier training and evaluation |
| `gridline_site.py` | Optional local server for classifier review and partner API calls |
| `gridline_ai.py` and `gridline_classifier.joblib` | Inference code and trained classifier used by the server |
| `requirements.txt` | Python dependencies for the local AI server |

The bundled web dashboard can run the dispatch simulator, import classification JSON, and recompute the benchmark offline in a current browser.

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
