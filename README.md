# Trustive Pilot Simulator - Dark Theme, Animation, and T-Cert PDF

This version includes:

- Full dark theme with white text
- Official Trustive logo in the top-right hero area
- Restored visible button: "Run Simulation Animation"
- Clear green T-Cert Ready section
- Downloadable fancy PDF certificate when the pilot is certification-ready
- Pending-review certificate preview if the pilot is not ready
- CSV and Excel evidence exports

## How to run on Windows

1. Extract this ZIP file.
2. Open the extracted folder.
3. Double-click `run_windows.bat`.

Or run manually:

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Important

Use decimal percentages in the editable task table.

Examples:

- `0.85` means 85%
- `0.90` means 90%

The certificate is generated dynamically based on the current simulation values.
