# The Market Times

1. Create a new GitHub repository and upload everything in this folder (keep the `.github` folder).
2. Repo Settings > Pages > Source: "Deploy from a branch", branch `main`, folder `/ (root)`.
3. Actions tab > "Update market data" > Run workflow (first run creates `data.json`).
4. Open your Pages link. The refresh icon now loads the latest `data.json`.

The workflow then runs every hour on its own.
