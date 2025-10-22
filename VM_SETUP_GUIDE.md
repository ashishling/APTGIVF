# 🖥️ Virtual Machine Setup Guide for Web Scraping

## Why Use a VM?

**Benefits:**
- ✅ **Frees your computer** - work while scraping runs
- ✅ **24/7 operation** - no sleep mode interruptions
- ✅ **Browser stays "focused"** - remote desktop keeps window active
- ✅ **Reliable** - dedicated to one task
- ✅ **Resumable** - VM can be stopped/started anytime

---

## 🌟 **Option 1: Google Cloud Platform (GCP)** ⭐ **RECOMMENDED**

### Why GCP?
- 💰 **$300 free credits** for new users (90 days)
- 💰 **Always-free tier** - e2-micro instance (enough for this task)
- 🖥️ **GUI desktop** available with Chrome Remote Desktop
- 🐧 **Ubuntu Linux** - Python pre-installed

### Cost Estimate:
- **Free tier**: $0/month (e2-micro with 30GB disk)
- **Paid tier**: ~$5-10/month for a small instance
- **This project**: ~$0-2 for 2-3 days of scraping

---

### 📋 GCP Setup Instructions (Detailed)

#### Step 1: Create GCP Account
1. Go to https://cloud.google.com/
2. Click "Get started for free"
3. Sign in with Google account
4. Enter billing info (required but won't be charged during free trial)
5. Get $300 in credits

#### Step 2: Create a VM Instance
1. Go to **Compute Engine** → **VM Instances**
2. Click **"Create Instance"**
3. Configure:
   ```
   Name: ivf-scraper
   Region: us-central1 (or closest to you)
   Zone: us-central1-a
   
   Machine configuration:
   - Series: E2
   - Machine type: e2-medium (2 vCPU, 4 GB memory)
     (e2-micro works but slower)
   
   Boot disk:
   - Operating System: Ubuntu
   - Version: Ubuntu 22.04 LTS
   - Boot disk type: Balanced persistent disk
   - Size: 30 GB
   
   Firewall:
   - ✅ Allow HTTP traffic
   - ✅ Allow HTTPS traffic
   ```
4. Click **"Create"**
5. Wait 1-2 minutes for VM to start

#### Step 3: Install Desktop Environment & Chrome Remote Desktop

**Connect via SSH:**
1. In VM Instances, click **"SSH"** button next to your VM
2. Browser-based terminal opens

**Run these commands:**

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Chrome Remote Desktop
wget https://dl.google.com/linux/direct/chrome-remote-desktop_current_amd64.deb
sudo apt install -y ./chrome-remote-desktop_current_amd64.deb

# Install desktop environment (Xfce - lightweight)
sudo DEBIAN_FRONTEND=noninteractive apt install -y xfce4 desktop-base dbus-x11 xscreensaver

# Configure Chrome Remote Desktop to use Xfce
sudo bash -c 'echo "exec /etc/X11/Xsession /usr/bin/xfce4-session" > /etc/chrome-remote-desktop-session'

# Install Chrome browser
wget https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb
sudo apt install -y ./google-chrome-stable_current_amd64.deb

# Install Python and dependencies
sudo apt install -y python3-pip python3-venv git

# Reboot
sudo reboot
```

**Wait 1 minute for reboot.**

#### Step 4: Setup Chrome Remote Desktop

1. On your **LOCAL computer**, go to: https://remotedesktop.google.com/headless
2. Click **"Begin"** → **"Next"** → **"Authorize"**
3. Select your VM's Google account
4. Copy the command shown (starts with `DISPLAY=`)
5. Back in your VM's SSH terminal, paste and run that command
6. Enter a 6-digit PIN when prompted (you'll use this to connect)

#### Step 5: Connect to VM Desktop

1. On your **LOCAL computer**, go to: https://remotedesktop.google.com/access
2. You should see "ivf-scraper" in the list
3. Click it, enter your 6-digit PIN
4. You're now in the Ubuntu desktop! 🎉

#### Step 6: Setup Scraper on VM

**In the VM's desktop, open Terminal:**

```bash
# Clone your project (or upload files)
# Option A: If you have GitHub
git clone https://github.com/yourusername/APTGIVFClinics.git
cd APTGIVFClinics

# Option B: Upload files manually
# Use Chrome Remote Desktop's file transfer feature
# Or use gcloud scp from your local machine:
# gcloud compute scp --recurse ~/path/to/APTGIVFClinics ivf-scraper:~ --zone=us-central1-a

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install pandas selenium webdriver-manager

# Run the scraper!
python batch_scrape_reviews.py
```

**Now you can:**
- ✅ Close Chrome Remote Desktop (scraper keeps running!)
- ✅ Shut your local computer
- ✅ Check progress anytime by reconnecting
- ✅ Let it run for 10-15 hours

#### Step 7: Download Results

**When scraping is complete:**

```bash
# In VM terminal, create a zip of results
cd APTGIVFClinics
zip -r reviews_data.zip reviews_data/

# Download via Chrome Remote Desktop file transfer
# Or use gcloud from your local machine:
# gcloud compute scp ivf-scraper:~/APTGIVFClinics/reviews_data.zip . --zone=us-central1-a
```

#### Step 8: Stop/Delete VM (Save Money!)

**After scraping is done:**

1. **Stop VM** (keeps disk, can restart later):
   - Go to Compute Engine → VM Instances
   - Click checkbox next to VM
   - Click **"Stop"**
   - Cost: ~$1/month for stopped VM (just disk storage)

2. **Delete VM** (removes everything):
   - Click checkbox next to VM
   - Click **"Delete"**
   - Cost: $0/month

---

## 💰 **Option 2: AWS EC2 - FREE TIER**

### Why AWS?
- 💰 **750 hours/month free** for 12 months (t2.micro/t3.micro)
- 🌐 **Most popular** cloud provider
- 🖥️ Windows or Linux options

### Cost Estimate:
- **Free tier**: $0/month for first 12 months
- **After free tier**: ~$8-10/month for t3.small
- **This project**: $0 if within first year

### Quick Setup:

1. **Create AWS Account**: https://aws.amazon.com/free/
2. **Launch EC2 Instance**:
   - AMI: Ubuntu 22.04 LTS
   - Instance type: t2.micro (free tier) or t3.small (faster)
   - Storage: 30 GB
   - Security group: Allow SSH (port 22)
3. **Install Desktop** (same commands as GCP above)
4. **Use VNC** instead of Chrome Remote Desktop:
   ```bash
   sudo apt install -y tigervnc-standalone-server tigervnc-common
   vncserver :1
   # Connect with VNC client (RealVNC, TightVNC)
   ```

---

## 💻 **Option 3: DigitalOcean - SIMPLE & CHEAP**

### Why DigitalOcean?
- 💰 **$200 free credits** for 60 days (new users)
- 🎯 **Simplest interface** - great for beginners
- 💵 **Predictable pricing** - $6/month for basic droplet

### Cost Estimate:
- **With credits**: $0 for first 60 days
- **After credits**: $6-12/month
- **This project**: $0-1 for 2-3 days

### Quick Setup:

1. **Create Account**: https://www.digitalocean.com/
2. **Create Droplet**:
   - Image: Ubuntu 22.04 LTS
   - Plan: Basic ($6/month - 1 GB RAM)
   - Datacenter: Closest to you
3. **Follow same setup as GCP** (Chrome Remote Desktop or VNC)

---

## 🏠 **Option 4: Local VM (No Cloud Account)**

### Use VirtualBox (FREE) or Parallels (Paid)

**Good if:**
- ❌ Don't want to create cloud account
- ❌ Don't want to enter credit card
- ✅ Have spare disk space (~30 GB)
- ⚠️ Computer must stay on (defeats the purpose somewhat)

### VirtualBox Setup:

1. **Download VirtualBox**: https://www.virtualbox.org/
2. **Download Ubuntu**: https://ubuntu.com/download/desktop
3. **Create VM**:
   - Memory: 4 GB
   - Storage: 30 GB
   - Network: Bridged or NAT
4. **Install Ubuntu** in VM
5. **Follow same scraper setup**

**Downside:**
- 😕 Your computer must stay on and running
- 😕 Uses your computer's resources
- 😕 If laptop, must plug in (battery drain)

---

## 📊 **Comparison Table**

| Option | Cost | Setup Time | Difficulty | Computer Free? | Best For |
|--------|------|------------|------------|----------------|----------|
| **GCP** | $0-2 | 20 min | Medium | ✅ Yes | Most users |
| **AWS** | $0 | 25 min | Medium-Hard | ✅ Yes | AWS users |
| **DigitalOcean** | $0-1 | 15 min | Easy | ✅ Yes | Beginners |
| **VirtualBox** | $0 | 30 min | Medium | ❌ No | No cloud access |
| **Your Computer** | $0 | 0 min | Easy | ❌ No | Quick test |

---

## 🎯 **My Recommendation**

### For This Project: **Google Cloud Platform (GCP)**

**Why:**
1. ✅ **$300 free credits** - More than enough
2. ✅ **Chrome Remote Desktop** - Works perfectly with Chrome browser
3. ✅ **Easy to use** - Good web interface
4. ✅ **Reliable** - Enterprise-grade infrastructure
5. ✅ **Free tier** - Can keep VM running for free after credits

### Timeline:
- ⏱️ **Setup**: 20-30 minutes
- ⏱️ **File transfer**: 5 minutes
- ⏱️ **Scraping**: 10-15 hours (unattended)
- ⏱️ **Download results**: 5 minutes

**Total time investment**: ~45 minutes of your time
**Computer free time**: 10-15 hours while scraping runs

---

## 🚀 **Quick Start Checklist**

### GCP Setup (Recommended):
- [ ] Create GCP account → get $300 credits
- [ ] Create VM instance (e2-medium, Ubuntu 22.04)
- [ ] SSH into VM
- [ ] Install Chrome Remote Desktop + Desktop Environment
- [ ] Setup Chrome Remote Desktop connection
- [ ] Connect via remote desktop
- [ ] Upload project files
- [ ] Install Python dependencies
- [ ] Run `python batch_scrape_reviews.py`
- [ ] Check back in 10-15 hours
- [ ] Download results
- [ ] Stop/delete VM

---

## 💡 **Pro Tips**

### 1. Keep VM Running Overnight
- Start scraper before bed
- Check progress in morning
- Should be done or nearly done

### 2. Monitor Progress
- Connect via Chrome Remote Desktop anytime
- Check terminal output
- See how many clinics completed

### 3. Save Costs
- **Stop VM** when not using (not delete)
- Only pay for disk storage (~$1/month)
- Restart when needed

### 4. File Transfer
- Chrome Remote Desktop has built-in file transfer
- Or use `gcloud scp` command
- Or upload to Google Drive from VM

### 5. Backup Results
- VM's disk data persists even when stopped
- But good to download results as backup
- Upload to your Google Drive from VM for safety

---

## ❓ **FAQ**

### Q: Will I be charged?
**A:** Not during free trial/credits period. After that, only if you forget to stop/delete VM.

### Q: How do I stop charges?
**A:** Stop or delete the VM in the console. Check billing dashboard to confirm.

### Q: What if scraping fails mid-way?
**A:** Just run the script again - it skips completed clinics automatically.

### Q: Can I use Windows VM?
**A:** Yes, but Linux (Ubuntu) is recommended - simpler, cheaper, faster setup.

### Q: What if I run out of credits?
**A:** Switch to free tier instance (e2-micro) or pay ~$5-10/month for a small instance.

### Q: How do I transfer my files to VM?
**A:** 
1. Chrome Remote Desktop file transfer (drag & drop)
2. `gcloud scp` from local terminal
3. Git clone if you have a GitHub repo
4. Upload to Google Drive, download from VM

---

## 📞 **Need Help?**

If you get stuck at any step:
1. Check the specific error message
2. Google the error with "GCP" or "Ubuntu"
3. GCP has excellent documentation
4. Or ask for help with the specific step!

**This is the best way to run the scraper without blocking your computer! 🎉**

