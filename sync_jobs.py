import MySQLdb
from elasticsearch import Elasticsearch

db = MySQLdb.connect(
    host="127.0.0.1",
    user="practice_user",
    passwd="practice123",
    db="practice_jobs"
)

cursor = db.cursor()
cursor.execute("SELECT title, company, city, skills, salary, description FROM jobs")

es = Elasticsearch("http://localhost:9200")

for row in cursor.fetchall():
    doc = {
        "title": row[0],
        "company": row[1],
        "city": row[2],
        "skills": row[3].split(","),
        "salary": row[4],
        "description": row[5]
    }
    es.index(index="jobs", document=doc)

print("Synced successfully 🚀")
