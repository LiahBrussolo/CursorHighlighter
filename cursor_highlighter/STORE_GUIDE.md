# Cursor Highlighter — Microsoft Store Submission Guide

This guide walks you through building the MSIX package and publishing it to the
Microsoft Store so others can download and install it.

---

## Prerequisites

| Tool | Where to get it |
|------|----------------|
| Python 3.9+ (64-bit) | python.org |
| Windows 10 SDK | https://developer.microsoft.com/windows/downloads/windows-sdk/ (check "MSIX Packaging Tools") |
| Microsoft Partner Center account | https://partner.microsoft.com/dashboard (one-time $19 USD registration fee) |

---

## Part 1 — One-time setup

### 1.1  Register on Partner Center

1. Go to https://partner.microsoft.com/dashboard and sign in with a Microsoft account.
2. Click **"Join the Microsoft Store developer program"** and pay the $19 fee.
3. Once approved, go to **Apps and Games → New product → App**.
4. Enter the name **"Cursor Highlighter"** and click **Reserve product name**.

### 1.2  Copy your Package Identity

After reserving, Partner Center shows your app's identity. You need three values:

- **Package/Identity/Name** — looks like `12345YourName.CursorHighlighter`
- **Package/Identity/Publisher** — looks like `CN=XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX`
- **Package/Properties/PublisherDisplayName** — your display name

Open `build\appxmanifest.xml` and replace the three placeholders:

```xml
<Identity
  Name="12345YourName.CursorHighlighter"          <!-- replace PACKAGE_NAME -->
  Publisher="CN=XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX"  <!-- replace PUBLISHER_CN -->
  .../>
<Properties>
  <PublisherDisplayName>Your Name</PublisherDisplayName>  <!-- replace PUBLISHER_DISPLAY_NAME -->
  ...
</Properties>
```

---

## Part 2 — Build the MSIX package

Run the master build script from the `cursor_highlighter\` directory:

```
build\build_store.bat
```

This will:
1. Install `Pillow` and `pyinstaller` (Python packages)
2. Generate all required Store icons into `build\assets\`
3. Bundle the app into `dist\CursorHighlighter\` via PyInstaller
4. Assemble and pack `dist\CursorHighlighter.msix`

> **Requires Windows 10 SDK** for `makeappx.exe`.  If the SDK is not found,
> the script prints the exact command to run manually.

---

## Part 3 — Test locally before submitting

Before uploading, verify the package installs and runs correctly.

### 3.1  Enable Developer Mode

Settings → System → For developers → **Developer Mode: On**

### 3.2  Install the MSIX (sideload)

The package must be signed to install locally.  Use PowerShell to create a
temporary self-signed certificate:

```powershell
# 1. Create cert (CN must match the Publisher value in your manifest)
$cert = New-SelfSignedCertificate `
  -Type Custom -Subject "CN=XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX" `
  -KeyUsage DigitalSignature -FriendlyName "CursorHighlighterTest" `
  -CertStoreLocation "Cert:\CurrentUser\My" `
  -TextExtension @("2.5.29.37={text}1.3.6.1.5.5.7.3.3", "2.5.29.19={text}")

# 2. Export as .pfx
$pwd = ConvertTo-SecureString -String "TestPassword" -Force -AsPlainText
Export-PfxCertificate -Cert $cert `
  -FilePath "CursorHighlighterTest.pfx" -Password $pwd

# 3. Sign the MSIX
& "C:\Program Files (x86)\Windows Kits\10\bin\10.*\x64\signtool.exe" sign `
  /fd SHA256 /a /f CursorHighlighterTest.pfx /p TestPassword `
  dist\CursorHighlighter.msix

# 4. Trust the cert (required for sideloading)
Import-PfxCertificate -FilePath "CursorHighlighterTest.pfx" `
  -CertStoreLocation "Cert:\LocalMachine\Root" -Password $pwd

# 5. Install
Add-AppxPackage dist\CursorHighlighter.msix
```

> The self-signed cert is only for local testing.  When you submit to Partner
> Center, Microsoft signs the package with their trusted certificate — you do
> not need to sign it for the Store upload.

### 3.3  Run and verify

- Open Start, search **Cursor Highlighter**, and launch it.
- Confirm the circle follows the cursor, settings open, and the tray icon appears.
- Check that settings survive a restart (stored via MSIX virtual file system).

---

## Part 4 — Submit to Partner Center

1. Go to your app's Partner Center page → **Start your submission**.
2. Complete each section:
   - **Pricing and availability** — Free, all markets (or choose)
   - **Properties** — Category: **Utilities & tools**; Age rating: questionnaire (select "no" for all mature content)
   - **Store listing** — Description, screenshots (min 1 screenshot, 1366×768+), short description
   - **Packages** — Upload `dist\CursorHighlighter.msix`
3. Click **Submit to the Store**.

Microsoft reviews the submission (typically 1–3 business days).  You will
receive an email when approved.

---

## Updating the app

1. Increment the version in `build\appxmanifest.xml`:
   ```xml
   <Identity ... Version="1.1.0.0" />
   ```
   (The last digit must always be 0 for Store packages.)
2. Re-run `build\build_store.bat`.
3. Go to Partner Center → your app → **Update** and upload the new `.msix`.

---

## File overview

```
cursor_highlighter/
  build/
    build_store.bat          ← Run this to build everything
    cursor_highlighter.spec  ← PyInstaller configuration
    create_icons.py          ← Generates all Store icon assets
    appxmanifest.xml         ← MSIX package manifest (edit placeholders first)
    package_msix.py          ← Assembles and packs the MSIX
    assets/                  ← Generated by create_icons.py
      *.png                  ← All required Store icon sizes
      icon.ico               ← Executable icon
  dist/
    CursorHighlighter/       ← PyInstaller output (standalone exe + DLLs)
    CursorHighlighter.msix   ← Final package ready for upload
    msix_staging/            ← Intermediate staging folder
  STORE_GUIDE.md             ← This file
```
