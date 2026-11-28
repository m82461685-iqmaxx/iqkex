<!--
REPO LAYOUT (file names are case-sensitive, keep them exactly):

  README.md                          <- repo root (first page)
  assets/                            <- folder name: lowercase "assets"
    download-button.svg              (big download button)
    logo.png                         (main logo, static image)
    divider.svg                      (animated divider between sections)
    preview-1.png                    (home screen screenshot)
    prewiew-2.png                    (model select screenshot; "prewiew" spelling is intentional)
    heading-title.svg                + heading-title-dark.svg
    heading-quick-start.svg          + heading-quick-start-dark.svg
    heading-interface.svg            + heading-interface-dark.svg
    heading-installation.svg         + heading-installation-dark.svg
    heading-video-guides.svg         + heading-video-guides-dark.svg
    heading-uninstall.svg            + heading-uninstall-dark.svg
    heading-storage-safety.svg       + heading-storage-safety-dark.svg

DOWNLOAD LINK: Dropbox with dl=1 (starts the download immediately, no preview page).
-->

<p align="center">
  <img src="assets/logo.png" alt="IQkex" width="560">
</p>

<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/heading-title-dark.svg">
    <img src="assets/heading-title.svg" alt="IQKEX for Android" width="420">
  </picture>
</h1>

<p align="center"><strong>A practical installation guide for Android + Termux</strong></p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Android-3DDC84?style=for-the-badge&logo=android&logoColor=white" alt="Android">
  <img src="https://img.shields.io/badge/Terminal-Termux-111111?style=for-the-badge&logo=gnometerminal&logoColor=white" alt="Termux">
  <img src="https://img.shields.io/badge/Runtime-Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
</p>

<p align="center">
  <a href="#quick-start"><img src="https://img.shields.io/badge/QUICK_START-138A3D?style=for-the-badge" alt="Quick start"></a>
  <a href="#installation"><img src="https://img.shields.io/badge/INSTALLATION-1F6FEB?style=for-the-badge" alt="Installation"></a>
  <a href="#interface"><img src="https://img.shields.io/badge/SCREENSHOTS-8957E5?style=for-the-badge" alt="Screenshots"></a>
</p>

<p align="center">
  <a href="#video-guides"><img src="https://img.shields.io/badge/VIDEO_GUIDES-E4405F?style=for-the-badge" alt="Video guides"></a>
  <a href="#uninstall"><img src="https://img.shields.io/badge/UNINSTALL-D29922?style=for-the-badge" alt="Uninstall"></a>
  <a href="#storage-and-safety"><img src="https://img.shields.io/badge/STORAGE_%26_SAFETY-DA3633?style=for-the-badge" alt="Storage and safety"></a>
</p>

<p align="center">
  <img src="assets/divider.svg" alt="" width="100%">
</p>

<a name="quick-start"></a>
<h2 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/heading-quick-start-dark.svg">
    <img src="assets/heading-quick-start.svg" alt="Quick start" width="320">
  </picture>
</h2>

> [!WARNING]
> The original guide recommends **more than 40 GB of free storage**. Please read [Storage and safety](#storage-and-safety) before installing.

<p align="center">
  <a href="https://dl.dropboxusercontent.com/scl/fi/s8zz1ixgkhfsctsj0w046/Iqkex-android.pyz?rlkey=kjqpm731poyt4ls5tzta2ue16&st=909znxa4&dl=1">
    <img src="assets/download-button.svg" alt="DOWNLOAD NOW: iqkex-android.pyz" width="400">
  </a>
</p>

<p align="center"><strong>Tap the big green button. The download starts right away.</strong></p>

<p align="center"><sub>Button not showing? <a href="https://dl.dropboxusercontent.com/scl/fi/s8zz1ixgkhfsctsj0w046/Iqkex-android.pyz?rlkey=kjqpm731poyt4ls5tzta2ue16&st=909znxa4&dl=1">Tap here to download iqkex-android.pyz</a></sub></p>

The package is named `iqkex-android.pyz`. Only download and run it if you trust its source.

### Two ways to get it

<p align="center">
  <a href="#method-a"><img src="https://img.shields.io/badge/METHOD_A-Browser_download-1F6FEB?style=for-the-badge" alt="Method A: browser download"></a>
  <a href="#method-b"><img src="https://img.shields.io/badge/METHOD_B-Direct_in_Termux-8957E5?style=for-the-badge" alt="Method B: direct in Termux"></a>
</p>

### At a glance

| # | Step | What to do |
|:---:|:---:|---|
| 01 | Prepare | Install Termux from [F-Droid](https://f-droid.org/packages/com.termux/) |
| 02 | Download | Tap the green button (Method A) or use one Termux command (Method B) |
| 03 | Set up | Update packages, install Python |
| 04 | Install | Run `python iqkex-android.pyz --install` |
| 05 | Launch | Enter `iqkex` |

<p align="center">
  <a href="https://f-droid.org/packages/com.termux/"><img src="https://img.shields.io/badge/GET_TERMUX-F--Droid-111111?style=for-the-badge&logo=fdroid&logoColor=white" alt="Get Termux from F-Droid"></a>
</p>

<p align="center">
  <img src="assets/divider.svg" alt="" width="100%">
</p>

<a name="interface"></a>
<h2 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/heading-interface-dark.svg">
    <img src="assets/heading-interface.svg" alt="Preview the IQkex interface" width="320">
  </picture>
</h2>

<p align="center">
  <img src="assets/preview-1.png" alt="preview-1.png: IQkex home screen" width="560">
</p>

<p align="center"><sub><strong>preview-1.png</strong> · Home screen with the prompt box and agents</sub></p>

<p align="center">
  <img src="assets/prewiew-2.png" alt="prewiew-2.png: IQkex model selection" width="560">
</p>

<p align="center"><sub><strong>prewiew-2.png</strong> · Model selection list</sub></p>

<p align="center">
  <img src="assets/divider.svg" alt="" width="100%">
</p>

<a name="installation"></a>
<h2 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/heading-installation-dark.svg">
    <img src="assets/heading-installation.svg" alt="Installation and setup" width="320">
  </picture>
</h2>

### 1 · Install Termux

Install Termux from [F-Droid](https://f-droid.org/packages/com.termux/). The original guide advises against the Play Store version.

### 2 · Update Termux and install Python

```bash
pkg update && pkg upgrade
pkg install python
```

If Termux asks you to continue, enter `y` and press **Enter**.

<a name="method-a"></a>
### 3A · Method A: browser download

Tap the green **TAP TO DOWNLOAD** button above and save `iqkex-android.pyz` to Downloads. Then in Termux:

```bash
termux-setup-storage
```

Allow the permission request, then go to your Downloads folder (the folder name is lowercase):

```bash
cd ~/storage/downloads
```

Create a folder and move the package into it:

```bash
mkdir -p iqkex && mv -- [Ii]qkex-android.pyz iqkex/iqkex-android.pyz
cd iqkex
```

<a name="method-b"></a>
### 3B · Method B: direct download inside Termux

No storage permission and no browser needed. Copy and paste this whole block:

```bash
pkg install curl -y
mkdir -p ~/iqkex && cd ~/iqkex
curl -L -o iqkex-android.pyz "https://dl.dropboxusercontent.com/scl/fi/s8zz1ixgkhfsctsj0w046/Iqkex-android.pyz?rlkey=kjqpm731poyt4ls5tzta2ue16&st=909znxa4&dl=1"
```

### 4 · Install IQkex

From the folder that contains the package, run the installer:

```bash
python iqkex-android.pyz --install
```

Keep Termux open until installation finishes. You may see:

```text
[ iqkex ]  unpacking core..
```

### 5 · Launch IQkex

```bash
iqkex
```

<p align="center">
  <img src="assets/divider.svg" alt="" width="100%">
</p>

<a name="video-guides"></a>
<h2 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/heading-video-guides-dark.svg">
    <img src="assets/heading-video-guides.svg" alt="Video guides" width="320">
  </picture>
</h2>

<p align="center">
  <a href="https://www.instagram.com/reel/Dfeb4OAualp/?jplx=MWFheXMzaXo1cm5icg==">
    <img src="https://img.shields.io/badge/TAP_TO_WATCH-INSTAGRAM_REEL-E4405F?style=for-the-badge&logo=instagram&logoColor=white" alt="Tap to watch the Instagram Reel" width="360">
  </a>
</p>

<p align="center">
  <a href="https://youtube.com/shorts/O65LHvRbOKQ?si=zVCku1qFCYxTvYjW">
    <img src="https://img.shields.io/badge/TAP_TO_WATCH-YOUTUBE_SHORT-FF0000?style=for-the-badge&logo=youtube&logoColor=white" alt="Tap to watch the YouTube Short" width="360">
  </a>
</p>

<p align="center">
  <img src="assets/divider.svg" alt="" width="100%">
</p>

<a name="uninstall"></a>
<h2 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/heading-uninstall-dark.svg">
    <img src="assets/heading-uninstall.svg" alt="Uninstall" width="320">
  </picture>
</h2>

Run these commands in Termux to remove the launcher and extracted core:

```bash
rm -f "$PREFIX/bin/iqkex"
rm -f "$PREFIX/lib/iqkex/iqkex.linux-aarch64"
rmdir "$PREFIX/lib/iqkex" 2>/dev/null
```

<p align="center">
  <img src="assets/divider.svg" alt="" width="100%">
</p>

<a name="storage-and-safety"></a>
<h2 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/heading-storage-safety-dark.svg">
    <img src="assets/heading-storage-safety.svg" alt="Storage and safety" width="320">
  </picture>
</h2>

IQkex may install many packages and create cache files, so storage use can grow over time. The original guide recommends not installing it on a phone with less than **40 GB free**.

To clear Termux data, open the app's **App info** page and choose **Clear data**. This removes Termux, Python, IQkex, installed packages, and files saved inside Termux. Back up anything important first. If you only need to free a small amount of space, try **Clear cache** instead.

<p align="center">
  <a href="#quick-start"><img src="https://img.shields.io/badge/BACK_TO_TOP-111111?style=for-the-badge" alt="Back to top"></a>
</p>

<p align="center">
  <img src="assets/divider.svg" alt="" width="100%">
</p>

<p align="center"><sub>© 2026 S DEEPAK KUMAR / IQ MAXX · All rights reserved</sub></p>
