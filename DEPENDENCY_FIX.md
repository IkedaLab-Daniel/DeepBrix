# Fix PyTorch/Transformers Dependency Issue

## Problem
```
AttributeError: module 'torch.utils._pytree' has no attribute 'register_pytree_node'
```

This error occurs because the installed versions of torch and transformers are incompatible.

## Solution

### Option 1: Upgrade Dependencies (Recommended)
```bash
cd backend
pip install --upgrade torch==2.3.1 transformers==4.41.2 sentence-transformers==2.7.0
```

### Option 2: Clean Reinstall
```bash
cd backend
pip uninstall torch transformers sentence-transformers -y
pip install torch==2.3.1 transformers==4.41.2 sentence-transformers==2.7.0
```

### Option 3: Full Requirements Reinstall
```bash
cd backend
pip install --upgrade -r requirements.txt
```

## Verify Installation
After installing, verify the versions:
```bash
pip show torch transformers sentence-transformers
```

Expected output:
- torch: 2.3.1
- transformers: 4.41.2  
- sentence-transformers: 2.7.0

## Then Start Backend
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## Why This Happened
The original `requirements.txt` had:
- `torch==2.1.2` (old version)
- `sentence-transformers==2.3.1` (old version)
- No explicit `transformers` version

The old torch version doesn't have the `register_pytree_node` attribute that newer transformers versions expect.

## Updated Requirements
The `requirements.txt` has been updated with compatible versions:
```
sentence-transformers==2.7.0
torch==2.3.1
transformers==4.41.2
```

These versions are tested and compatible with each other.