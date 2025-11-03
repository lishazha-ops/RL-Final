# How to Share This Repository with Teammates

## Option 1: Add Your Own GitHub Repository as a New Remote

### Step 1: Create a New GitHub Repository
1. Go to GitHub.com and create a new repository (e.g., `your-username/AlphaQCM-team`)
2. Make it private or public as needed
3. Don't initialize it with README, .gitignore, or license (we already have files)

### Step 2: Add the New Remote
```bash
# Add your new remote (replace with your repo URL)
git remote add team git@github.com:YOUR_USERNAME/YOUR_REPO_NAME.git

# Or if using HTTPS:
git remote add team https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git

# Verify remotes
git remote -v
```

### Step 3: Push Your Changes to the New Remote
```bash
# First, commit your current changes
git add .
git commit -m "Add US stocks data support and fix device handling"

# Push to your new remote
git push team main

# Or push all branches
git push team --all
```

## Option 2: Fork the Original Repository

If you want to keep it connected to the original:
```bash
# Fork the repo on GitHub first, then:
git remote add fork git@github.com:YOUR_USERNAME/AlphaQCM.git
git push fork main
```

## Option 3: Create a Completely New Repository

If you want to start fresh without the original remote:

```bash
# Remove the original remote
git remote remove origin

# Add your new remote as origin
git remote add origin git@github.com:YOUR_USERNAME/YOUR_REPO_NAME.git

# Push to new origin
git push -u origin main
```

## For Your Teammates to Clone

Once you've set up your remote, your teammates can clone it:

```bash
# Clone from your repository
git clone git@github.com:YOUR_USERNAME/YOUR_REPO_NAME.git
cd AlphaQCM

# Or if you kept both remotes, they can pull updates from either:
git pull origin main    # Original repo
git pull team main      # Your team repo
```

## Sharing Commits

After you push to your remote, teammates can:
```bash
# Pull latest changes
git pull team main

# Or if it's set as origin:
git pull origin main
```

## Important: What Gets Shared

By default, the following are **NOT** shared (in .gitignore):
- `AlphaQCM_data/` - Large data files (too big for Git)
- `*.pth`, `*.ckpt` - Model checkpoints
- Virtual environments
- Log files

**Teammates will need to:**
1. Clone the code
2. Install dependencies from `requirements.txt`
3. Obtain data files separately (or generate them using the scripts)

