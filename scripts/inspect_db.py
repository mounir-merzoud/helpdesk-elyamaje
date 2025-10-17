import sqlite3, os
DB='support.db'
if not os.path.exists(DB):
    print('No DB file found:', DB)
else:
    conn=sqlite3.connect(DB)
    c=conn.cursor()
    try:
        c.execute('SELECT count(*) FROM tickets')
        print('tickets_count:', c.fetchone()[0])
    except Exception as e:
        print('tickets table error', e)
    try:
        c.execute('SELECT id,titre,statut,email,site FROM tickets ORDER BY id DESC LIMIT 5')
        rows=c.fetchall()
        print('\nlast tickets:')
        for r in rows:
            print(r)
    except Exception as e:
        print('select tickets error', e)
    try:
        c.execute('SELECT count(*) FROM messages')
        print('\nmessages_count:', c.fetchone()[0])
        c.execute('SELECT id,ticket_id,sender,email,message FROM messages ORDER BY id DESC LIMIT 5')
        rows=c.fetchall()
        print('\nlast messages:')
        for r in rows:
            print(r)
    except Exception as e:
        print('messages table error', e)
    conn.close()
