# 🎓 EduTrack

EduTrack is a **Flask-based student management system** designed to efficiently manage student data, reports, and administrative tasks. It provides a simple and organized way to handle academic records and related operations.

---

## 🚀 Features

* 📊 Student data management
* 📝 Generate reports
* 🔐 Secure configuration using `.env`
* 🗄️ Database integration (SQLite)
* 🌐 Backend built with Flask
* ⚡ Clean and modular project structure

---

## 📁 Project Structure

```
EduTrack/
│
├── app/                  # Main application package
├── instance/             # Instance-specific files
├── __pycache__/          # Compiled Python files (ignored)
│
├── app.py                # Main app entry
├── config.py             # Configuration settings
├── models.py             # Database models
├── routes.py             # Application routes
├── extensions.py         # Flask extensions
│
├── database.db           # SQLite database
├── requirements.txt      # Dependencies
├── run.py                # Run script
├── wsgi.py               # WSGI entry point
│
├── .env                  # Environment variables (ignored)
├── .gitignore            # Git ignore file
└── README.md             # Project documentation
```

---

## ⚙️ Installation

### 1. Clone the repository

```
git clone https://github.com/your-username/EduTrack.git
cd EduTrack
```

---

### 2. Create virtual environment

```
python -m venv venv
```

Activate it:

* Windows:

```
venv\Scripts\activate
```

* Mac/Linux:

```
source venv/bin/activate
```

---

### 3. Install dependencies

```
pip install -r requirements.txt
```

---

### 4. Set environment variables

Create a `.env` file and configure:

```
SECRET_KEY=your_secret_key
DATABASE_URL=sqlite:///database.db
```

---

### 5. Run the application

```
python run.py
```

---

## 🌐 Usage

* Open browser and go to:

```
http://127.0.0.1:5000/
```

* Use the interface to manage students and generate reports.

---

## 🛠️ Technologies Used

* Python 🐍
* Flask 🌐
* SQLite 🗄️
* JavaScript ⚡

---

## 🔒 Security Notes

* `.env` file is ignored to protect sensitive data
* Database file is not recommended for production use

---

## 📌 Future Improvements

* User authentication system
* Better UI/UX
* Deployment support (Render / Docker)
* REST API expansion

---

## 👨‍💻 Author

Developed by **Mann Saini**

---

## ⭐ Contribute

Feel free to fork this repository and contribute!

---

## 📄 License

This project is open-source and available under the MIT License.
