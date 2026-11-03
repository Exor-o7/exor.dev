# Preserved themes

## Original terminal theme

`original-terminal/` retains the 17 tracked files from commit `308b799de6c6bc9477e5182198887d68d8d4c942` (`Refresh homepage project showcase`), before the September 2026 redesign. Its resume content and contact email have since been corrected to v3 so the browsable copy does not present outdated credentials. The original commit remains the exact historical snapshot.

It preserves the original terminal styling, scripts, favicon, and site configuration. The active design remains at the repository root. Resume project links point to the current documentation at the repository root.

### Preview the original

From the repository root:

```powershell
python -m http.server 8001 --bind 127.0.0.1 --directory themes/original-terminal
```

Open http://127.0.0.1:8001. Serving this folder as the root preserves the original root-relative navigation. Stop the server with Ctrl+C.

### Restore the original

Copy the files inside `original-terminal/` over their matching paths at the repository root, review the changes, and publish through the normal Git workflow. The original snapshot and commit remain available for comparison.
