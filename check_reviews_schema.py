import sqlite3

def check_reviews():
    conn = sqlite3.connect('c:/Users/punat/OneDrive/Desktop/EcoTrade/database.db')
    cursor = conn.cursor()
    
    print("Checking reviews table schema...")
    cursor.execute("PRAGMA table_info(reviews)")
    cols = [row[1] for row in cursor.fetchall()]
    if 'buyer_id' in cols:
        print("  SUCCESS: buyer_id column found in reviews.")
    else:
        print("  FAILURE: buyer_id column NOT found in reviews!")
            
    conn.close()



if __name__ == "__main__":
    check_reviews()
