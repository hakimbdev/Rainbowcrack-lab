# RainbowCrack Tools Installation Guide

This guide will help you install the RainbowCrack tools (rtgen, rtsort, rcrack) on Windows.

## Method 1: Manual Download and Installation (Recommended)

### Step 1: Download RainbowCrack
1. Visit the official website: https://project-rainbowcrack.com/
2. Click on "Download" in the navigation menu
3. Download the Windows version (usually a ZIP file)

### Step 2: Extract and Install
1. Extract the downloaded ZIP file to: `C:\Users\user\Desktop\RainbowCrack Lab\tools\`
2. You should see these files after extraction:
   - `rtgen.exe`
   - `rtsort.exe` 
   - `rcrack.exe`
   - `charset.txt`
   - Other supporting files

### Step 3: Add to PATH (Optional but Recommended)
1. Press `Win + R`, type `sysdm.cpl`, and press Enter
2. Click "Environment Variables"
3. Under "System variables", find and select "Path", then click "Edit"
4. Click "New" and add: `C:\Users\user\Desktop\RainbowCrack Lab\tools`
5. Click "OK" to close all windows
6. Restart your command prompt/PowerShell

### Step 4: Verify Installation
Open a new PowerShell window and run:
```powershell
cd "C:\Users\user\Desktop\RainbowCrack Lab"
rtgen --help
rtsort --help
rcrack --help
```

## Method 2: Using Chocolatey (If Available)

If you have Chocolatey package manager installed:
```powershell
choco install rainbowcrack
```

## Method 3: Using Scoop (If Available)

If you have Scoop package manager installed:
```powershell
scoop install rainbowcrack
```

## Troubleshooting

### Common Issues:

1. **"rtgen is not recognized"**
   - Make sure you extracted the files to the correct directory
   - Check that the PATH was added correctly
   - Restart your command prompt after adding to PATH

2. **"Access denied" or "Antivirus blocking"**
   - Some antivirus software may flag RainbowCrack as potentially unwanted
   - Add the tools directory to your antivirus exclusions
   - Or temporarily disable real-time protection during installation

3. **"Missing DLL files"**
   - Install Microsoft Visual C++ Redistributable
   - Download from: https://aka.ms/vs/17/release/vc_redist.x64.exe

## Testing the Installation

After installation, test with a simple command:
```powershell
cd "C:\Users\user\Desktop\RainbowCrack Lab"
python rainbowcrack_automation_lab.py --mode generate_tables --table-name test --dry-run
```

You should see the tools are now detected and the dry-run will show the actual commands that would be executed.

## Security Note

RainbowCrack is a legitimate security tool used for:
- Password auditing
- Penetration testing
- Educational purposes
- Security research

Always ensure you have proper authorization before using these tools.
