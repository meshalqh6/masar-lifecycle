# Masar interactive web demo

A static, browser-only preview of Masar Lifecycle. Open `index.html` through a local HTTP server. All assets use relative paths, so the preview can run under a GitHub Pages repository path.

The demo uses fictional records, scripted chat responses and simulated email. It does not connect to FastAPI, PostgreSQL, Ollama or SMTP. It does not accept document uploads or send email. Its state stays in memory and resets on reload or with **Reset demo**.

Try the onboarding journey for Latifa, search the employee directory, inspect profiles and review the activity log. The source application is in the parent repository.

Live preview: https://meshalqh6.github.io/masar-lifecycle/

The reviewed static files are published from the root of the `gh-pages` branch. Their editable source remains in `web-demo/` on `main`. The branch contains only the demo assets and a `.nojekyll` marker. It does not include backend code, secrets, runtime data or uploads. Changes to `main` do not automatically update the deployed snapshot.

See the [project team](../README.md#project-team) for credits.
