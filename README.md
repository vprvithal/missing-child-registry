# 🔍 Missing Child Registry

A secure, QR-based web application to register missing children, generate wristband QR codes, and file complaint reports — built with **Streamlit**.

---

## ✨ Features

| Feature | Description |
|---|---|
| 📝 **Child Registration** | Register child details (name, age, gender, parent, contacts, address, photo) |
| 🏷️ **QR Wristband** | Auto-generates a unique QR code and printable wristband/pendant on registration |
| 🔎 **Complaint Filing** | Scan or enter the QR ID to view child details and file a located/found report |
| 🔐 **Admin Panel** | Password-protected panel showing all registrations and complaints with search |
| 💾 **JSON Storage** | All data stored in local JSON files — easy to inspect and back up |

---

## 🚀 Deploy on Streamlit Cloud (Free)

### Step 1 — Push to GitHub
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/missing-child-registry.git
git push -u origin main
```

### Step 2 — Deploy
1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Click **New app**
3. Select your GitHub repo
4. Set **Main file path** → `app.py`
5. Click **Deploy**

---

## 🖥️ Run Locally

```bash
# 1. Install system dependency (Linux/Ubuntu)
sudo apt-get install libzbar0

# 2. Install Python packages
pip install -r requirements.txt

# 3. Run the app
streamlit run app.py
```

---

## 🔐 Admin Password

Default password: **`admin123`**

> ⚠️ Change this before deploying! Open `app.py` and update line:
> ```python
> ADMIN_PASSWORD = "admin123"   # ← change this
> ```

---

## 📁 Project Structure

```
missing-child-registry/
├── app.py                  # Main application
├── requirements.txt        # Python dependencies
├── packages.txt            # System packages (for Streamlit Cloud)
├── .streamlit/
│   └── config.toml         # Theme & server config
├── data/
│   ├── registrations.json  # Child registration records (auto-created)
│   ├── complaints.json     # Complaint reports (auto-created)
│   └── images/             # Uploaded child photos (auto-created)
└── README.md
```

---

## 📋 How It Works

### Register a Child
1. Click **Register** on the home page
2. Fill in the child's details and upload a photo
3. Click **Register & Generate QR Code**
4. Download the **QR Code** or the **Wristband/Pendant** card
5. Print, laminate, and attach to the child

### File a Complaint
1. Click **Complaint Registration** on the home page
2. Upload a photo of the QR code **or** enter the Unique ID manually
3. Child details will appear on screen
4. Fill in your contact info, location, and notes
5. Click **Submit Complaint Report**

### Admin Panel
1. Click **🔐 Admin** (top-right corner)
2. Enter the admin password
3. View all registrations, complaints, stats, and download QR codes

---

## 🛡️ Privacy Note

All data is stored locally in the `data/` folder. No data is sent to any third-party server.

---

*Built with ❤️ to help bring children home safely.*
