# Income and expense tracking operations
from core.database import read, write


# Saves a money record
def add(description, amount, category, kind, entry_date):
    write("INSERT INTO entries(description,amount,category,kind,entry_date) VALUES(?,?,?,?,?)",
          (description, amount, category, kind, entry_date))


# Lists all money records
def all_entries():
    return read("SELECT id,description,amount,category,kind,entry_date FROM entries ORDER BY entry_date DESC,id DESC")


# Deletes a money record
def remove(entry_id):
    write("DELETE FROM entries WHERE id=?", (entry_id,))


# Calculates income, spending, and remaining balance
def summary():
    row = read("""SELECT
        COALESCE(SUM(CASE WHEN kind='Income' THEN amount ELSE 0 END),0),
        COALESCE(SUM(CASE WHEN kind='Expense' THEN amount ELSE 0 END),0)
        FROM entries""")[0]
    return row[0], row[1], row[0] - row[1]
