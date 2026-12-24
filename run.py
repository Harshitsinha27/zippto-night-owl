import duckdb, re
con=duckdb.connect()
con.execute(open('sql/01_clean.sql').read())
out=[]
for block in re.split(r'(?m)^(?=-- Q)',open('sql/02_questions.sql').read()):
    if block.strip():
        name,q=block.split('\n',1)
        out.append((name[3:],q.strip(),con.execute(q).df()))
for n,q,df in out: print(n,'\n',df.to_string(index=False))
con.execute("COPY (SELECT o.*, a.experiment_group FROM orders o LEFT JOIN read_csv('data/experiment_assignment.csv') a USING(customer_id)) TO 'data/orders_clean.parquet' (COMPRESSION zstd)")
con.execute("COPY store_nights TO 'data/store_nights.csv' (HEADER)")
