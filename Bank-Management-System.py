import mysql.connector
from tkinter import *
from tkinter import messagebox, ttk

# Database Connection
conn = mysql.connector.connect(host="localhost", user="root", password="system", database="bank_db")
cursor = conn.cursor()

# MySQL Database Schema
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(100) NOT NULL,
    role ENUM('customer', 'admin') NOT NULL
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS customers (
    customer_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100),
    email VARCHAR(100) UNIQUE,
    phone VARCHAR(15),
    address TEXT,
    account_type ENUM('savings', 'current'),
    balance DECIMAL(10,2) DEFAULT 0.00
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS transactions (
    transaction_id INT PRIMARY KEY AUTO_INCREMENT,
    customer_id INT,
    transaction_type ENUM('deposit', 'withdrawal', 'transfer'),
    amount DECIMAL(10,2),
    transaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);
""")

conn.commit()

# GUI Window
root = Tk()
root.title("Bank Management System")
root.geometry("400x400")

# Login Function
def login():
    username = entry_user.get()
    password = entry_pass.get()
    
    cursor.execute("SELECT role FROM users WHERE username=%s AND password=%s", (username, password))
    result = cursor.fetchone()
    
    if result:
        role = result[0]
        messagebox.showinfo("Login Successful", f"Welcome, {role}")
        if role == "admin":
            admin_dashboard()
        else:
            customer_dashboard()
    else:
        messagebox.showerror("Error", "Invalid Credentials")

def admin_dashboard():
    admin_win = Toplevel(root)
    admin_win.title("Admin Dashboard")
    admin_win.geometry("600x400")
    Label(admin_win, text="Admin Controls", font=("Arial", 14)).pack()
    Button(admin_win, text="View All Transactions", command=view_transactions).pack(pady=5)
    Button(admin_win, text="View All Customers", command=view_customers).pack(pady=5)
    Button(admin_win, text="Backup Database", command=backup_database).pack(pady=5)

def view_transactions():
    trans_win = Toplevel(root)
    trans_win.title("All Transactions")
    trans_win.geometry("500x300")
    tree = ttk.Treeview(trans_win, columns=("ID", "Customer", "Type", "Amount", "Date"), show='headings')
    tree.heading("ID", text="ID")
    tree.heading("Customer", text="Customer ID")
    tree.heading("Type", text="Type")
    tree.heading("Amount", text="Amount")
    tree.heading("Date", text="Date")
    tree.pack(fill=BOTH, expand=True)
    cursor.execute("SELECT * FROM transactions")
    for row in cursor.fetchall():
        tree.insert("", END, values=row)

def view_customers():
    cust_win = Toplevel(root)
    cust_win.title("All Customers")
    cust_win.geometry("500x300")
    tree = ttk.Treeview(cust_win, columns=("ID", "Name", "Email", "Balance"), show='headings')
    tree.heading("ID", text="ID")
    tree.heading("Name", text="Name")
    tree.heading("Email", text="Email")
    tree.heading("Balance", text="Balance")
    tree.pack(fill=BOTH, expand=True)
    cursor.execute("SELECT customer_id, name, email, balance FROM customers")
    for row in cursor.fetchall():
        tree.insert("", END, values=row)

def backup_database():
    import os, time
    backup_file = f"backup_{time.strftime('%Y%m%d%H%M%S')}.sql"
    os.system(f"mysqldump -u root -p yourpassword bank_db > {backup_file}")
    messagebox.showinfo("Backup", f"Database backup saved as {backup_file}")

def customer_dashboard():
    customer_win = Toplevel(root)
    customer_win.title("Customer Dashboard")
    Label(customer_win, text="Customer Services", font=("Arial", 14)).pack()
    Button(customer_win, text="Deposit Money", command=deposit).pack()
    Button(customer_win, text="Withdraw Money", command=withdraw).pack()

def deposit():
    amount = float(entry_amount.get())
    cursor.execute("UPDATE customers SET balance = balance + %s WHERE customer_id = %s", (amount, 1))
    conn.commit()
    messagebox.showinfo("Success", "Deposit Successful")

def withdraw():
    amount = float(entry_amount.get())
    cursor.execute("SELECT balance FROM customers WHERE customer_id = 1")
    balance = cursor.fetchone()[0]
    if balance >= amount:
        cursor.execute("UPDATE customers SET balance = balance - %s WHERE customer_id = %s", (amount, 1))
        conn.commit()
        messagebox.showinfo("Success", "Withdrawal Successful")
    else:
        messagebox.showerror("Error", "Insufficient Balance")

# Login UI
Label(root, text="Username").pack()
entry_user = Entry(root)
entry_user.pack()
Label(root, text="Password").pack()
entry_pass = Entry(root, show="*")
entry_pass.pack()
Button(root, text="Login", command=login).pack()

# Amount Entry UI
Label(root, text="Enter Amount").pack()
entry_amount = Entry(root)
entry_amount.pack()

root.mainloop()
