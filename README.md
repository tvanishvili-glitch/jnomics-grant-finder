# Jnomics Grant Finder

Live, self-updating database of grants and funding for independent media in Eastern Europe, Caucasus, and Central Asia.

Built by [Jnomics Media](https://www.jnomics.media).

---

## How it works

- **`grants.json`** — the data file. The website reads this on load.
- **`index.html`** — the frontend. Static, no build step needed.
- **`scripts/update_grants.py`** — runs monthly via GitHub Actions. Calls Claude with web search to check each funder for changes, then updates `grants.json` and commits.
- **Netlify** — serves the site. Auto-deploys whenever `main` branch changes (including when the bot commits).

---

## Setup (one time)

### 1. Push to GitHub
```bash
git init
git add .
git commit -m "initial commit"
git remote add origin https://github.com/YOUR_USERNAME/jnomics-grant-finder.git
git push -u origin main
```

### 2. Deploy to Netlify
1. Go to [app.netlify.com](https://app.netlify.com) → **Add new site** → **Import from Git**
2. Connect your GitHub account and select this repo
3. Build settings: leave everything blank (no build command, publish directory is `.`)
4. Click **Deploy site**
5. (Optional) Go to **Domain settings** → add `grants.jnomics.media` as a custom domain

### 3. Add the Anthropic API key to GitHub
1. Go to your repo → **Settings** → **Secrets and variables** → **Actions**
2. Click **New repository secret**
3. Name: `ANTHROPIC_API_KEY`
4. Value: your Anthropic API key (get one at [console.anthropic.com](https://console.anthropic.com))
5. Save

That's it. The workflow runs automatically on the 1st of each month.

---

## Manual update

To trigger an update at any time:
1. Go to your repo on GitHub
2. Click **Actions** → **Update grants database**
3. Click **Run workflow** → **Run workflow**

---

## Adding or editing grants manually

Edit `grants.json` directly on GitHub (click the file → pencil icon) or clone locally.

Each grant object:
```json
{
  "id": 21,
  "name": "Full funder name",
  "ac": "Short acronym",
  "type": "Public Foundation",
  "reg": ["Eastern Europe", "Caucasus"],
  "ot": ["Independent Media", "Startups"],
  "fc": ["Press Freedom", "Digital Journalism"],
  "fd": "€10K – €100K",
  "sz": "medium",
  "dl": "Rolling",
  "df": "Medium",
  "desc": "One or two sentence description.",
  "url": "https://funder-website.org",
  "hl": ["Key note 1", "Key note 2", "Key note 3"],
  "lastChecked": "2026-04-16"
}
```

**Field reference:**
- `type`: `Public Foundation` · `Private Foundation` · `Government` · `Corporate` · `NGO / Implementer` · `NGO` · `Impact Investment` · `EU Consortium`
- `sz`: `small` (< €50K) · `medium` (€50–200K) · `large` (> €200K)
- `dl`: `Rolling` · `Annual` · `Varies` · or a specific date string
- `df`: `Low` · `Medium` · `High`

---

## Cost

The monthly auto-update uses Claude claude-sonnet-4-6 with web search. Estimated cost: ~$0.50–$2 per run depending on how many searches are needed. Netlify free tier is more than sufficient for this site.
