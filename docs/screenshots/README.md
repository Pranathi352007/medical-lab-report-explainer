# LabWise screenshot evidence

Upload your screenshots into this folder using the exact filenames below. The root README links to these files, so matching filenames will make the images appear in the project documentation.

## Required screenshots

| Filename | Capture |
|---|---|
| 01_home.png | LabWise home page |
| 02_chat.png | Chat question and generated answer |
| 03_pdf_upload.png | CBC PDF upload screen |
| 04_cbc_analysis.png | CBC extraction and reference-range results |
| 05_langfuse_dashboard.png | Langfuse Tracing table showing chat/analyze root traces |
| 06_trace_hierarchy.png | Open chat trace showing root, RAG retrieval, and LLM generation |
| 07_generation_details.png | Selected generation observation showing model and usage details, if available |
| 08_performance_metrics.png | Trace/generation duration and token usage |
| 09_evaluation_results.png | Terminal output for the local refusal-guardrail evaluation |

## Optional evidence

- 10_langfuse_dataset_evaluation.png — only after a Langfuse Dataset evaluation has actually been executed.

## Upload instructions

1. Save each captured screenshot as a PNG using the filename in the table.
2. Open the repository on GitHub and navigate to docs/screenshots/.
3. Choose Add file → Upload files.
4. Drag and drop the PNG files into the upload area.
5. Commit the uploaded files to the main branch.

Do not upload .env files, API keys, real patient reports, patient identifiers, or other private information. Crop screenshots if necessary to hide browser/account details.

The screenshots are evidence of the state of the application at the time they were captured. Do not edit them to imply features or metrics that were not actually observed.
