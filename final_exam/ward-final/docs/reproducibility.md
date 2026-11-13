# Reproducibility log (criterion E2)

**Procedure, repeated for every Python version below.** Nothing in the project was edited at any step.

1. Build the submission zip from the repository with
   `git archive --format=zip --prefix=Ward2_Final_Omirbay_Arman_Yerzhanov/ -o … HEAD`.
2. Unzip it into a new, empty folder.
3. Create a new virtual environment with `python -m venv .venv`.
4. Install with plain `pip install -r requirements-dev.txt`, which is requirements.txt plus pytest, from PyPI.
5. Run the tests (`python -m pytest -q`).
6. Start the app with the README command, `streamlit run app.py`.

`PYTHONPATH` was unset, as on a clean machine. Machine: macOS on Apple silicon. Last run: commit `0a108eb` (dark
theme), the final code; later commits change documentation only.

| Python | Versions pip chose | Tests | App |
|---|---|---|---|
| 3.11.14 | streamlit 1.67.0, pandas 3.1.1, numpy 2.4.6, scikit-learn 1.9.1, networkx 3.6.1, sqlalchemy 2.1.8, matplotlib 3.11.2, altair 6.3.0, pillow 13.0.0 | 40 passed | starts; demo path driven in Chrome (all seven tabs): 0 exceptions, 0 console errors |
| 3.12.12 | same, with numpy 2.5.4 and networkx 3.7 | 40 passed | starts |
| 3.13.10 | same as 3.12 | 40 passed | starts |
| 3.14.0 | same as 3.12 | 40 passed | starts |
| 3.14.1 | networkx 3.6 (networkx 3.7 excludes this release) | `import networkx` fails because of a CPython 3.14.1 bug in `dataclasses` (`'wrapper_descriptor' object has no attribute '__annotate__'`) | shows a message asking for Python 3.11–3.13, 3.14.0 or 3.14.2+ |

## Notes

- **Version ranges, not exact pins.** `requirements.txt` uses bounded ranges, with the development versions in
  comments. Exact pins of the development versions would fail on Python 3.11, because numpy 2.5 and networkx 3.7
  need Python 3.12 or newer.
- **No setup step.** The app creates its database and output folders (`outputs/`) on first run, reads every file
  as UTF-8 and builds paths with `pathlib`. It needs no network, account or API key at runtime.
- **No first-run prompt.** `.streamlit/config.toml` runs Streamlit headless and without usage statistics, so it
  never stops to ask for an e-mail address.
- **Not tested:** Windows and Linux.
