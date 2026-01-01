# 🎓 MongoDB Tutorial - University Registration System

[![MongoDB](https://img.shields.io/badge/MongoDB-47A248?style=for-the-badge&logo=mongodb&logoColor=white)](https://www.mongodb.com/)
[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Jupyter](https://img.shields.io/badge/Jupyter-F37626?style=for-the-badge&logo=jupyter&logoColor=white)](https://jupyter.org/)

A comprehensive MongoDB tutorial implementing a **University Course Registration System**. This project serves as an educational resource for learning MongoDB concepts from basics to advanced topics.

---

## 📚 About This Project

**Author:** Gharsallah Islem  
**Instructor:** Dr. Ghlela Riadh  
**Institution:** ISET Rades - Département Technologies de l'Informatique  
**Class:** L3 DSI2  
**Course:** Atelier Base de Données Avancées  
**Academic Year:** 2024/2025

---

## 📖 Table of Contents

1. **Introduction to MongoDB**
   - What is MongoDB?
   - NoSQL vs SQL Comparison
   - BSON Format
   - Architecture & Features

2. **Getting Started**
   - Connection Configuration
   - Database & Collections Setup

3. **Data Modeling**
   - Embedded Documents
   - Referenced Documents
   - Schema Design Patterns

4. **CRUD Operations**
   - Create (Insert)
   - Read (Find/Query)
   - Update
   - Delete

5. **Advanced Queries**
   - Comparison Operators
   - Logical Operators
   - Array Operators
   - Projections

6. **Aggregation Framework**
   - Pipeline Concept
   - $match, $group, $sort
   - $lookup (Joins)
   - $unwind, $project, $facet

7. **Indexing**
   - Index Types
   - Creating Indexes
   - Performance Analysis

8. **Views in MongoDB**

9. **JavaScript in MongoDB**
   - MongoDB Shell (mongosh)
   - Server-side JavaScript
   - Stored Functions

10. **MongoDB Tools**
    - mongodump/mongorestore
    - mongoexport/mongoimport

---

## 🗂️ Project Structure

```
├── Code.py                         # Complete Python script with all MongoDB operations
├── MongoDB_Course_Notebook.ipynb   # Interactive Jupyter notebook with explanations
└── README.md                       # Project documentation
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- MongoDB Atlas account (or local MongoDB installation)
- pip (Python package manager)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/Gharsallah-Islem/Mongodb-tutorial-NoteBook.git
   cd Mongodb-tutorial-NoteBook
   ```

2. **Install required packages**
   ```bash
   pip install pymongo certifi
   ```

3. **Configure MongoDB Connection**
   - Update the connection URI in `Code.py` with your MongoDB Atlas credentials
   - Ensure your IP is whitelisted in MongoDB Atlas Network Access

### Running the Project

**Option 1: Run the Python Script**
```bash
python Code.py
```

**Option 2: Use the Jupyter Notebook**
```bash
jupyter notebook MongoDB_Course_Notebook.ipynb
```

---

## 💡 Key Features

- ✅ **Complete CRUD Operations** - Create, Read, Update, Delete with various methods
- ✅ **Schema Validation** - JSON Schema validation for data integrity
- ✅ **Aggregation Pipelines** - Complex data transformations and analytics
- ✅ **Indexing Strategies** - Performance optimization techniques
- ✅ **MongoDB Views** - Virtual collections for simplified queries
- ✅ **Bilingual Documentation** - French and English explanations

---

## 🔧 Technologies Used

| Technology | Purpose |
|------------|---------|
| **MongoDB Atlas** | Cloud-hosted NoSQL database |
| **PyMongo** | Python driver for MongoDB |
| **Jupyter Notebook** | Interactive development environment |
| **Python** | Programming language |
| **certifi** | TLS/SSL certificate handling |

---

## 📊 Database Schema

The project implements a University Registration System with the following collections:

- **Students** - Student information with embedded addresses
- **Courses** - Course details with schema validation
- **Registrations** - Course registrations linking students and courses
- **Professors** - Faculty information

---

## 🎯 Learning Objectives

After completing this tutorial, you will be able to:

1. Understand the differences between SQL and NoSQL databases
2. Design efficient MongoDB schemas
3. Perform complex queries using MongoDB Query Language (MQL)
4. Build aggregation pipelines for data analysis
5. Implement proper indexing strategies
6. Use MongoDB tools for backup and data migration

---

## 📝 License

This project is created for educational purposes as part of the Advanced Database Workshop course.

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! Feel free to check the issues page.

---

## 📧 Contact

**Gharsallah Islem**  
ISET Rades - L3 DSI2

---

⭐ **If you found this tutorial helpful, please give it a star!** ⭐
