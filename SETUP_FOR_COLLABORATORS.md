# Setup Guide for Collaborators

This guide helps other team members set up the AlphaQCM project.

## Prerequisites

- Python 3.8
- Git
- Access to the GitHub repository: `git@github.com:ZhuZhouFan/AlphaQCM.git`

## Initial Setup

### 1. Clone the Repository

```bash
git clone git@github.com:ZhuZhouFan/AlphaQCM.git
cd AlphaQCM
```

### 2. Install Python Dependencies

All dependencies are listed in `requirements.txt`. Install them using:

```bash
# Option 1: Create virtual environment and install
python3.8 -m venv alphaqcm_env
source alphaqcm_env/bin/activate  # On Windows: alphaqcm_env\Scripts\activate
pip install -r requirements.txt

# Option 2: Use conda (if you have it)
conda env create -f alphaqcm_env.yml
conda activate alphaqcm
```

### 3. Data Setup

The large data files (`AlphaQCM_data/`) are not in the repository due to size. You need to:

**Option A: Use existing data** (if available)
- Download data from shared location (AWS S3, shared drive, etc.)
- Place in `AlphaQCM_data/qlib_data/us_stocks/` for Qlib format
- Or place CSV files in `AlphaQCM_data/tmp/export/` and run conversion script

**Option B: Generate your own data**
```bash
# If you have CSV files, convert them:
python data_collection/convert_processed_csvs.py

# Or use the data fetching script (requires network access):
python data_collection/fetch_sp500_data.py
```

## Running the Project

### Activate Environment

```bash
source alphaqcm_env/bin/activate  # or conda activate alphaqcm
```

### Training

```bash
# Train QR-DQN model
python train_qcm.py --model qrdqn --pool 20 --std-lam 1.0

# Train IQN model
python train_qcm.py --model iqn --pool 50 --std-lam 2.0
```

## Important Notes

- **Data files are excluded**: The `AlphaQCM_data/` directory is in `.gitignore` due to size
- **Environment files**: Virtual environments should not be committed
- **Large outputs**: Model checkpoints and logs are also excluded

## File Structure

```
AlphaQCM/
├── alphagen/           # Core AlphaGen library
├── alphagen_qlib/      # Qlib integration
├── fqf_iqn_qrdqn/      # RL agents
├── data_collection/    # Data fetching/processing scripts
├── qcm_config/         # Training configurations
├── requirements.txt    # Python dependencies
└── AlphaQCM_data/      # Data (gitignored - download separately)
```

## Troubleshooting

- **CUDA errors**: If no GPU available, the code will automatically use CPU
- **Data path errors**: Ensure Qlib data is in `AlphaQCM_data/qlib_data/us_stocks/`
- **Import errors**: Make sure virtual environment is activated

## Getting Help

- Check the main README.md
- Review configuration files in `qcm_config/`
- Check issues on GitHub

