

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-fb8ce5b199544b099cbe45084a74b815-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3Nzc4NzQwNzksInAiOnsicm9hIjp7Im5zIjpbIjAxOWRmMThkLTg0MDEtNzkzNy1iY2YwLWJmN2E0MzhhY2VjMCJdfSwicnciOnsibnMiOlsiMDE5ZGYxOGQtODQwMS03OTM3LWJjZjAtYmY3YTQzOGFjZWMwIl19fSwicmlkIjoiZThjZmUyOTgtZmI3YS00ZTYwLWE4NGEtMWZmNGUwOGNjNzEzIn0.HnZTxspxzVsiYWVhVxhDyTEH4gDCkhoYXEek3rWZMZtc-vH-P3ytHXiiIdZEzNe9SwX_e2V-ThJ_wCoRUwCzBA",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

