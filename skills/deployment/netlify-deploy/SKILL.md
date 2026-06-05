---
name: netlify-deploy
description: Deploy web projects to Netlify using the Netlify CLI (`npx netlify`). Use when the user asks to deploy, host, publish, or link a site/repo on Netlify, including preview and production deploys.
author: davila7/claude-code-templates
---

# Netlify Deployment Skill

Deploy web projects to Netlify using the Netlify CLI with intelligent detection of project configuration and deployment context.

## Environment Setup

Before any netlify command, source the Hermes .env to load `NETLIFY_AUTH_TOKEN`:
```bash
source ~/.hermes/.env 2>/dev/null
```

If the token is not set, guide the user to generate one at:
https://app.netlify.com/user/applications#personal-access-tokens

## Overview

This skill automates Netlify deployments by:
- Verifying Netlify CLI authentication
- Detecting project configuration and framework
- Linking to existing sites or creating new ones
- Deploying to production or preview environments

## Prerequisites

- **Netlify CLI**: Installed via npx (no global install required)
- **Authentication**: Netlify account with NETLIFY_AUTH_TOKEN set
- **Project**: Valid web project in current directory

## Authentication Pattern

The skill uses the **NETLIFY_AUTH_TOKEN** environment variable for non-interactive authentication:

1. Check authentication status with `npx netlify status`
2. If not authenticated, check if `NETLIFY_AUTH_TOKEN` is set
3. Fail gracefully if authentication cannot be established

Tokens can be generated at: https://app.netlify.com/user/applications#personal-access-tokens

## Workflow

### 1. Verify Netlify CLI Authentication

Check if the user is logged into Netlify:

```bash
npx netlify status
```

**Expected output patterns**:
- ✅ Authenticated: Shows logged-in user email and site link status
- ❌ Not authenticated: "Not logged into any site" or authentication error

**If not authenticated**, check if token is set:
```bash
echo $NETLIFY_AUTH_TOKEN | head -c 8
```

### 2. Detect Site Link Status

From `netlify status` output, determine:
- **Linked**: Site already connected to Netlify (shows site name/URL)
- **Not linked**: Need to link or create site

### 3. Link to Existing Site or Create New

**If already linked** → Skip to step 4

**If not linked**, attempt to link by Git remote:

```bash
git remote show origin
npx netlify link --git-remote-url <REMOTE_URL>
```

**If link fails** (site doesn't exist on Netlify):

```bash
npx netlify init
```

### 4. Verify Dependencies

Before deploying, ensure project dependencies are installed:

```bash
# For npm projects
npm install

# For other package managers, detect and use appropriate command
# yarn install, pnpm install, etc.
```

### 5. Build and Deploy to Netlify

**Preview/Draft Deploy** (default for existing sites):
```bash
npx netlify deploy
```

**Production Deploy** (for new sites or explicit production deployments):
```bash
npx netlify deploy --prod
```

The CLI detects build settings (from netlify.toml or prompts user), builds the project locally, uploads built assets to Netlify, and returns deployment URL.

### 6. Report Results

After deployment, report to user:
- **Deploy URL**: Unique URL for this deployment
- **Site URL**: Production URL (if production deploy)
- **Next steps**: Suggest `netlify open` to view site or dashboard

## Handling netlify.toml

Common framework defaults:
- **Next.js**: build command `npm run build`, publish `.next`
- **React (Vite)**: build command `npm run build`, publish `dist`
- **Static HTML**: no build command, publish current directory

## Error Handling

Common issues and solutions:

**"Not logged in"**
→ Ensure NETLIFY_AUTH_TOKEN is set correctly

**"No site linked"**
→ Run `npx netlify link` or `npx netlify init`

**"Build failed"**
→ Check build command and publish directory in netlify.toml
→ Verify dependencies are installed

**"Publish directory not found"**
→ Verify build command ran successfully
→ Check publish directory path is correct

## Tips

- Use `netlify deploy` (no `--prod`) first to test before production
- Run `netlify open` to view site in Netlify dashboard
- Run `netlify logs` to view function logs (if using Netlify Functions)
- Use `netlify dev` for local development with Netlify Functions

## Reference

- Netlify CLI Docs: https://docs.netlify.com/cli/get-started/
- netlify.toml Reference: https://docs.netlify.com/configure-builds/file-based-configuration/
