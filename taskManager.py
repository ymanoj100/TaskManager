from tkinter import *
from tkinter import ttk
from tkinter import messagebox
import tkinter as tk

import bcrypt
import sqlite3


current_session = {"is_loggedin": False, "user_id": None, "username": None}

# Clear/destroy all windows
def clear_window():
    child_widgets = root.winfo_children()
    for widget in child_widgets:
        widget.destroy()


# Create the required tables for storing users and tasks
def createDatabase():
    # Create "tasks.db" if it does not exist and open a connection to db
    conn = sqlite3.connect("tasks.db")
    cursor = conn.cursor()

    # Create required tables for storing tasks related data by executing sql commands
    cursor.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, username varchar UNIQUE, password varchar)")
    cursor.execute("CREATE TABLE IF NOT EXISTS tasks (id INTEGER PRIMARY KEY AUTOINCREMENT, description text, is_completed boolean, user_id integer, FOREIGN KEY (user_id) REFERENCES users (id))")

    # close the connection
    conn.close()

createDatabase()

def registerUser(username, password):
    conn = sqlite3.connect("tasks.db")

    try:
        # Conver password from String to bytes and hash it with salt (random string added)
        bpassword = bytes(password, "utf-8")
        hash_password = bcrypt.hashpw(bpassword, bcrypt.gensalt())


        cursor = conn.cursor()

        sql_command = "INSERT INTO users (username, password) VALUES(?, ?)"
        user_data = (username, hash_password)
        # create user record in users table
        cursor.execute("INSERT INTO users (username, password) VALUES(?, ?)", user_data)


        conn.commit()

        message = messagebox.showinfo("Success", "Successfully registered. Please login ")


    except sqlite3.IntegrityError:
        messagebox.showerror("Error", f"Username {username} already exists")
        conn.close()

# Create a task in pending status based on description entered by the user
def createTask(description):

    description_entry = description.get()
    with (sqlite3.connect("tasks.db")) as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO tasks (description, user_id, is_completed) VALUES(?, ?, ?)",
                   (description_entry, current_session["user_id"], False))
        messagebox.showinfo("Success", "Task added successfully ")
        description.delete(0, "end")

# This method is invoked when a row
def on_row_click(event):
    global task_id
    selected_item = table.selection()
    if selected_item:
        row_values = table.item(selected_item[0], 'values')
        task_id = row_values[0]
    else:
        messagebox.showerror("Error", "Select a row before clicking on a button")

# View all logged in user tasks including task description, status
def viewTasks():
    clear_window()
    displayMenu()
    global table
    columns = ["id","description", "is_completed"]
    table = ttk.Treeview(root, columns=columns, show="headings", selectmode="browse")
    with (sqlite3.connect("tasks.db")) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, description, is_completed, user_id FROM tasks where user_id = ?", (current_session["user_id"],))
        rows = cursor.fetchall()

        # Create a table and display the results
        table.heading("id", text="Task Id")
        table.heading("description", text="Description")
        table.heading("is_completed", text="Status")

        table.column("id", width=5, anchor="center")
        table.column("description", width=100, anchor="center")
        table.column("is_completed", width=50, anchor="center")

        status = None
        for row in rows:

            if(row[2]):
                status = "Completed"
            else:
                status = "Pending"
            table.insert('', tk.END ,values=(row[0], row[1], status))


    table.pack(fill="both", expand="yes")
    table.bind('<<TreeviewSelect>>', on_row_click)
    bottom_frame = Frame(root)
    bottom_frame.pack(side="bottom", pady=20)

    complete_task_button = Button(bottom_frame, text="Complete Task", command=completeTask)
    delete_task_button = Button(bottom_frame,text="Delete Task", command=deleteTask)
    complete_task_button.pack(side="left")
    delete_task_button.pack(side="left")


# Complete a task given it's ID (Task_id is a global variable and accessed inside this)
def completeTask():
    with sqlite3.connect("tasks.db") as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE tasks SET is_completed = TRUE WHERE id = ?", (task_id,))
        conn.commit()
    viewTasks()

# Delete a task given it's ID (Task_id is a global variable and accessed inside this)
def deleteTask():
    with sqlite3.connect("tasks.db") as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()
    viewTasks()

# Display add task screen to gather task description
def addTask():
    clear_window()
    displayMenu()
    task_description_label = Label(root, text="Task Description")
    task_description_entry = Entry(root)
    add_task_button = Button(text = "Add Task", command = lambda: createTask(task_description_entry))
    task_description_label.grid(row=0,column=0)
    task_description_entry.grid(row=0,column=1)
    add_task_button.grid(row=1,column=1)
    task_description_entry.focus()



def displayMenu():
    main_menu = Menu(root)
    root.config(menu=main_menu)

    submenu = Menu(main_menu)
    main_menu.add_cascade(label="Menu", menu=submenu)

    submenu.add_command(label="Add Task", command=lambda: addTask())
    submenu.add_command(label="View Tasks", command = lambda: viewTasks())
    submenu.add_command(label = "Logout", command = lambda: logoutUser())


def loginUser(username, password):
    conn = sqlite3.connect("tasks.db")
    cursor = conn.cursor()

    sql_command = "SELECT password, id FROM users WHERE username = ?"
    user_data = (username,)

    row = cursor.execute(sql_command, user_data)
    result = cursor.fetchone()

    conn.close()


    if result == None:
        message = messagebox.showerror("Error", "Invalid User, try again")
    else:
        bpassword = bytes(password, "utf-8")
        validated = bcrypt.checkpw(bpassword, result[0])
        if validated:
            current_session["is_loggedin"] = True
            current_session["user_id"] = result[1]
            current_session["username"] = result[0]
            clear_window()
            displayMenu()
        else:
            messagebox.showerror("Error", f"Invalid password, try again")


#logout the user. Set Current_session to empty, display a message that the user logged out
# and redirect the user to login screen
def logoutUser():
    # Clear user session variable
    current_session["is_loggedin"] = False
    current_session["user_id"] = None
    current_session["username"] = None
    # display a message box
    messagebox.showinfo("Logout", "User Logged Out")
    # clear window and display login screen
    clear_window()
    show_login_screen()


# This function allows users to enter username and password, register with Task Manager App
def show_login_screen():
    title = Label(root,text="Task Manager Application")
    user_name = Entry(root)
    user_password = Entry(root, show="*")


    username_label = Label(root,text="Username: ")
    password_label = Label(root,text="Password: ")
    newuser_label = Label(root,text="New User? Click ")
    register_button = Button(root, text="Register", command = lambda: registerUser(user_name.get(), user_password.get()))
    login_button = Button(root, text="Login", command = lambda: loginUser(user_name.get(), user_password.get()))


    # Add all to grid
    username_label.grid(row=0,column=0)
    user_name.grid(row=0,column=1)
    password_label.grid(row=1, column=0)
    user_password.grid(row=1,column=1)
    newuser_label.grid(row=1,column=2)
    login_button.grid(row=2,column=1)
    register_button.grid(row=2,column=2)

    user_name.focus()


# App Logic
root = Tk()
root.geometry("500x500")


show_login_screen()


root.mainloop()